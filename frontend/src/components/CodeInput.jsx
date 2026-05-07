import { useState } from 'react';
import Editor from '@monaco-editor/react';
import { FaPaperPlane, FaEraser, FaSearch } from 'react-icons/fa';
import { HiCodeBracket } from 'react-icons/hi2';
import './CodeInput.css';

const LANGUAGES = [
  { value: 'python', label: 'Python', icon: '🐍' },
  { value: 'javascript', label: 'JavaScript', icon: '⚡' },
  { value: 'typescript', label: 'TypeScript', icon: '🔷' },
  { value: 'java', label: 'Java', icon: '☕' },
  { value: 'cpp', label: 'C++', icon: '⚙️' },
  { value: 'go', label: 'Go', icon: '🐹' },
  { value: 'rust', label: 'Rust', icon: '🦀' },
  { value: 'csharp', label: 'C#', icon: '🎯' },
];

const MONACO_LANG_MAP = {
  python: 'python',
  javascript: 'javascript',
  typescript: 'typescript',
  java: 'java',
  cpp: 'cpp',
  go: 'go',
  rust: 'rust',
  csharp: 'csharp',
};

export default function CodeInput({ onSubmit, loading }) {
  const [code, setCode] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [language, setLanguage] = useState('python');

  const handleSubmitFull = (e) => {
    e.preventDefault();
    if (!code.trim()) return;
    // If error message is provided, run "full" analysis; otherwise "static"
    const mode = errorMessage.trim() ? 'full' : 'static';
    onSubmit(code, errorMessage, language, mode);
  };

  const handleScanCode = () => {
    if (!code.trim()) return;
    onSubmit(code, '', language, 'static');
  };

  const handleClear = () => {
    setCode('');
    setErrorMessage('');
  };

  const hasCode = code.trim().length > 0;

  return (
    <form className="code-input" onSubmit={handleSubmitFull} id="debug-form">
      {/* Language Selector */}
      <div className="code-input-toolbar">
        <div className="toolbar-left">
          <HiCodeBracket className="toolbar-icon" />
          <span className="toolbar-label">Language</span>
        </div>
        <div className="language-selector" id="language-selector">
          {LANGUAGES.map((lang) => (
            <button
              key={lang.value}
              type="button"
              className={`language-chip ${language === lang.value ? 'active' : ''}`}
              onClick={() => setLanguage(lang.value)}
              id={`lang-${lang.value}`}
            >
              <span className="language-chip-icon">{lang.icon}</span>
              <span className="language-chip-label">{lang.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Code Editor */}
      <div className="editor-container glass glow-border" id="code-editor-container">
        <div className="editor-header">
          <div className="editor-dots">
            <span className="dot dot-red" />
            <span className="dot dot-yellow" />
            <span className="dot dot-green" />
          </div>
          <span className="editor-title">
            {LANGUAGES.find((l) => l.value === language)?.icon}{' '}
            code_snippet.{language === 'python' ? 'py' : language === 'javascript' ? 'js' : language === 'typescript' ? 'ts' : language === 'java' ? 'java' : language === 'cpp' ? 'cpp' : language === 'go' ? 'go' : language === 'rust' ? 'rs' : 'cs'}
          </span>
        </div>
        <Editor
          height="280px"
          language={MONACO_LANG_MAP[language] || 'plaintext'}
          value={code}
          onChange={(val) => setCode(val || '')}
          theme="vs-dark"
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            fontFamily: "'JetBrains Mono', monospace",
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            padding: { top: 12, bottom: 12 },
            renderLineHighlight: 'all',
            bracketPairColorization: { enabled: true },
            automaticLayout: true,
            tabSize: 2,
            wordWrap: 'on',
          }}
        />
      </div>

      {/* Error Message Input — Now Optional */}
      <div className="error-input-container glass glow-border" id="error-input-container">
        <div className="error-input-header">
          <span className="error-input-icon">⚠️</span>
          <span className="error-input-label">Error Message</span>
          <span className="error-input-optional">Optional — leave empty for static analysis only</span>
        </div>
        <textarea
          className="error-textarea"
          id="error-input"
          placeholder={"Paste the error message or leave empty to scan the code...\n\nExample: TypeError: Cannot read properties of undefined (reading 'map')"}
          value={errorMessage}
          onChange={(e) => setErrorMessage(e.target.value)}
          rows={4}
        />
      </div>

      {/* Actions */}
      <div className="code-input-actions">
        <button
          type="button"
          className="btn btn-secondary"
          onClick={handleClear}
          disabled={loading}
          id="clear-btn"
        >
          <FaEraser />
          <span>Clear</span>
        </button>

        <button
          type="button"
          className={`btn btn-scan ${loading ? 'loading' : ''}`}
          onClick={handleScanCode}
          disabled={!hasCode || loading}
          id="scan-btn"
          title="Scan code for issues without an error message"
        >
          {loading ? (
            <>
              <span className="spinner" />
              <span>Scanning...</span>
            </>
          ) : (
            <>
              <FaSearch />
              <span>Scan Code</span>
            </>
          )}
        </button>

        <button
          type="submit"
          className={`btn btn-primary ${loading ? 'loading' : ''}`}
          disabled={!hasCode || loading}
          id="submit-btn"
        >
          {loading ? (
            <>
              <span className="spinner" />
              <span>Analyzing...</span>
            </>
          ) : (
            <>
              <FaPaperPlane />
              <span>Debug Code</span>
            </>
          )}
        </button>
      </div>
    </form>
  );
}
