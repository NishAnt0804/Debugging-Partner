"""
Unit tests for the AI analysis engine.
"""

import pytest
from app.ai_engine import analyze_error, detect_generic_error_type, generate_fix


class TestAnalyzeErrorPython:
    """Tests for Python error analysis."""

    def test_name_error(self):
        code = "print(x)"
        error = "NameError: name 'x' is not defined"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "NameError"
        assert "x" in result["explanation"]
        assert result["confidence"] == 0.85
        assert len(result["suggestions"]) > 0
        assert result["fixed_code"] != ""

    def test_index_error(self):
        code = "my_list = [1, 2, 3]\nprint(my_list[5])"
        error = "IndexError: list index out of range"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "IndexError"
        assert "index" in result["explanation"].lower()
        assert result["confidence"] == 0.85

    def test_key_error(self):
        code = "d = {'a': 1}\nprint(d['b'])"
        error = "KeyError: 'b'"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "KeyError"
        assert result["confidence"] == 0.85

    def test_syntax_error(self):
        code = "if True\n    print('hello')"
        error = "SyntaxError: expected ':'"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "SyntaxError"
        assert result["confidence"] == 0.85

    def test_zero_division_error(self):
        code = "x = 10 / 0"
        error = "ZeroDivisionError: division by zero"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "ZeroDivisionError"
        assert result["confidence"] == 0.85

    def test_attribute_error(self):
        code = "x = 5\nx.append(3)"
        error = "AttributeError: 'int' object has no attribute 'append'"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "AttributeError"
        assert "int" in result["explanation"]
        assert "append" in result["explanation"]

    def test_import_error(self):
        code = "import nonexistent_module"
        error = "ImportError: No module named 'nonexistent_module'"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "ImportError"

    def test_type_error_arguments(self):
        code = "def foo(a): pass\nfoo(1, 2)"
        error = "TypeError: foo() takes 1 positional argument but 2 were given"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "TypeError"

    def test_indentation_error(self):
        code = "def foo():\nprint('hello')"
        error = "IndentationError: expected an indented block"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "IndentationError"

    def test_recursion_error(self):
        code = "def f(): f()\nf()"
        error = "RecursionError: maximum recursion depth exceeded"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "RecursionError"

    def test_value_error(self):
        code = "int('abc')"
        error = "ValueError: invalid literal for int() with base 10: 'abc'"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "ValueError"

    def test_file_not_found_error(self):
        code = "open('missing.txt')"
        error = "FileNotFoundError: [Errno 2] No such file or directory: 'missing.txt'"
        result = analyze_error(code, error, "python")

        assert result["error_type"] == "FileNotFoundError"


class TestAnalyzeErrorJavaScript:
    """Tests for JavaScript error analysis."""

    def test_cannot_read_properties_undefined(self):
        code = "const x = undefined;\nconsole.log(x.name);"
        error = "TypeError: Cannot read properties of undefined"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "TypeError"
        assert result["confidence"] == 0.85

    def test_reference_error(self):
        code = "console.log(myVar);"
        error = "ReferenceError: myVar is not defined"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "ReferenceError"

    def test_not_a_function(self):
        code = "const x = 5;\nx();"
        error = "TypeError: x is not a function"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "TypeError"

    def test_unexpected_token(self):
        code = "const obj = {a: 1,};"
        error = "SyntaxError: Unexpected token }"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "SyntaxError"

    def test_max_call_stack(self):
        code = "function f() { f(); }\nf();"
        error = "RangeError: Maximum call stack size exceeded"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "RangeError"

    def test_const_assignment(self):
        code = "const x = 5;\nx = 10;"
        error = "TypeError: Assignment to constant variable"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "TypeError"

    def test_unhandled_promise(self):
        code = "fetch('/api').then(r => r.json())"
        error = "Uncaught (in promise) Error: Network failure"
        result = analyze_error(code, error, "javascript")

        assert result["error_type"] == "UnhandledPromiseRejection"


class TestAnalyzeErrorJava:
    """Tests for Java error analysis."""

    def test_null_pointer(self):
        code = "String s = null;\ns.length();"
        error = "NullPointerException"
        result = analyze_error(code, error, "java")

        assert result["error_type"] == "NullPointerException"

    def test_array_index_out_of_bounds(self):
        code = "int[] arr = new int[3];\narr[5] = 1;"
        error = "ArrayIndexOutOfBoundsException"
        result = analyze_error(code, error, "java")

        assert result["error_type"] == "ArrayIndexOutOfBoundsException"

    def test_stack_overflow(self):
        code = "void f() { f(); }"
        error = "StackOverflowError"
        result = analyze_error(code, error, "java")

        assert result["error_type"] == "StackOverflowError"


class TestAnalyzeErrorCpp:
    """Tests for C++ error analysis."""

    def test_segfault(self):
        code = "int* p = nullptr;\n*p = 5;"
        error = "segmentation fault (core dumped)"
        result = analyze_error(code, error, "cpp")

        assert result["error_type"] == "Segmentation Fault"

    def test_undefined_reference(self):
        code = "void foo();\nint main() { foo(); }"
        error = "undefined reference to `foo()'"
        result = analyze_error(code, error, "cpp")

        assert result["error_type"] == "Linker Error"


class TestAnalyzeErrorGo:
    """Tests for Go error analysis."""

    def test_undefined(self):
        code = "fmt.Println(x)"
        error = "undefined: x"
        result = analyze_error(code, error, "go")

        assert result["error_type"] == "CompileError"

    def test_nil_pointer(self):
        code = "var p *int\n*p = 5"
        error = "nil pointer dereference"
        result = analyze_error(code, error, "go")

        assert result["error_type"] == "Runtime Panic"


class TestGenericDetection:
    """Tests for generic error type detection."""

    def test_detect_syntax(self):
        assert detect_generic_error_type("Some syntax problem") == "Syntax Error"

    def test_detect_type(self):
        assert detect_generic_error_type("Type mismatch found") == "Type Error"

    def test_detect_reference(self):
        assert detect_generic_error_type("undefined variable") == "Reference Error"

    def test_detect_memory(self):
        assert detect_generic_error_type("memory overflow detected") == "Memory Error"

    def test_detect_timeout(self):
        assert detect_generic_error_type("request timeout") == "Timeout Error"

    def test_detect_permission(self):
        assert detect_generic_error_type("permission denied") == "Permission Error"

    def test_detect_network(self):
        assert detect_generic_error_type("connection refused") == "Network Error"

    def test_detect_import(self):
        assert detect_generic_error_type("import failed for module") == "Import Error"

    def test_detect_runtime(self):
        assert detect_generic_error_type("unknown error occurred") == "Runtime Error"


class TestFallbackAnalysis:
    """Tests for fallback when no pattern matches."""

    def test_unknown_error(self):
        code = "some code"
        error = "Something went completely wrong"
        result = analyze_error(code, error, "python")

        assert result["confidence"] == 0.55
        assert result["error_type"] == "Runtime Error"
        assert len(result["suggestions"]) > 0

    def test_unsupported_language(self):
        code = "let x = 5"
        error = "error: unknown"
        result = analyze_error(code, error, "rust")

        assert result["confidence"] == 0.55
        assert result["fixed_code"] != ""


class TestFixGeneration:
    """Tests for code fix generation."""

    def test_python_name_error_fix(self):
        code = "print(x)"
        fixed = generate_fix(code, "NameError: name 'x' is not defined", "python", "NameError")
        assert "x = None" in fixed or "x" in fixed

    def test_python_key_error_fix(self):
        code = "d['key']"
        fixed = generate_fix(code, "KeyError: 'key'", "python", "KeyError")
        assert ".get(" in fixed

    def test_javascript_null_fix(self):
        code = "obj.prop.value"
        fixed = generate_fix(code, "Cannot read properties of undefined", "javascript", "TypeError")
        assert "?." in fixed

    def test_javascript_reference_fix(self):
        code = "console.log(myVar)"
        fixed = generate_fix(code, "ReferenceError: myVar is not defined", "javascript", "ReferenceError")
        assert "let myVar" in fixed

    def test_java_null_fix(self):
        code = "obj.method()"
        fixed = generate_fix(code, "NullPointerException", "java", "NullPointerException")
        assert "null" in fixed

    def test_generic_fix(self):
        code = "some code"
        fixed = generate_fix(code, "unknown error", "rust", "RuntimeError")
        assert "TODO" in fixed or "some code" in fixed
