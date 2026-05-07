import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import CodeInput from '../components/CodeInput';

// Mock Monaco Editor
vi.mock('@monaco-editor/react', () => ({
  default: ({ value, onChange }) => (
    <textarea
      data-testid="monaco-editor"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    />
  ),
}));

// Mock react-icons
vi.mock('react-icons/fa', () => ({
  FaPaperPlane: () => <span>send</span>,
  FaEraser: () => <span>clear</span>,
}));

vi.mock('react-icons/hi2', () => ({
  HiCodeBracket: () => <span>code</span>,
}));

describe('CodeInput', () => {
  const mockSubmit = vi.fn();

  it('renders language selector with all languages', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);
    expect(screen.getByText('Python')).toBeInTheDocument();
    expect(screen.getByText('JavaScript')).toBeInTheDocument();
    expect(screen.getByText('TypeScript')).toBeInTheDocument();
    expect(screen.getByText('Java')).toBeInTheDocument();
    expect(screen.getByText('C++')).toBeInTheDocument();
    expect(screen.getByText('Go')).toBeInTheDocument();
    expect(screen.getByText('Rust')).toBeInTheDocument();
    expect(screen.getByText('C#')).toBeInTheDocument();
  });

  it('renders the code editor', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);
    expect(screen.getByTestId('monaco-editor')).toBeInTheDocument();
  });

  it('renders the error textarea', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);
    const textarea = screen.getByPlaceholderText(/Paste the error message/i);
    expect(textarea).toBeInTheDocument();
  });

  it('disables submit button when inputs are empty', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);
    const submitBtn = screen.getByRole('button', { name: /debug code/i });
    expect(submitBtn).toBeDisabled();
  });

  it('enables submit button when both inputs have values', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);

    const editor = screen.getByTestId('monaco-editor');
    fireEvent.change(editor, { target: { value: 'print("hello")' } });

    const errorInput = screen.getByPlaceholderText(/Paste the error message/i);
    fireEvent.change(errorInput, { target: { value: 'SyntaxError' } });

    const submitBtn = screen.getByRole('button', { name: /debug code/i });
    expect(submitBtn).not.toBeDisabled();
  });

  it('calls onSubmit with correct arguments', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);

    const editor = screen.getByTestId('monaco-editor');
    fireEvent.change(editor, { target: { value: 'print(x)' } });

    const errorInput = screen.getByPlaceholderText(/Paste the error message/i);
    fireEvent.change(errorInput, {
      target: { value: "NameError: name 'x' is not defined" },
    });

    const form = screen.getByRole('button', { name: /debug code/i });
    fireEvent.click(form);

    expect(mockSubmit).toHaveBeenCalledWith(
      'print(x)',
      "NameError: name 'x' is not defined",
      'python'
    );
  });

  it('changes language when chip is clicked', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);

    const jsChip = screen.getByText('JavaScript');
    fireEvent.click(jsChip);

    // The JS chip should now be active
    expect(jsChip.closest('.language-chip')).toHaveClass('active');
  });

  it('shows loading state when loading is true', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={true} />);
    expect(screen.getByText('Analyzing...')).toBeInTheDocument();
  });

  it('clears inputs when clear button is clicked', () => {
    render(<CodeInput onSubmit={mockSubmit} loading={false} />);

    const editor = screen.getByTestId('monaco-editor');
    fireEvent.change(editor, { target: { value: 'some code' } });

    const errorInput = screen.getByPlaceholderText(/Paste the error message/i);
    fireEvent.change(errorInput, { target: { value: 'some error' } });

    const clearBtn = screen.getByRole('button', { name: /clear/i });
    fireEvent.click(clearBtn);

    expect(editor).toHaveValue('');
    expect(errorInput).toHaveValue('');
  });
});
