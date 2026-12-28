import CodeMirror from '@uiw/react-codemirror'
import { python } from '@codemirror/lang-python'
import { EditorView } from '@codemirror/view'

const editorTheme = EditorView.theme({
  '&': {
    backgroundColor: '#111111',
    color: '#FFFFFF',
    fontSize: '13px',
    minHeight: '260px',
  },
  '.cm-content': {
    fontFamily: 'SFMono-Regular, Consolas, monospace',
    caretColor: '#FFFFFF',
    padding: '12px 0',
  },
  '.cm-gutters': {
    backgroundColor: '#111111',
    color: '#777777',
    border: 'none',
  },
  '.cm-activeLine': {
    backgroundColor: '#1D1D1D',
  },
  '.cm-activeLineGutter': {
    backgroundColor: '#1D1D1D',
  },
  '&.cm-focused': {
    outline: 'none',
  },
})

function CodeEditor({ code, onChange }) {
  return (
    <div className="code-editor">
      <div className="editor-toolbar">
        <div className="editor-file">
          <span className="python-indicator">PY</span>
          <span>main.py</span>
        </div>

        <span className="editor-language">Python</span>
      </div>

      <CodeMirror
        value={code}
        height="280px"
        extensions={[python(), editorTheme]}
        onChange={onChange}
        theme="dark"
        basicSetup={{
          lineNumbers: true,
          foldGutter: true,
          highlightActiveLine: true,
          bracketMatching: true,
          autocompletion: true,
          tabSize: 4,
        }}
      />
    </div>
  )
}

export default CodeEditor
