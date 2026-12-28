import { useCallback, useEffect, useState } from 'react'
import NavigationPanel from '../navigation/NavigationPanel'
import MainWorkspace from '../workspace/MainWorkspace'
import AIControlPanel from '../controls/AIControlPanel'

const initialCode = `def calculate_average(numbers):
    total = sum(numbers)
    average = total / len(numbers)
    return average


values = [10, 20, 30, 40, 50]

result = calculate_average(values)
print("Average:", result)`

const initialSkills = {
  syntax: true,
  logical: true,
  runtime: true,
  explanation: true,
}

function skillsArrayToMap(skillIds) {
  const nextMap = {
    syntax: false,
    logical: false,
    runtime: false,
    explanation: false,
  }
  if (Array.isArray(skillIds)) {
    for (const id of skillIds) {
      if (Object.hasOwn(nextMap, id)) {
        nextMap[id] = true
      }
    }
  }
  return nextMap
}

function AppLayout() {
  const [code, setCode] = useState(initialCode)
  const [problemDescription, setProblemDescription] = useState('')
  const [analysis, setAnalysis] = useState('')
  const [enabledSkills, setEnabledSkills] = useState(initialSkills)
  const [learningLevel, setLearningLevel] = useState('beginner')
  const [isControlsCollapsed, setIsControlsCollapsed] = useState(false)

  const [sessions, setSessions] = useState([])
  const [activeSessionId, setActiveSessionId] = useState(null)
  const [workspaceKey, setWorkspaceKey] = useState(0)
  const [sessionsLoading, setSessionsLoading] = useState(false)
  const [sessionsError, setSessionsError] = useState('')

  const loadSessions = useCallback(async () => {
    setSessionsLoading(true)
    setSessionsError('')

    try {
      const response = await fetch('/api/sessions')
      const data = await response.json()

      if (!response.ok || !data?.success) {
        throw new Error(data?.error?.message || 'Could not load session history.')
      }

      setSessions(Array.isArray(data.sessions) ? data.sessions : [])
    } catch (err) {
      setSessionsError(err.message || 'Could not load session history.')
    } finally {
      setSessionsLoading(false)
    }
  }, [])

  useEffect(() => {
    let cancelled = false

    async function fetchInitialSessions() {
      try {
        const response = await fetch('/api/sessions')
        const data = await response.json()

        if (!cancelled && response.ok && data?.success) {
          setSessions(Array.isArray(data.sessions) ? data.sessions : [])
        }
      } catch {
        if (!cancelled) {
          setSessionsError('Could not load session history.')
        }
      }
    }

    fetchInitialSessions()
    return () => {
      cancelled = true
    }
  }, [])

  function handleToggleSkill(skillId) {
    setEnabledSkills((previousSkills) => ({
      ...previousSkills,
      [skillId]: !previousSkills[skillId],
    }))
  }

  function handleNewSession() {
    setActiveSessionId(null)
    setWorkspaceKey((prev) => prev + 1)
    setCode(initialCode)
    setProblemDescription('')
    setAnalysis('')
    setEnabledSkills(initialSkills)
    setLearningLevel('beginner')
  }

  async function handleSelectSession(sessionId) {
    setSessionsError('')
    try {
      const response = await fetch(`/api/sessions/${sessionId}`)
      const data = await response.json()

      if (!response.ok || !data?.success || !data.session) {
        throw new Error(data?.error?.message || 'Could not load the selected session.')
      }

      const session = data.session
      setActiveSessionId(session.id)
      setWorkspaceKey((prev) => prev + 1)
      setCode(session.code || '')
      setProblemDescription(session.problem_description || '')
      setEnabledSkills(skillsArrayToMap(session.enabled_skills))
      setLearningLevel(session.learning_level || 'beginner')
      setAnalysis(session.analysis || '')
    } catch (err) {
      setSessionsError(err.message || 'Could not load the selected session.')
    }
  }

  async function handleDeleteSession(sessionId) {
    setSessionsError('')
    try {
      const response = await fetch(`/api/sessions/${sessionId}`, {
        method: 'DELETE',
      })
      const data = await response.json()

      if (!response.ok || !data?.success) {
        throw new Error(data?.error?.message || 'Could not delete the session.')
      }

      setSessions((previous) => previous.filter((item) => item.id !== sessionId))
      if (activeSessionId === sessionId) {
        handleNewSession()
      }
    } catch (err) {
      setSessionsError(err.message || 'Could not delete the session.')
    }
  }

  function handleAnalysisSuccess({ analysis: newAnalysis, sessionId }) {
    setAnalysis(newAnalysis)
    if (sessionId) {
      setActiveSessionId(sessionId)
    }
    loadSessions()
  }

  return (
    <div className={`app-layout${isControlsCollapsed ? ' controls-collapsed' : ''}`}>
      <NavigationPanel
        sessions={sessions}
        activeSessionId={activeSessionId}
        sessionsLoading={sessionsLoading}
        sessionsError={sessionsError}
        onNewSession={handleNewSession}
        onSelectSession={handleSelectSession}
        onDeleteSession={handleDeleteSession}
      />
      <MainWorkspace
        key={workspaceKey}
        activeSessionId={activeSessionId}
        code={code}
        onCodeChange={setCode}
        problemDescription={problemDescription}
        onProblemDescriptionChange={setProblemDescription}
        analysis={analysis}
        onClearAnalysis={() => setAnalysis('')}
        onAnalysisSuccess={handleAnalysisSuccess}
        enabledSkills={enabledSkills}
        learningLevel={learningLevel}
      />
      <AIControlPanel
        enabledSkills={enabledSkills}
        onToggleSkill={handleToggleSkill}
        learningLevel={learningLevel}
        onLearningLevelChange={setLearningLevel}
        isCollapsed={isControlsCollapsed}
        onToggleCollapse={() => setIsControlsCollapsed((prev) => !prev)}
      />
    </div>
  )
}

export default AppLayout
