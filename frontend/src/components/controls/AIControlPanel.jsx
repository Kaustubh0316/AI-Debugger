import {
  Sparkles,
  Code2,
  GitBranch,
  Terminal,
  BookOpen,
  SlidersHorizontal,
  ChevronDown,
  PanelRightClose,
  PanelRightOpen,
} from 'lucide-react'

const skills = [
  { id: 'syntax', label: 'Syntax analysis', icon: Code2 },
  { id: 'logical', label: 'Logical analysis', icon: GitBranch },
  { id: 'runtime', label: 'Runtime analysis', icon: Terminal },
  { id: 'explanation', label: 'Code explanation', icon: BookOpen },
]

function AIControlPanel({
  enabledSkills,
  onToggleSkill,
  learningLevel,
  onLearningLevelChange,
  isCollapsed = false,
  onToggleCollapse,
}) {
  const activeSkillCount = Object.values(enabledSkills).filter(Boolean).length

  if (isCollapsed) {
    return (
      <aside
        className="ai-control-panel collapsed"
        aria-label="AI Control Centre (collapsed)"
      >
        <button
          type="button"
          className="collapse-panel-button"
          onClick={onToggleCollapse}
          aria-expanded={false}
          aria-label="Expand AI Control Centre"
          title="Expand AI Control Centre"
        >
          <PanelRightOpen size={18} />
        </button>
      </aside>
    )
  }

  return (
    <aside className="ai-control-panel" aria-label="AI Control Centre">
      <div className="panel-heading">
        <div>
          <p className="section-label">AI CONTROL CENTRE</p>
          <h2>Assistant settings</h2>
        </div>

        <button
          type="button"
          className="collapse-panel-button"
          onClick={onToggleCollapse}
          aria-expanded={true}
          aria-label="Collapse AI Control Centre"
          title="Collapse AI Control Centre"
        >
          <PanelRightClose size={18} />
        </button>
      </div>

      <section className="control-section">
        <div className="section-title">
          <Sparkles size={16} />
          <h3>AI Skills</h3>
        </div>

        <p className="control-description">
          Choose the capabilities for your debugging session.
        </p>

        <div className="skill-list">
          {skills.map((skill) => {
            const Icon = skill.icon

            return (
              <label className="skill-item" key={skill.id}>
                <span className="skill-name">
                  <Icon size={17} />
                  {skill.label}
                </span>

                <input
                  type="checkbox"
                  checked={Boolean(enabledSkills[skill.id])}
                  onChange={() => onToggleSkill(skill.id)}
                  aria-label={`Enable ${skill.label}`}
                />
              </label>
            )
          })}
        </div>

        <p className="control-description">
          {activeSkillCount} of {skills.length} skills enabled
        </p>
      </section>

      <section className="control-section">
        <div className="section-title">
          <SlidersHorizontal size={16} />
          <h3>Configuration</h3>
        </div>

        <label className="field-label" htmlFor="language">
          Programming language
        </label>

        <div className="select-wrapper">
          <select id="language" value="python" disabled>
            <option value="python">Python</option>
          </select>

          <ChevronDown size={15} />
        </div>

        <label className="field-label" htmlFor="explanation">
          Explanation depth
        </label>

        <div className="select-wrapper">
          <select
            id="explanation"
            value={learningLevel}
            onChange={(event) => onLearningLevelChange(event.target.value)}
          >
            <option value="beginner">Beginner friendly</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>

          <ChevronDown size={15} />
        </div>
      </section>

      <div className="control-footer">
        <span className="status-dot" />
        Configuration ready
      </div>
    </aside>
  )
}

export default AIControlPanel
