import { useEffect, useState } from 'react'
import AppLayout from './components/layout/AppLayout'
import './App.css'

function App() {
  const [backendConnected, setBackendConnected] = useState(false)

  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch('/api/health')

        if (!response.ok) {
          throw new Error('Backend request failed')
        }

        await response.json()
        setBackendConnected(true)
      } catch (error) {
        setBackendConnected(false)
        console.error('Backend connection error:', error)
      }
    }

    checkBackend()
  }, [])

  return (
    <>
      <AppLayout />

      <div className="backend-indicator">
        <span className={backendConnected ? 'online' : 'offline'} />
        {backendConnected ? 'Backend connected' : 'Backend disconnected'}
      </div>
    </>
  )
}

export default App
