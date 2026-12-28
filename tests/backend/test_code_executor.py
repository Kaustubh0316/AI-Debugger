import io
import subprocess
import unittest
from unittest.mock import MagicMock, patch

from backend.code_executor import (
    MAX_CODE_LENGTH,
    MAX_OUTPUT_CHARS,
    CodeExecutionError,
    execute_python_code,
)


def _make_mock_process(returncode=0, stdout_bytes=b"", stderr_bytes=b"", wait_side_effect=None):
    proc = MagicMock()
    proc.stdin = io.BytesIO()
    proc.stdout = io.BytesIO(stdout_bytes)
    proc.stderr = io.BytesIO(stderr_bytes)
    if wait_side_effect is not None:
        proc.wait.side_effect = wait_side_effect
    else:
        proc.wait.return_value = returncode
    return proc


class TestCodeExecutor(unittest.TestCase):
    def test_empty_or_non_string_code_rejected(self):
        for bad_code in ["", "   ", None, 123]:
            with self.assertRaises(CodeExecutionError) as ctx:
                execute_python_code(bad_code)
            self.assertEqual(ctx.exception.category, "validation")

    def test_oversized_code_rejected(self):
        oversized = "x = 1\n" * (MAX_CODE_LENGTH // 5 + 10)
        with self.assertRaises(CodeExecutionError) as ctx:
            execute_python_code(oversized)
        self.assertEqual(ctx.exception.category, "validation")
        self.assertIn("maximum allowed size", str(ctx.exception))

    def test_docker_unavailable_raises_error(self):
        with patch("backend.code_executor.shutil.which", return_value=None):
            with patch("backend.code_executor.os.path.isfile", return_value=False):
                with self.assertRaises(CodeExecutionError) as ctx:
                    execute_python_code("print(1)")
                self.assertEqual(ctx.exception.category, "docker_unavailable")

    def test_successful_execution_and_security_flags(self):
        mock_proc = _make_mock_process(returncode=0, stdout_bytes=b"Hello DebugLab!\n")

        with patch("backend.code_executor._find_docker_binary", return_value="/usr/bin/docker"):
            with patch("backend.code_executor.subprocess.Popen", return_value=mock_proc) as mock_popen:
                result = execute_python_code("print('Hello DebugLab!')")

        self.assertEqual(
            result,
            {
                "status": "completed",
                "stdout": "Hello DebugLab!\n",
                "stderr": "",
                "exit_code": 0,
            },
        )

        args, kwargs = mock_popen.call_args
        cmd = args[0]
        self.assertEqual(kwargs["shell"], False)
        self.assertIn("--rm", cmd)
        self.assertIn("--network", cmd)
        self.assertEqual(cmd[cmd.index("--network") + 1], "none")
        self.assertIn("--user", cmd)
        self.assertEqual(cmd[cmd.index("--user") + 1], "65534:65534")
        self.assertIn("--cap-drop", cmd)
        self.assertEqual(cmd[cmd.index("--cap-drop") + 1], "ALL")
        self.assertIn("--security-opt", cmd)
        self.assertEqual(cmd[cmd.index("--security-opt") + 1], "no-new-privileges")
        self.assertIn("--read-only", cmd)
        self.assertIn("--cpus", cmd)
        self.assertIn("--memory", cmd)
        self.assertIn("--memory-swap", cmd)
        self.assertIn("--pids-limit", cmd)
        self.assertNotIn("-v", cmd)
        self.assertNotIn("--privileged", cmd)
        self.assertFalse(any("docker.sock" in item for item in cmd))

    def test_syntax_and_runtime_errors_returned_cleanly(self):
        mock_proc = _make_mock_process(
            returncode=1,
            stderr_bytes=b"ZeroDivisionError: division by zero\n",
        )
        with patch("backend.code_executor._find_docker_binary", return_value="/usr/bin/docker"):
            with patch("backend.code_executor.subprocess.Popen", return_value=mock_proc):
                result = execute_python_code("print(10 / 0)")

        self.assertEqual(result["status"], "error")
        self.assertEqual(result["exit_code"], 1)
        self.assertIn("ZeroDivisionError", result["stderr"])

    def test_timeout_triggers_container_cleanup(self):
        mock_proc = _make_mock_process(
            stdout_bytes=b"partial\n",
            wait_side_effect=subprocess.TimeoutExpired(cmd=["docker"], timeout=5),
        )
        with patch("backend.code_executor._find_docker_binary", return_value="/usr/bin/docker"):
            with patch("backend.code_executor.subprocess.Popen", return_value=mock_proc):
                with patch("backend.code_executor.subprocess.run") as mock_cleanup:
                    result = execute_python_code("while True: pass", timeout_seconds=5)

        self.assertEqual(result["status"], "timeout")
        self.assertIsNone(result["exit_code"])
        self.assertEqual(result["stdout"], "partial\n")
        mock_proc.kill.assert_called_once()
        mock_cleanup.assert_called_once()
        cleanup_cmd = mock_cleanup.call_args.args[0]
        self.assertEqual(cleanup_cmd[:3], ["/usr/bin/docker", "rm", "-f"])

    def test_docker_daemon_failure_raises_docker_unavailable(self):
        mock_proc = _make_mock_process(
            returncode=125,
            stderr_bytes=b"docker: Cannot connect to the Docker daemon.",
        )
        with patch("backend.code_executor._find_docker_binary", return_value="/usr/bin/docker"):
            with patch("backend.code_executor.subprocess.Popen", return_value=mock_proc):
                with self.assertRaises(CodeExecutionError) as ctx:
                    execute_python_code("print(1)")
                self.assertEqual(ctx.exception.category, "docker_unavailable")

    def test_output_size_limit_truncates_large_output(self):
        huge_output = b"a" * (MAX_OUTPUT_CHARS * 6)
        mock_proc = _make_mock_process(returncode=0, stdout_bytes=huge_output)
        with patch("backend.code_executor._find_docker_binary", return_value="/usr/bin/docker"):
            with patch("backend.code_executor.subprocess.Popen", return_value=mock_proc):
                result = execute_python_code("print('a' * 60000)")

        self.assertTrue(result["stdout"].endswith("... [output truncated]"))
        self.assertLessEqual(len(result["stdout"]), MAX_OUTPUT_CHARS + 30)


if __name__ == "__main__":
    unittest.main()
