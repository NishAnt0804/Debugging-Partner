import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import Header from '../components/Header';

// Mock react-icons
vi.mock('react-icons/fa', () => ({
  FaBug: () => <span data-testid="bug-icon">bug</span>,
  FaGithub: () => <span data-testid="github-icon">github</span>,
}));

vi.mock('react-icons/hi2', () => ({
  HiSparkles: () => <span data-testid="sparkle-icon">sparkle</span>,
}));

describe('Header', () => {
  it('renders the header title', () => {
    render(<Header />);
    expect(screen.getByText('AI Debugging')).toBeInTheDocument();
    expect(screen.getByText('Partner')).toBeInTheDocument();
  });

  it('renders the subtitle', () => {
    render(<Header />);
    expect(
      screen.getByText('Real-time error analysis & automated code fixes')
    ).toBeInTheDocument();
  });

  it('shows AI Engine Active status', () => {
    render(<Header />);
    expect(screen.getByText('AI Engine Active')).toBeInTheDocument();
  });

  it('renders the GitHub link', () => {
    render(<Header />);
    const link = screen.getByLabelText('GitHub');
    expect(link).toBeInTheDocument();
    expect(link).toHaveAttribute('href', 'https://github.com');
    expect(link).toHaveAttribute('target', '_blank');
  });

  it('renders logo icons', () => {
    render(<Header />);
    expect(screen.getByTestId('bug-icon')).toBeInTheDocument();
    expect(screen.getByTestId('sparkle-icon')).toBeInTheDocument();
  });
});
