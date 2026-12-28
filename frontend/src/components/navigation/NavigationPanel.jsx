import {
  Plus,
  MessageSquare,
  Clock3,
  Settings,
  PanelLeftClose,
  Bug,
  Trash2,
} from 'lucide-react'

function NavigationPanel({
  sessions = [],
  activeSessionId = null,
  sessionsLoading = false,
  sessionsError = '',
  onNewSession,
  onSelectSession,
  onDeleteSession,
}) {
  return (
    <aside className="navigation-panel">
      <div className="brand">
        <div className="brand-icon">
          <Bug size={20} />
        </div>

        <div>
          <h2>DebugLab</h2>
          <span>AI Learning System</span>
        </div>

        <button className="icon-button" type="button" aria-label="Collapse navigation">
          <PanelLeftClose size={18} />
        </button>
      </div>

      <button className="new-chat-button" type="button" onClick={onNewSession}>
        <Plus size={18} />
        <span>New debugging session</span>
      </button>

      <div className="navigation-section">
        <p className="section-label">WORKSPACE</p>

        <button
          className={`navigation-item${activeSessionId === null ? ' active' : ''}`}
          type="button"
          onClick={onNewSession}
        >
          <MessageSquare size={17} />
          <span>Current session</span>
        </button>
      </div>

      <div className="navigation-section history-section">
        <p className="section-label history-heading">
          <Clock3 size={13} />
          <span>CHAT HISTORY</span>
        </p>

        {sessionsLoading && (
          <p className="history-empty">Loading history...</p>
        )}

        {sessionsError && (
          <p className="history-error" role="alert">
            {sessionsError}
          </p>
        )}

        {!sessionsLoading && !sessionsError && sessions.length === 0 && (
          <p className="history-empty">No saved sessions yet</p>
        )}

        <ul className="history-list" aria-label="Saved debugging sessions">
          {sessions.map((session) => (
            <li
              key={session.id}
              className={`history-item${activeSessionId === session.id ? ' active' : ''}`}
            >
              <button
                type="button"
                className="history-select-button"
                onClick={() => onSelectSession(session.id)}
                title={session.title}
              >
                <span>{session.title}</span>
              </button>

              <button
                type="button"
                className="history-delete-button"
                aria-label={`Delete ${session.title}`}
                onClick={(event) => {
                  event.stopPropagation()
                  onDeleteSession(session.id)
                }}
              >
                <Trash2 size={14} />
              </button>
            </li>
          ))}
        </ul>
      </div>

      <div className="navigation-bottom">
        <button className="navigation-item" type="button">
          <Settings size={17} />
          <span>Settings</span>
        </button>

        <div className="user-profile">
          <div className="avatar">D</div>

          <div>
            <strong>Developer</strong>
            <span>Personal workspace</span>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default NavigationPanel
