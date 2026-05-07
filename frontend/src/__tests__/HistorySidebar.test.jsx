import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import HistorySidebar from '../components/HistorySidebar';

// Mock react-icons
vi.mock('react-icons/fa', () => ({
  FaHistory: () => <span>📜</span>,
  FaTrash: () => <span>🗑️</span>,
  FaClock: () => <span>🕐</span>,
  FaCode: () => <span>💻</span>,
}));

const mockSessions = [
  {
    id: 'session-1',
    language: 'python',
    error_type: 'NameError',
    error_message: "NameError: name 'x' is not defined",
    created_at: new Date().toISOString(),
  },
  {
    id: 'session-2',
    language: 'javascript',
    error_type: 'TypeError',
    error_message: 'TypeError: Cannot read properties of undefined',
    created_at: new Date(Date.now() - 3600000).toISOString(),
  },
];

describe('HistorySidebar', () => {
  const mockSelect = vi.fn();
  const mockDelete = vi.fn();

  it('renders the sidebar title', () => {
    render(
      <HistorySidebar
        sessions={[]}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    expect(screen.getByText('History')).toBeInTheDocument();
  });

  it('shows empty state when no sessions', () => {
    render(
      <HistorySidebar
        sessions={[]}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    expect(screen.getByText('No debugging sessions yet')).toBeInTheDocument();
    expect(screen.getByText('Submit code to get started')).toBeInTheDocument();
  });

  it('shows loading skeletons when loading', () => {
    const { container } = render(
      <HistorySidebar
        sessions={[]}
        loading={true}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    const skeletons = container.querySelectorAll('.loading-skeleton');
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it('renders session count badge', () => {
    render(
      <HistorySidebar
        sessions={mockSessions}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    expect(screen.getByText('2')).toBeInTheDocument();
  });

  it('renders session error types', () => {
    render(
      <HistorySidebar
        sessions={mockSessions}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    expect(screen.getByText('NameError')).toBeInTheDocument();
    expect(screen.getByText('TypeError')).toBeInTheDocument();
  });

  it('renders session error messages', () => {
    render(
      <HistorySidebar
        sessions={mockSessions}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    expect(
      screen.getByText("NameError: name 'x' is not defined")
    ).toBeInTheDocument();
  });

  it('calls onSelect when a session is clicked', () => {
    render(
      <HistorySidebar
        sessions={mockSessions}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    const sessionBtn = screen.getByText('NameError').closest('.session-btn');
    fireEvent.click(sessionBtn);
    expect(mockSelect).toHaveBeenCalledWith('session-1');
  });

  it('shows relative time for sessions', () => {
    render(
      <HistorySidebar
        sessions={mockSessions}
        loading={false}
        onSelect={mockSelect}
        onDelete={mockDelete}
      />
    );
    expect(screen.getByText('just now')).toBeInTheDocument();
    expect(screen.getByText('1h ago')).toBeInTheDocument();
  });
});
