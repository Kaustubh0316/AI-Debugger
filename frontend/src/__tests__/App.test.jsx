import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import App from '../App'

// Mock CodeMirror for reliable jsdom testing while keeping CodeEditor.jsx intact
vi.mock('@uiw/react-codemirror', () => ({
  default: ({ value, onChange }) => (
    <textarea
      aria-label="Python code editor"
      value={value}
      onChange={(event) => onChange(event.target.value)}
    />
  ),
}))

function createFetchMock({
  initialSessions = [],
  analyzeHandler,
  executeHandler,
  onDeleteSession,
} = {}) {
  let sessions = [...initialSessions]

  return vi.fn((url, options = {}) => {
    const method = (options.method || 'GET').toUpperCase()

    if (url === '/api/health') {
      return Promise.resolve({
        ok: true,
        json: () => Promise.resolve({ status: 'ok', message: 'Backend is running' }),
      })
    }

    if (url === '/api/sessions' && method === 'GET') {
      return Promise.resolve({
        ok: true,
        json: () => Promise.resolve({ success: true, sessions }),
      })
    }

    const sessionMatch = url.match(/^\/api\/sessions\/(\d+)$/)
    if (sessionMatch) {
      const id = Number(sessionMatch[1])
      const found = sessions.find((item) => item.id === id)

      if (method === 'GET') {
        if (!found) {
          return Promise.resolve({
            ok: false,
            status: 404,
            json: () =>
              Promise.resolve({
                success: false,
                error: { code: 'SESSION_NOT_FOUND', message: 'Debugging session not found.' },
              }),
          })
        }
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ success: true, session: found }),
        })
      }

      if (method === 'DELETE') {
        sessions = sessions.filter((item) => item.id !== id)
        if (onDeleteSession) {
          onDeleteSession(id)
        }
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ success: true, deleted_id: id }),
        })
      }
    }

    const reportMatch = url.match(/^\/api\/sessions\/(\d+)\/report$/)
    if (reportMatch && method === 'POST') {
      const id = Number(reportMatch[1])
      return Promise.resolve({
        ok: true,
        json: () =>
          Promise.resolve({
            success: true,
            filename: `debuglab_report_session_${id}.md`,
            report: `# DebugLab — Automated Debugging Report\nSession ${id}`,
          }),
      })
    }

    if (url === '/api/analyze' && method === 'POST') {
      if (analyzeHandler) {
        return analyzeHandler(url, options, (newSession) => {
          sessions = [newSession, ...sessions]
        })
      }
    }

    if (url === '/api/execute' && method === 'POST') {
      if (executeHandler) {
        return executeHandler(url, options)
      }
    }

    return Promise.reject(new Error(`Unexpected fetch: ${method} ${url}`))
  })
}

describe('DebugLab App', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('renders the application with editor, controls, and analyze button', async () => {
    vi.stubGlobal('fetch', createFetchMock())

    render(<App />)

    expect(screen.getByText('Understand your code.', { exact: false })).toBeInTheDocument()
    expect(screen.getByLabelText('Python code editor')).toBeInTheDocument()
    expect(screen.getByLabelText('Describe the coding problem')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /analyze code/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /test code/i })).toBeInTheDocument()
    expect(screen.getByText('AI CONTROL CENTRE')).toBeInTheDocument()

    await waitFor(() => {
      expect(screen.getByText('Backend connected')).toBeInTheDocument()
    })
  })

  it('handles analysis submission, loading state, and refreshes session history', async () => {
    let resolveAnalyze
    const analyzePromise = new Promise((resolve) => {
      resolveAnalyze = resolve
    })

    let addSessionToList
    const fetchMock = createFetchMock({
      analyzeHandler: (_url, _options, addSession) => {
        addSessionToList = addSession
        return analyzePromise
      },
    })
    vi.stubGlobal('fetch', fetchMock)

    render(<App />)

    const codeInput = screen.getByLabelText('Python code editor')
    fireEvent.change(codeInput, { target: { value: 'print("hello"' } })

    const descriptionInput = screen.getByLabelText('Describe the coding problem')
    fireEvent.change(descriptionInput, { target: { value: 'Syntax error on print' } })

    const logicalCheckbox = screen.getByLabelText('Enable Logical analysis')
    fireEvent.click(logicalCheckbox)

    const levelSelect = screen.getByLabelText('Explanation depth')
    fireEvent.change(levelSelect, { target: { value: 'intermediate' } })

    const submitButton = screen.getByRole('button', { name: /analyze code/i })
    fireEvent.click(submitButton)

    expect(screen.getByRole('status')).toHaveTextContent('Analyzing your code with Gemini...')
    expect(submitButton).toBeDisabled()
    fireEvent.click(submitButton)

    addSessionToList({
      id: 42,
      title: 'Syntax error on print',
      code: 'print("hello"',
      problem_description: 'Syntax error on print',
      enabled_skills: ['syntax', 'runtime', 'explanation'],
      learning_level: 'intermediate',
      analysis: '1. ERROR TYPE\nSyntaxError\n\n2. WHAT HAPPENED?\nMissing closing parenthesis.',
      created_at: '2026-12-12T00:00:00+00:00',
    })

    resolveAnalyze({
      ok: true,
      json: () =>
        Promise.resolve({
          success: true,
          session_id: 42,
          analysis: '1. ERROR TYPE\nSyntaxError\n\n2. WHAT HAPPENED?\nMissing closing parenthesis.',
        }),
    })

    await waitFor(() => {
      expect(screen.getByRole('region', { name: 'AI debugging explanation' })).toBeInTheDocument()
    })

    expect(screen.getByText('Suggestion only — not executed or verified')).toBeInTheDocument()
    expect(screen.getByText(/Missing closing parenthesis/)).toBeInTheDocument()

    // History refreshes and displays the newly saved session
    await waitFor(() => {
      expect(screen.getByRole('button', { name: 'Syntax error on print' })).toBeInTheDocument()
    })

    const analyzeCalls = fetchMock.mock.calls.filter(([url]) => url === '/api/analyze')
    expect(analyzeCalls).toHaveLength(1)
    expect(JSON.parse(analyzeCalls[0][1].body)).toEqual({
      code: 'print("hello"',
      problem_description: 'Syntax error on print',
      enabled_skills: ['syntax', 'runtime', 'explanation'],
      learning_level: 'intermediate',
    })
  })

  it('displays session history, restores a saved session, and deletes a session', async () => {
    const deleteSpy = vi.fn()
    const savedSessions = [
      {
        id: 1,
        title: 'Division by zero bug',
        code: 'print(10 / 0)',
        problem_description: 'Division by zero bug',
        enabled_skills: ['runtime'],
        learning_level: 'advanced',
        analysis: '1. ERROR TYPE\nZeroDivisionError',
        created_at: '2026-12-12T00:00:00+00:00',
      },
      {
        id: 2,
        title: 'Loop off by one',
        code: 'for i in range(5): print(i)',
        problem_description: 'Loop off by one',
        enabled_skills: ['logical', 'explanation'],
        learning_level: 'beginner',
        analysis: '1. ERROR TYPE\nLogical note',
        created_at: '2026-12-12T00:01:00+00:00',
      },
    ]

    vi.stubGlobal(
      'fetch',
      createFetchMock({ initialSessions: savedSessions, onDeleteSession: deleteSpy })
    )

    render(<App />)

    // Session history appears in navigation panel
    const sessionButton = await screen.findByRole('button', { name: 'Division by zero bug' })
    expect(sessionButton).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Loop off by one' })).toBeInTheDocument()

    // Open saved session and verify fields are restored
    fireEvent.click(sessionButton)

    await waitFor(() => {
      expect(screen.getByLabelText('Python code editor').value).toBe('print(10 / 0)')
    })
    expect(screen.getByLabelText('Describe the coding problem').value).toBe('Division by zero bug')
    expect(screen.getByLabelText('Explanation depth').value).toBe('advanced')
    expect(screen.getByLabelText('Enable Runtime analysis')).toBeChecked()
    expect(screen.getByLabelText('Enable Syntax analysis')).not.toBeChecked()
    expect(screen.getByText(/ZeroDivisionError/)).toBeInTheDocument()

    // Delete the saved session
    fireEvent.click(screen.getByRole('button', { name: 'Delete Division by zero bug' }))

    await waitFor(() => {
      expect(screen.queryByRole('button', { name: 'Division by zero bug' })).not.toBeInTheDocument()
    })
    expect(deleteSpy).toHaveBeenCalledWith(1)
  })

  it('validates empty code before sending a request', async () => {
    const fetchMock = createFetchMock()
    vi.stubGlobal('fetch', fetchMock)

    render(<App />)

    await waitFor(() => {
      expect(screen.getByText('Backend connected')).toBeInTheDocument()
    })

    const codeInput = screen.getByLabelText('Python code editor')
    fireEvent.change(codeInput, { target: { value: '   ' } })

    fireEvent.click(screen.getByRole('button', { name: /analyze code/i }))

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Please enter some Python code before analyzing.'
    )
    const analyzeCalls = fetchMock.mock.calls.filter(([url]) => url === '/api/analyze')
    expect(analyzeCalls).toHaveLength(0)
  })

  it('displays backend error messages gracefully', async () => {
    const fetchMock = createFetchMock({
      analyzeHandler: () =>
        Promise.resolve({
          ok: false,
          status: 400,
          json: () =>
            Promise.resolve({
              success: false,
              error: {
                code: 'INVALID_INPUT',
                message: 'Please provide valid Python code.',
              },
            }),
        }),
    })
    vi.stubGlobal('fetch', fetchMock)

    render(<App />)

    fireEvent.click(screen.getByRole('button', { name: /analyze code/i }))

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Please provide valid Python code.')
    })
  })

  it('executes code via Test code button, prevents duplicates, and shows stdout/stderr/timeout/errors', async () => {
    let resolveExecute
    const firstExecutePromise = new Promise((resolve) => {
      resolveExecute = resolve
    })

    let callCount = 0
    const fetchMock = createFetchMock({
      executeHandler: () => {
        callCount += 1
        if (callCount === 1) {
          return firstExecutePromise
        }
        if (callCount === 2) {
          return Promise.resolve({
            ok: true,
            json: () =>
              Promise.resolve({
                success: true,
                execution: {
                  status: 'error',
                  stdout: '',
                  stderr: 'ZeroDivisionError: division by zero',
                  exit_code: 1,
                },
              }),
          })
        }
        if (callCount === 3) {
          return Promise.resolve({
            ok: true,
            json: () =>
              Promise.resolve({
                success: true,
                execution: {
                  status: 'timeout',
                  stdout: '',
                  stderr: '',
                  exit_code: null,
                },
              }),
          })
        }
        return Promise.resolve({
          ok: false,
          status: 503,
          json: () =>
            Promise.resolve({
              success: false,
              error: {
                code: 'DOCKER_UNAVAILABLE',
                message: 'Docker execution environment is unavailable.',
              },
            }),
        })
      },
    })
    vi.stubGlobal('fetch', fetchMock)

    render(<App />)

    const codeInput = screen.getByLabelText('Python code editor')
    fireEvent.change(codeInput, { target: { value: 'print("Hello DebugLab!")' } })

    const testButton = screen.getByRole('button', { name: /test code/i })
    fireEvent.click(testButton)

    expect(screen.getByRole('status')).toHaveTextContent('Running code in isolated Docker container...')
    expect(testButton).toBeDisabled()
    fireEvent.click(testButton)

    resolveExecute({
      ok: true,
      json: () =>
        Promise.resolve({
          success: true,
          execution: {
            status: 'completed',
            stdout: 'Hello DebugLab!\n',
            stderr: '',
            exit_code: 0,
          },
        }),
    })

    const outputRegion = await screen.findByRole('region', { name: 'Code execution output' })
    expect(outputRegion).toHaveTextContent('Completed (exit code 0)')
    expect(outputRegion).toHaveTextContent('Hello DebugLab!')

    // Verify Analyze Code was never called
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/analyze')).toHaveLength(0)
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/execute')).toHaveLength(1)

    // Runtime error case
    fireEvent.click(screen.getByRole('button', { name: /test code/i }))
    await waitFor(() => {
      expect(screen.getByRole('region', { name: 'Code execution output' })).toHaveTextContent(
        'ZeroDivisionError: division by zero'
      )
    })

    // Timeout case
    fireEvent.click(screen.getByRole('button', { name: /test code/i }))
    await waitFor(() => {
      expect(screen.getByRole('region', { name: 'Code execution output' })).toHaveTextContent(
        'Timed out'
      )
    })

    // Docker unavailable case
    fireEvent.click(screen.getByRole('button', { name: /test code/i }))
    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent(
        'Docker execution environment is unavailable.'
      )
    })
  })

  it('collapses and expands the AI Control Centre while preserving settings', () => {
    vi.stubGlobal('fetch', createFetchMock())

    render(<App />)

    // Change a skill and learning level before collapsing
    const runtimeCheckbox = screen.getByLabelText('Enable Runtime analysis')
    fireEvent.click(runtimeCheckbox)
    expect(runtimeCheckbox).not.toBeChecked()

    const levelSelect = screen.getByLabelText('Explanation depth')
    fireEvent.change(levelSelect, { target: { value: 'advanced' } })

    const collapseBtn = screen.getByRole('button', { name: 'Collapse AI Control Centre' })
    expect(collapseBtn).toHaveAttribute('aria-expanded', 'true')
    fireEvent.click(collapseBtn)

    expect(screen.queryByText('Assistant settings')).not.toBeInTheDocument()
    const expandBtn = screen.getByRole('button', { name: 'Expand AI Control Centre' })
    expect(expandBtn).toHaveAttribute('aria-expanded', 'false')

    fireEvent.click(expandBtn)

    expect(screen.getByText('Assistant settings')).toBeInTheDocument()
    expect(screen.getByLabelText('Enable Runtime analysis')).not.toBeChecked()
    expect(screen.getByLabelText('Explanation depth').value).toBe('advanced')
  })

  it('resets workspace when clicking New debugging session', async () => {
    vi.stubGlobal('fetch', createFetchMock())

    render(<App />)

    const codeInput = screen.getByLabelText('Python code editor')
    const descInput = screen.getByLabelText('Describe the coding problem')

    fireEvent.change(codeInput, { target: { value: 'print("custom")' } })
    fireEvent.change(descInput, { target: { value: 'Custom description' } })

    fireEvent.click(screen.getByRole('button', { name: /new debugging session/i }))

    expect(screen.getByLabelText('Describe the coding problem').value).toBe('')
    expect(screen.getByLabelText('Python code editor').value).toContain('def calculate_average')
  })

  it('exports a structured debugging report for an active session', async () => {
    const savedSessions = [
      {
        id: 7,
        title: 'Report test session',
        code: 'print(10 / 0)',
        problem_description: 'Division by zero',
        enabled_skills: ['runtime'],
        learning_level: 'beginner',
        analysis: '1. ERROR TYPE\nZeroDivisionError',
        created_at: '2026-12-12T00:00:00+00:00',
      },
    ]

    const fetchMock = createFetchMock({ initialSessions: savedSessions })
    vi.stubGlobal('fetch', fetchMock)
    const createObjectURLSpy = vi.fn(() => 'blob:mock-url')
    const revokeObjectURLSpy = vi.fn()
    vi.stubGlobal('URL', {
      createObjectURL: createObjectURLSpy,
      revokeObjectURL: revokeObjectURLSpy,
    })

    render(<App />)

    const sessionBtn = await screen.findByRole('button', { name: 'Report test session' })
    fireEvent.click(sessionBtn)

    const exportBtn = await screen.findByRole('button', { name: /export report/i })
    fireEvent.click(exportBtn)

    await waitFor(() => {
      expect(createObjectURLSpy).toHaveBeenCalledTimes(1)
    })

    const reportCalls = fetchMock.mock.calls.filter(([url]) => url === '/api/sessions/7/report')
    expect(reportCalls).toHaveLength(1)
  })
})
