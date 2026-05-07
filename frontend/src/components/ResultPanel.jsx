import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import {
  FaLightbulb,
  FaCheckCircle,
  FaCopy,
  FaExclamationTriangle,
  FaSearch,
  FaWrench,
  FaChevronRight,
  FaBug,
  FaInfoCircle,
  FaExclamationCircle,
  FaTimesCircle,
} from 'react-icons/fa';
import { HiSparkles } from 'react-icons/hi2';
import { useState } from 'react';
import './ResultPanel.css';

const SEVERITY_CONFIG = {
  error: { icon: FaTimesCircle, className: 'severity-error', label: 'Error' },
  warning: { icon: FaExclamationCircle, className: 'severity-warning', label: 'Warning' },
  info: { icon: FaInfoCircle, className: 'severity-info', label: 'Info' },
};

export default function ResultPanel({ result }) {
  const [copied, setCopied] = useState(false);
  const [filterSeverity, setFilterSeverity] = useState('all');

  if (!result) return null;

  const confidencePercent = Math.round(result.confidence * 100);
  const staticAnalysis = result.static_analysis;
  const hasStaticIssues = staticAnalysis && staticAnalysis.issue_count > 0;

  const filteredIssues = hasStaticIssues
    ? staticAnalysis.issues.filter(
        (issue) => filterSeverity === 'all' || issue.severity === filterSeverity
      )
    : [];

  const severityCounts = hasStaticIssues
    ? {
        error: staticAnalysis.issues.filter((i) => i.severity === 'error').length,
        warning: staticAnalysis.issues.filter((i) => i.severity === 'warning').length,
        info: staticAnalysis.issues.filter((i) => i.severity === 'info').length,
      }
    : { error: 0, warning: 0, info: 0 };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(result.fixed_code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Fallback
      const ta = document.createElement('textarea');
      ta.value = result.fixed_code;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="result-panel" id="result-panel">
      {/* Confidence Bar */}
      <div className="result-confidence">
        <div className="confidence-header">
          <HiSparkles className="confidence-icon" />
          <span className="confidence-label">AI Analysis Confidence</span>
          <span className={`confidence-value ${confidencePercent >= 80 ? 'high' : confidencePercent >= 60 ? 'medium' : 'low'}`}>
            {confidencePercent}%
          </span>
        </div>
        <div className="confidence-bar">
          <div
            className={`confidence-fill ${confidencePercent >= 80 ? 'high' : confidencePercent >= 60 ? 'medium' : 'low'}`}
            style={{ width: `${confidencePercent}%` }}
          />
        </div>
      </div>

      {/* Error Type Badge */}
      <div className="result-error-type">
        <FaExclamationTriangle className="error-type-icon" />
        <span className="error-type-label">Detected Error</span>
        <span className="error-type-badge">{result.error_type}</span>
      </div>

      {/* ─── Static Analysis Section ─── */}
      {hasStaticIssues && (
        <div className="result-card static-analysis-card" id="static-analysis-card">
          <div className="result-card-header">
            <FaBug className="card-icon static-icon" />
            <h3 className="card-title">
              Static Analysis
              <span className="issue-count-badge">{staticAnalysis.issue_count} issue{staticAnalysis.issue_count !== 1 ? 's' : ''}</span>
            </h3>
          </div>

          {/* Severity Filter Pills */}
          <div className="severity-filters">
            <button
              className={`severity-pill ${filterSeverity === 'all' ? 'active' : ''}`}
              onClick={() => setFilterSeverity('all')}
            >
              All ({staticAnalysis.issue_count})
            </button>
            {severityCounts.error > 0 && (
              <button
                className={`severity-pill severity-pill-error ${filterSeverity === 'error' ? 'active' : ''}`}
                onClick={() => setFilterSeverity('error')}
              >
                <FaTimesCircle /> Errors ({severityCounts.error})
              </button>
            )}
            {severityCounts.warning > 0 && (
              <button
                className={`severity-pill severity-pill-warning ${filterSeverity === 'warning' ? 'active' : ''}`}
                onClick={() => setFilterSeverity('warning')}
              >
                <FaExclamationCircle /> Warnings ({severityCounts.warning})
              </button>
            )}
            {severityCounts.info > 0 && (
              <button
                className={`severity-pill severity-pill-info ${filterSeverity === 'info' ? 'active' : ''}`}
                onClick={() => setFilterSeverity('info')}
              >
                <FaInfoCircle /> Info ({severityCounts.info})
              </button>
            )}
          </div>

          {/* Issues List */}
          <div className="static-issues-list">
            {filteredIssues.map((issue, idx) => {
              const config = SEVERITY_CONFIG[issue.severity] || SEVERITY_CONFIG.info;
              const Icon = config.icon;
              return (
                <div key={idx} className={`static-issue ${config.className}`}>
                  <div className="issue-header">
                    <Icon className="issue-severity-icon" />
                    <span className="issue-line">Line {issue.line}</span>
                    <span className="issue-category">{issue.category}</span>
                  </div>
                  <p className="issue-message">{issue.message}</p>
                  <p className="issue-fix">
                    <FaWrench className="fix-icon" /> {issue.fix}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* No static issues message */}
      {staticAnalysis && staticAnalysis.issue_count === 0 && (
        <div className="result-card static-clean-card" id="static-clean-card">
          <div className="result-card-header">
            <FaCheckCircle className="card-icon clean-icon" />
            <h3 className="card-title">Static Analysis — Clean!</h3>
          </div>
          <p className="card-text">No syntax errors, common bugs, or code quality issues detected. Nice work! 🎉</p>
        </div>
      )}

      {/* Explanation Card */}
      <div className="result-card explanation-card" id="explanation-card">
        <div className="result-card-header">
          <FaLightbulb className="card-icon explanation-icon" />
          <h3 className="card-title">Explanation</h3>
        </div>
        <p className="card-text">{result.explanation}</p>
      </div>

      {/* Root Cause Card */}
      <div className="result-card root-cause-card" id="root-cause-card">
        <div className="result-card-header">
          <FaSearch className="card-icon root-cause-icon" />
          <h3 className="card-title">Root Cause</h3>
        </div>
        <p className="card-text">{result.root_cause}</p>
      </div>

      {/* Suggestions Card */}
      <div className="result-card suggestions-card" id="suggestions-card">
        <div className="result-card-header">
          <FaWrench className="card-icon suggestions-icon" />
          <h3 className="card-title">Suggestions</h3>
        </div>
        <ul className="suggestions-list">
          {result.suggestions.map((suggestion, i) => (
            <li key={i} className="suggestion-item">
              <FaChevronRight className="suggestion-arrow" />
              <span>{suggestion}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Fixed Code Card */}
      <div className="result-card fixed-code-card" id="fixed-code-card">
        <div className="result-card-header">
          <FaCheckCircle className="card-icon fixed-code-icon" />
          <h3 className="card-title">Suggested Fix</h3>
          <button
            className="copy-btn"
            onClick={handleCopy}
            id="copy-fixed-code-btn"
          >
            <FaCopy />
            <span>{copied ? 'Copied!' : 'Copy'}</span>
          </button>
        </div>
        <div className="code-block">
          <SyntaxHighlighter
            language={result.language}
            style={vscDarkPlus}
            customStyle={{
              margin: 0,
              padding: '16px',
              background: 'transparent',
              fontSize: '0.85rem',
              fontFamily: "'JetBrains Mono', monospace",
              lineHeight: '1.6',
            }}
            showLineNumbers
          >
            {result.fixed_code}
          </SyntaxHighlighter>
        </div>
      </div>
    </div>
  );
}
