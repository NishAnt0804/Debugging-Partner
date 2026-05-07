import { FaHistory, FaTrash, FaClock, FaCode } from 'react-icons/fa';
import './HistorySidebar.css';

const LANG_ICONS = {
  python: '🐍',
  javascript: '⚡',
  typescript: '🔷',
  java: '☕',
  cpp: '⚙️',
  go: '🐹',
  rust: '🦀',
  csharp: '🎯',
};

export default function HistorySidebar({ sessions, loading, onSelect, onDelete }) {
  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now - date;
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);

    if (minutes < 1) return 'just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    if (days < 7) return `${days}d ago`;
    return date.toLocaleDateString();
  };

  return (
    <aside className="history-sidebar glass" id="history-sidebar">
      <div className="sidebar-header">
        <FaHistory className="sidebar-header-icon" />
        <h2 className="sidebar-title">History</h2>
        <span className="sidebar-count">{sessions.length}</span>
      </div>

      <div className="sidebar-content">
        {loading ? (
          <div className="sidebar-loading">
            <div className="loading-skeleton" />
            <div className="loading-skeleton short" />
            <div className="loading-skeleton" />
          </div>
        ) : sessions.length === 0 ? (
          <div className="sidebar-empty">
            <FaCode className="empty-icon" />
            <p className="empty-text">No debugging sessions yet</p>
            <p className="empty-subtext">Submit code to get started</p>
          </div>
        ) : (
          <ul className="session-list">
            {sessions.map((session, index) => (
              <li
                key={session.id}
                className="session-item"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <button
                  className="session-btn"
                  onClick={() => onSelect(session.id)}
                  id={`session-${session.id}`}
                >
                  <div className="session-top">
                    <span className="session-lang-icon">
                      {LANG_ICONS[session.language] || '📄'}
                    </span>
                    <span className="session-error-type">{session.error_type}</span>
                  </div>
                  <p className="session-error-msg">
                    {session.error_message}
                  </p>
                  <div className="session-meta">
                    <FaClock className="meta-icon" />
                    <span>{formatDate(session.created_at)}</span>
                  </div>
                </button>
                <button
                  className="session-delete"
                  onClick={(e) => {
                    e.stopPropagation();
                    onDelete(session.id);
                  }}
                  aria-label="Delete session"
                  id={`delete-session-${session.id}`}
                >
                  <FaTrash />
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </aside>
  );
}
