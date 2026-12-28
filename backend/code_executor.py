"""
Docker-based isolated Python code executor for DebugLab.

Runs student-submitted Python code inside a short-lived, non-root,
network-disabled Docker container with strict CPU, memory, process,
filesystem, output, and timeout limits. Never executes code on the Flask host.
"""

import os
import shutil
import subprocess
import threading
import uuid

DEFAULT_PYTHON_IMAGE = os.getenv("DEBUGLAB_PYTHON_IMAGE", "python:3.12-slim")
MAX_CODE_LENGTH = 10_000
DEFAULT_TIMEOUT_SECONDS = 5
MAX_OUTPUT_CHARS = 10_000
MAX_STREAM_BYTES = MAX_OUTPUT_CHARS * 4

DOCKER_FALLBACK_PATHS = (
    "/Applications/Docker.app/Contents/Resources/bin/docker",
    "/usr/local/bin/docker",
    "/opt/homebrew/bin/docker",
)


class CodeExecutionError(Exception):
    """Safe exception for validation or Docker infrastructure failures."""

    def __init__(self, message, category="execution_error"):
        super().__init__(message)
        self.category = category


def _find_docker_binary():
    """Locate the Docker CLI executable without relying on shell PATH."""
    found = shutil.which("docker")
    if found:
        return found

    for candidate in DOCKER_FALLBACK_PATHS:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate

    raise CodeExecutionError(
        "Docker is not installed or unavailable on this system.",
        category="docker_unavailable",
    )


def _validate_code(code):
    """Validate submitted Python source code before container execution."""
    if not isinstance(code, str) or not code.strip():
        raise CodeExecutionError(
            "Please provide valid Python code to execute.",
            category="validation",
        )

    if len(code) > MAX_CODE_LENGTH:
        raise CodeExecutionError(
            f"Code exceeds the maximum allowed size of {MAX_CODE_LENGTH} characters.",
            category="validation",
        )


def _truncate_output(text):
    """Limit captured stdout/stderr size to prevent excessive memory usage."""
    if not text:
        return ""
    if isinstance(text, bytes):
        text = text.decode("utf-8", errors="replace")
    if len(text) > MAX_OUTPUT_CHARS:
        return text[:MAX_OUTPUT_CHARS] + "\n... [output truncated]"
    return text


def _read_stream_bounded(stream, result_holder, key, max_bytes=MAX_STREAM_BYTES):
    """
    Read from a subprocess pipe in chunks while bounding retained memory.

    Keeps up to `max_bytes` in memory and drains any remaining output so the
    container process never deadlocks on a full pipe buffer.
    """
    chunks = []
    retained = 0
    truncated = False

    try:
        while True:
            chunk = stream.read(1024)
            if not chunk:
                break
            if retained < max_bytes:
                remaining = max_bytes - retained
                chunks.append(chunk[:remaining])
                retained += min(len(chunk), remaining)
                if len(chunk) > remaining:
                    truncated = True
            else:
                truncated = True
    finally:
        try:
            stream.close()
        except Exception:
            pass

    text = b"".join(chunks).decode("utf-8", errors="replace")
    if truncated and len(text) <= MAX_OUTPUT_CHARS:
        text = text[:MAX_OUTPUT_CHARS] + "\n... [output truncated]"
    else:
        text = _truncate_output(text)

    result_holder[key] = text


def _build_docker_command(docker_bin, container_name, image):
    """Build the restricted docker run argument list."""
    return [
        docker_bin,
        "run",
        "--rm",
        "--name",
        container_name,
        "--init",
        "--network",
        "none",
        "--user",
        "65534:65534",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=16m",
        "--cpus",
        "0.5",
        "--memory",
        "128m",
        "--memory-swap",
        "128m",
        "--pids-limit",
        "64",
        "-i",
        image,
        "python",
        "-",
    ]


def _cleanup_container(docker_bin, container_name):
    """Attempt to forcefully remove a container if it is still running."""
    try:
        subprocess.run(
            [docker_bin, "rm", "-f", container_name],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
        )
    except Exception:
        pass


def execute_python_code(
    code,
    timeout_seconds=DEFAULT_TIMEOUT_SECONDS,
    image=DEFAULT_PYTHON_IMAGE,
):
    """
    Execute Python code inside an isolated Docker container with bounded output.

    Returns a dictionary with keys:
      - status: "completed" | "error" | "timeout"
      - stdout: captured standard output
      - stderr: captured standard error
      - exit_code: integer exit code, or None on timeout
    """
    _validate_code(code)
    docker_bin = _find_docker_binary()
    container_name = f"debuglab-exec-{uuid.uuid4().hex[:12]}"
    command = _build_docker_command(docker_bin, container_name, image)

    try:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
        )
    except OSError as exc:
        _cleanup_container(docker_bin, container_name)
        raise CodeExecutionError(
            "Could not start the Docker execution environment.",
            category="docker_unavailable",
        ) from exc
    except Exception as exc:
        _cleanup_container(docker_bin, container_name)
        raise CodeExecutionError(
            "An unexpected error occurred during container execution.",
            category="execution_error",
        ) from exc

    stream_results = {"stdout": "", "stderr": ""}
    stdout_thread = threading.Thread(
        target=_read_stream_bounded,
        args=(proc.stdout, stream_results, "stdout"),
        daemon=True,
    )
    stderr_thread = threading.Thread(
        target=_read_stream_bounded,
        args=(proc.stderr, stream_results, "stderr"),
        daemon=True,
    )
    stdout_thread.start()
    stderr_thread.start()

    try:
        if proc.stdin is not None:
            try:
                proc.stdin.write(code.encode("utf-8"))
                proc.stdin.close()
            except BrokenPipeError:
                pass

        exit_code = proc.wait(timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        try:
            proc.kill()
        except Exception:
            pass
        _cleanup_container(docker_bin, container_name)
        stdout_thread.join(timeout=1)
        stderr_thread.join(timeout=1)
        return {
            "status": "timeout",
            "stdout": stream_results["stdout"],
            "stderr": stream_results["stderr"],
            "exit_code": None,
        }
    except Exception as exc:
        try:
            proc.kill()
        except Exception:
            pass
        _cleanup_container(docker_bin, container_name)
        raise CodeExecutionError(
            "An unexpected error occurred during container execution.",
            category="execution_error",
        ) from exc

    stdout_thread.join(timeout=2)
    stderr_thread.join(timeout=2)

    stdout = stream_results["stdout"]
    stderr = stream_results["stderr"]

    # Docker CLI uses exit code 125 for container/daemon startup failures.
    if (
        exit_code == 125
        or "Cannot connect to the Docker daemon" in stderr
        or "Error response from daemon" in stderr
    ):
        raise CodeExecutionError(
            "Docker execution environment is unavailable. Ensure Docker Desktop is running.",
            category="docker_unavailable",
        )

    status = "completed" if exit_code == 0 else "error"
    return {
        "status": status,
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
    }
