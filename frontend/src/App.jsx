import { useState, useCallback } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import Header from './components/Header';
import CodeInput from './components/CodeInput';
import ResultPanel from './components/ResultPanel';
import HistorySidebar from './components/HistorySidebar';
import { useDebug } from './hooks/useDebug';
import { useHistory } from './hooks/useHistory';
import { getSession } from './services/api';
import './App.css';

function App() {
  const { result, loading, error, submitDebug, clearResult } = useDebug();
  const { sessions, loading: historyLoading, fetchHistory, removeSession } = useHistory();
  const [selectedResult, setSelectedResult] = useState(null);

  const handleSubmit = useCallback(async (code, errorMessage, language, analysisMode = 'full') => {
    try {
      const data = await submitDebug(code, errorMessage, language, analysisMode);
      toast.success('Analysis complete!', {
        icon: '🎯',
        style: {
          background: '#151c2e',
          color: '#f0f2f5',
          border: '1px solid rgba(108, 92, 231, 0.3)',
        },
      });
      setSelectedResult(null);
      fetchHistory();
    } catch {
      toast.error('Failed to analyze code. Please try again.', {
        style: {
          background: '#151c2e',
          color: '#f0f2f5',
          border: '1px solid rgba(225, 112, 85, 0.3)',
        },
      });
    }
  }, [submitDebug, fetchHistory]);

  const handleSelectSession = useCallback(async (sessionId) => {
    try {
      const data = await getSession(sessionId);
      setSelectedResult(data);
      clearResult();
    } catch {
      toast.error('Failed to load session.', {
        style: {
          background: '#151c2e',
          color: '#f0f2f5',
          border: '1px solid rgba(225, 112, 85, 0.3)',
        },
      });
    }
  }, [clearResult]);

  const handleDelete = useCallback(async (id) => {
    await removeSession(id);
    if (selectedResult?.id === id) {
      setSelectedResult(null);
    }
    toast.success('Session deleted', {
      icon: '🗑️',
      style: {
        background: '#151c2e',
        color: '#f0f2f5',
        border: '1px solid rgba(108, 92, 231, 0.3)',
      },
    });
  }, [removeSession, selectedResult]);

  const displayResult = selectedResult || result;

  return (
    <div className="app">
      <Toaster position="top-right" />
      <Header />

      <main className="app-main">
        <div className="app-layout">
          {/* Main Content */}
          <div className="app-content">
            {/* Input Section */}
            <section className="app-section" id="input-section">
              <div className="section-header">
                <h2 className="section-title">Submit Your Code</h2>
                <p className="section-description">
                  Paste your code below. Add an error message for runtime debugging, or scan the code directly for issues.
                </p>
              </div>
              <CodeInput onSubmit={handleSubmit} loading={loading} />
            </section>

            {/* Error Message */}
            {error && (
              <div className="app-error" id="error-message">
                <span className="error-icon">⚠️</span>
                <span>{error}</span>
              </div>
            )}

            {/* Results Section */}
            {displayResult && (
              <section className="app-section results-section" id="results-section">
                <div className="section-header">
                  <h2 className="section-title">
                    {selectedResult ? '📋 Session Result' : '🔍 Analysis Result'}
                  </h2>
                  <p className="section-description">
                    AI-generated debugging insights and recommended fix
                  </p>
                </div>
                <ResultPanel result={displayResult} />
              </section>
            )}

            {/* Empty State */}
            {!displayResult && !loading && (
              <div className="app-empty-state" id="empty-state">
                <div className="empty-state-content">
                  <div className="empty-state-icon">🐛</div>
                  <h3 className="empty-state-title">Ready to Debug</h3>
                  <p className="empty-state-text">
                    Submit your code snippet and error message above to get AI-powered debugging insights.
                  </p>
                  <div className="empty-state-features">
                    <div className="feature-item">
                      <span className="feature-icon">⚡</span>
                      <span>Instant Analysis</span>
                    </div>
                    <div className="feature-item">
                      <span className="feature-icon">🔧</span>
                      <span>Auto-Fix Generation</span>
                    </div>
                    <div className="feature-item">
                      <span className="feature-icon">📚</span>
                      <span>8 Languages</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <HistorySidebar
            sessions={sessions}
            loading={historyLoading}
            onSelect={handleSelectSession}
            onDelete={handleDelete}
          />
        </div>
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Built with React, FastAPI & MongoDB — AI Debugging Partner © 2025</p>
      </footer>
    </div>
  );
}

export default App;
