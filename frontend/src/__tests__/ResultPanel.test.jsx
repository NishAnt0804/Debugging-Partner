import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import ResultPanel from '../components/ResultPanel';

// Mock react-syntax-highlighter
vi.mock('react-syntax-highlighter', () => ({
  Prism: ({ children }) => <pre data-testid="syntax-highlighter">{children}</pre>,
}));

vi.mock('react-syntax-highlighter/dist/esm/styles/prism', () => ({
  vscDarkPlus: {},
}));

// Mock react-icons
vi.mock('react-icons/fa', () => ({
  FaLightbulb: () => <span>💡</span>,
  FaCheckCircle: () => <span>✅</span>,
  FaCopy: () => <span>📋</span>,
  FaExclamationTriangle: () => <span>⚠️</span>,
  FaSearch: () => <span>🔍</span>,
  FaWrench: () => <span>🔧</span>,
  FaChevronRight: () => <span>▶</span>,
}));

vi.mock('react-icons/hi2', () => ({
  HiSparkles: () => <span>✨</span>,
}));

const mockResult = {
  id: 'test-123',
  code: 'print(x)',
  error_message: "NameError: name 'x' is not defined",
  language: 'python',
  error_type: 'NameError',
  explanation: "Python cannot find a variable named 'x'.",
  root_cause: "The identifier 'x' is used before being defined.",
  suggestions: [
    'Check for typos in the variable name',
    "Ensure 'x' is defined before use",
  ],
  fixed_code: 'x = None\nprint(x)',
  confidence: 0.85,
};

describe('ResultPanel', () => {
  it('returns null when no result is provided', () => {
    const { container } = render(<ResultPanel result={null} />);
    expect(container.firstChild).toBeNull();
  });

  it('renders the confidence percentage', () => {
    render(<ResultPanel result={mockResult} />);
    expect(screen.getByText('85%')).toBeInTheDocument();
  });

  it('renders the error type badge', () => {
    render(<ResultPanel result={mockResult} />);
    expect(screen.getByText('NameError')).toBeInTheDocument();
  });

  it('renders the explanation', () => {
    render(<ResultPanel result={mockResult} />);
    expect(screen.getByText(/Python cannot find a variable named/)).toBeInTheDocument();
  });

  it('renders the root cause', () => {
    render(<ResultPanel result={mockResult} />);
    expect(screen.getByText(/The identifier 'x' is used before being defined/)).toBeInTheDocument();
  });

  it('renders all suggestions', () => {
    render(<ResultPanel result={mockResult} />);
    expect(screen.getByText('Check for typos in the variable name')).toBeInTheDocument();
    expect(screen.getByText("Ensure 'x' is defined before use")).toBeInTheDocument();
  });

  it('renders the fixed code', () => {
    render(<ResultPanel result={mockResult} />);
    const codeBlock = screen.getByTestId('syntax-highlighter');
    expect(codeBlock).toHaveTextContent('x = None');
  });

  it('shows high confidence style for >= 80%', () => {
    render(<ResultPanel result={mockResult} />);
    const confidenceValue = screen.getByText('85%');
    expect(confidenceValue).toHaveClass('high');
  });

  it('shows medium confidence style for 60-79%', () => {
    render(<ResultPanel result={{ ...mockResult, confidence: 0.65 }} />);
    const confidenceValue = screen.getByText('65%');
    expect(confidenceValue).toHaveClass('medium');
  });

  it('shows low confidence style for < 60%', () => {
    render(<ResultPanel result={{ ...mockResult, confidence: 0.4 }} />);
    const confidenceValue = screen.getByText('40%');
    expect(confidenceValue).toHaveClass('low');
  });

  it('has a copy button for fixed code', () => {
    render(<ResultPanel result={mockResult} />);
    const copyBtn = screen.getByRole('button', { name: /copy/i });
    expect(copyBtn).toBeInTheDocument();
  });

  it('copies fixed code to clipboard when copy button is clicked', async () => {
    const mockWriteText = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, {
      clipboard: { writeText: mockWriteText },
    });

    render(<ResultPanel result={mockResult} />);
    const copyBtn = screen.getByRole('button', { name: /copy/i });
    fireEvent.click(copyBtn);

    expect(mockWriteText).toHaveBeenCalledWith('x = None\nprint(x)');
  });
});
