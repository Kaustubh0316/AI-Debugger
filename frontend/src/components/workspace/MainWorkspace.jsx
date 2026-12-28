import { useState } from 'react'
import {
  Code2,
  Send,
  Play,
  Sparkles,
  ChevronDown,
  AlertCircle,
  Loader2,
  Terminal,
  Download,
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import CodeEditor from './CodeEditor'

function MainWorkspace({
  activeSessionId = null,
  code,
  onCodeChange,
  problemDescription,
  onProblemDescriptionChange,
  analysis,
  onClearAnalysis,
  onAnalysisSuccess,
  enabledSkills,
  learningLevel,
}) {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  const [isExecuting, setIsExecuting] = useState(false)
  const [executionResult, setExecutionResult] = useState(null)
  const [executionError, setExecutionError] = useState('')
  const [reportError, setReportError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()

    if (isLoading) {
      return
    }

    if (!code || !code.trim()) {
      setError('Please enter some Python code before analyzing.')
      onClearAnalysis()
      return
    }

    const activeSkillIds = Object.entries(enabledSkills)
      .filter(([, isEnabled]) => Boolean(isEnabled))
      .map(([skillId]) => skillId)

    if (activeSkillIds.length === 0) {
      setError('Please enable at least one AI skill in the AI Control Centre.')
      onClearAnalysis()
      return
    }

    setError('')
    setIsLoading(true)

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code,
          problem_description: problemDescription,
          enabled_skills: activeSkillIds,
          learning_level: learningLevel,
        }),
      })

      let data = null
      try {
        data = await response.json()
      } catch {
        throw new Error('Received an invalid response from the backend server.')
      }

      if (!response.ok || !data || !data.success) {
        const message =
          data?.error?.message ||
          `Analysis request failed (status ${response.status}).`
        throw new Error(message)
      }

      if (typeof data.analysis !== 'string' || !data.analysis.trim()) {
        throw new Error('The AI returned an empty explanation. Please try again.')
      }

      onAnalysisSuccess({
        analysis: data.analysis,
        sessionId: data.session_id ?? null,
      })
    } catch (err) {
      const isNetworkError =
        err instanceof TypeError && /fetch|network/i.test(err.message)
      setError(
        isNetworkError
          ? 'Could not connect to the DebugLab backend. Make sure the Flask server is running.'
          : err.message || 'An unexpected error occurred while analyzing your code.'
      )
      onClearAnalysis()
    } finally {
      setIsLoading(false)
    }
  }

  async function handleTestCode() {
    if (isExecuting) {
      return
    }

    if (!code || !code.trim()) {
      setExecutionError('Please enter some Python code before testing.')
      setExecutionResult(null)
      return
    }

    setExecutionError('')
    setIsExecuting(true)

    try {
      const response = await fetch('/api/execute', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ code }),
      })

      let data = null
      try {
        data = await response.json()
      } catch {
        throw new Error('Received an invalid response from the execution server.')
      }

      if (!response.ok || !data || !data.success || !data.execution) {
        const message =
          data?.error?.message ||
          `Execution request failed (status ${response.status}).`
        throw new Error(message)
      }

      setExecutionResult(data.execution)
    } catch (err) {
      const isNetworkError =
        err instanceof TypeError && /fetch|network/i.test(err.message)
      setExecutionError(
        isNetworkError
          ? 'Could not connect to the DebugLab backend. Make sure the Flask server is running.'
          : err.message || 'An unexpected error occurred while testing your code.'
      )
      setExecutionResult(null)
    } finally {
      setIsExecuting(false)
    }
  }

  function formatExecutionStatus(result) {
    if (result.status === 'timeout') {
      return 'Timed out'
    }
    if (result.status === 'completed') {
      return `Completed (exit code ${result.exit_code ?? 0})`
    }
    return `Error (exit code ${result.exit_code ?? 1})`
  }

  async function handleExportReport() {
    if (!activeSessionId) {
      return
    }
    setReportError('')

    try {
      const response = await fetch(`/api/sessions/${activeSessionId}/report`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ execution: executionResult }),
      })

      const data = await response.json()
      if (!response.ok || !data?.success || typeof data.report !== 'string') {
        throw new Error(data?.error?.message || 'Could not generate debugging report.')
      }

      const blob = new Blob([data.report], { type: 'text/markdown;charset=utf-8' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = data.filename || `debuglab_report_session_${activeSessionId}.md`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
    } catch (err) {
      setReportError(err.message || 'Could not export debugging report.')
    }
  }

  return (
    <main className="main-workspace">
      <header className="workspace-header">
        <div>
          <span className="workspace-breadcrumb">Workspace</span>
          <span className="breadcrumb-divider">/</span>
          <strong>New debugging session</strong>
        </div>

        <div className="language-indicator">
          <Code2 size={16} />
          Python
          <ChevronDown size={14} />
        </div>
      </header>

      <div className="workspace-content">
        <div className="welcome-content">
          <div className="welcome-icon">
            <Sparkles size={25} />
          </div>

          <p className="section-label">YOUR AI DEBUGGING ASSISTANT</p>

          <h1>Understand your code.<br />Learn to debug.</h1>

          <p className="welcome-description">
            Edit your Python code and describe the problem
            you want the AI to investigate.
          </p>
        </div>

        <form className="debugging-form" onSubmit={handleSubmit}>
          <CodeEditor
            code={code}
            onChange={onCodeChange}
          />

          <div className="message-composer">
            <textarea
              value={problemDescription}
              onChange={(event) => onProblemDescriptionChange(event.target.value)}
              placeholder="Describe the expected behavior or explain the problem..."
              rows={3}
              aria-label="Describe the coding problem"
            />

            <div className="composer-footer">
              <span>Python code editor</span>

              <div className="composer-actions">
                <button
                  className="test-button"
                  type="button"
                  onClick={handleTestCode}
                  disabled={isExecuting}
                >
                  {isExecuting ? (
                    <>
                      <Loader2 size={17} className="spin-icon" />
                      Testing...
                    </>
                  ) : (
                    <>
                      <Play size={16} />
                      Test code
                    </>
                  )}
                </button>

                <button
                  className="send-button"
                  type="submit"
                  disabled={isLoading}
                >
                  {isLoading ? (
                    <>
                      <Loader2 size={17} className="spin-icon" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <Send size={17} />
                      Analyze code
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </form>

        {isExecuting && (
          <div className="analysis-status" role="status" aria-live="polite">
            <Loader2 size={16} className="spin-icon" />
            <span>Running code in isolated Docker container...</span>
          </div>
        )}

        {executionError && (
          <div className="analysis-error" role="alert">
            <AlertCircle size={16} />
            <span>{executionError}</span>
          </div>
        )}

        {!executionResult && !isExecuting && !executionError && (
          <section className="execution-result execution-empty-state" aria-label="Code execution output">
            <div className="analysis-header">
              <div className="analysis-title">
                <Terminal size={16} />
                <h2>Execution Output</h2>
              </div>
              <span className="suggestion-badge">Not yet run</span>
            </div>
            <div className="execution-body">
              <p className="execution-empty-note">
                Click Test code to run your program in an isolated Docker container.
              </p>
            </div>
          </section>
        )}

        {executionResult && !isExecuting && (
          <section className="execution-result" aria-label="Code execution output">
            <div className="analysis-header">
              <div className="analysis-title">
                <Terminal size={16} />
                <h2>Execution Output</h2>
              </div>
              <span className="suggestion-badge">
                {formatExecutionStatus(executionResult)}
              </span>
            </div>

            <div className="execution-body">
              {executionResult.status === 'timeout' && (
                <p className="execution-timeout-note">
                  Execution exceeded the time limit and the container was stopped.
                </p>
              )}

              {executionResult.stdout && (
                <div className="execution-stream">
                  <p className="execution-stream-label">Standard Output</p>
                  <pre>{executionResult.stdout}</pre>
                </div>
              )}

              {executionResult.stderr && (
                <div className="execution-stream">
                  <p className="execution-stream-label">Standard Error</p>
                  <pre>{executionResult.stderr}</pre>
                </div>
              )}

              {!executionResult.stdout &&
                !executionResult.stderr &&
                executionResult.status !== 'timeout' && (
                  <p className="execution-empty-note">(No output produced)</p>
                )}
            </div>
          </section>
        )}

        {isLoading && (
          <div className="analysis-status" role="status" aria-live="polite">
            <Loader2 size={16} className="spin-icon" />
            <span>Analyzing your code with Gemini...</span>
          </div>
        )}

        {error && (
          <div className="analysis-error" role="alert">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}

        {analysis && !isLoading && (
          <section className="analysis-result" aria-label="AI debugging explanation">
            <div className="analysis-header">
              <div className="analysis-title">
                <Sparkles size={16} />
                <h2>AI Debugging Explanation</h2>
              </div>
              <div className="analysis-header-actions">
                <span className="suggestion-badge">
                  Suggestion only — not executed or verified
                </span>
                {activeSessionId && (
                  <button
                    type="button"
                    className="export-report-button"
                    onClick={handleExportReport}
                  >
                    <Download size={14} />
                    Export report
                  </button>
                )}
              </div>
            </div>

            {reportError && (
              <div className="analysis-error" role="alert">
                <AlertCircle size={16} />
                <span>{reportError}</span>
              </div>
            )}

            <div className="analysis-body">
              <ReactMarkdown>{analysis}</ReactMarkdown>
            </div>
          </section>
        )}

        <p className="workspace-disclaimer">
          Your code will not execute automatically.
          AI suggestions require review and explicit testing.
        </p>
      </div>
    </main>
  )
}

export default MainWorkspace
