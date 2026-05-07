import { FaBug, FaGithub } from 'react-icons/fa';
import { HiSparkles } from 'react-icons/hi2';
import './Header.css';

export default function Header() {
  return (
    <header className="header">
      <div className="header-bg-glow" />
      <div className="header-content">
        <div className="header-brand">
          <div className="header-logo">
            <FaBug className="header-logo-icon" />
            <HiSparkles className="header-sparkle" />
          </div>
          <div className="header-title-group">
            <h1 className="header-title">
              AI Debugging <span className="header-title-accent">Partner</span>
            </h1>
            <p className="header-subtitle">
              Real-time error analysis & automated code fixes
            </p>
          </div>
        </div>
        <div className="header-actions">
          <div className="header-status">
            <span className="header-status-dot" />
            <span className="header-status-text">AI Engine Active</span>
          </div>
          <a
            href="https://github.com"
            target="_blank"
            rel="noopener noreferrer"
            className="header-github"
            aria-label="GitHub"
          >
            <FaGithub />
          </a>
        </div>
      </div>
    </header>
  );
}
