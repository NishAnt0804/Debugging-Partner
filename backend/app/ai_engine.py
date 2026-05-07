"""
AI-powered error analysis engine.
Provides pattern-based error detection, explanation, and automated fix generation.
"""

import re
from typing import Dict, List, Tuple


# ─── Error Pattern Database ─────────────────────────────────────────────────

PYTHON_PATTERNS = {
    r"NameError: name '(\w+)' is not defined": {
        "type": "NameError",
        "explanation": "Python cannot find a variable or function named '{0}'. This typically occurs when you use a variable before defining it, misspell a name, or forget to import a module.",
        "root_cause": "The identifier '{0}' is used before being defined or is misspelled.",
        "suggestions": [
            "Check for typos in the variable/function name '{0}'",
            "Ensure '{0}' is defined before it is used",
            "If '{0}' is from a module, add the appropriate import statement",
            "Check variable scope — it may be defined in a different scope"
        ]
    },
    r"TypeError: (.+) takes (\d+) positional arguments? but (\d+) (?:was|were) given": {
        "type": "TypeError",
        "explanation": "The function {0} expects {1} argument(s) but received {2}. This is a function signature mismatch.",
        "root_cause": "Incorrect number of arguments passed to function {0}.",
        "suggestions": [
            "Check the function definition of {0} and match the argument count",
            "If this is a class method, remember that 'self' counts as the first parameter",
            "Use *args or **kwargs if the function needs variable arguments"
        ]
    },
    r"IndentationError: (.+)": {
        "type": "IndentationError",
        "explanation": "Python relies on consistent indentation to define code blocks. The error '{0}' indicates mixed or incorrect indentation.",
        "root_cause": "Inconsistent indentation — likely mixing tabs and spaces.",
        "suggestions": [
            "Use consistent indentation (4 spaces per level is recommended)",
            "Configure your editor to convert tabs to spaces",
            "Check the line mentioned in the error for misaligned indentation"
        ]
    },
    r"SyntaxError: (.+)": {
        "type": "SyntaxError",
        "explanation": "Python's parser encountered invalid syntax: '{0}'. This means the code structure doesn't conform to Python's grammar rules.",
        "root_cause": "Invalid Python syntax detected.",
        "suggestions": [
            "Check for missing colons, parentheses, or brackets",
            "Verify string quotes are properly matched",
            "Look for invalid characters or operators",
            "Ensure proper keyword usage (if/else/for/while)"
        ]
    },
    r"IndexError: list index out of range": {
        "type": "IndexError",
        "explanation": "You're trying to access a list element at an index that doesn't exist. Lists are zero-indexed, so a list of length N has valid indices 0 to N-1.",
        "root_cause": "Accessing a list with an index >= len(list) or < -len(list).",
        "suggestions": [
            "Check the list length before accessing by index",
            "Use try/except to handle IndexError gracefully",
            "Verify loop bounds when iterating with indices",
            "Consider using enumerate() instead of manual indexing"
        ]
    },
    r"KeyError: (.+)": {
        "type": "KeyError",
        "explanation": "The dictionary key {0} does not exist. This happens when you try to access a dictionary with a key that hasn't been added.",
        "root_cause": "Attempting to access non-existent dictionary key {0}.",
        "suggestions": [
            "Use dict.get(key, default) to safely access keys",
            "Check if the key exists with 'if key in dict'",
            "Use collections.defaultdict for automatic default values",
            "Verify the key spelling and type"
        ]
    },
    r"AttributeError: '(\w+)' object has no attribute '(\w+)'": {
        "type": "AttributeError",
        "explanation": "The object of type '{0}' doesn't have an attribute or method named '{1}'. This usually means a typo or using the wrong method.",
        "root_cause": "Attribute '{1}' does not exist on type '{0}'.",
        "suggestions": [
            "Check for typos in the attribute name '{1}'",
            "Verify the object type is what you expect",
            "Use dir(object) to list available attributes",
            "The object might be None — add a None check"
        ]
    },
    r"ZeroDivisionError": {
        "type": "ZeroDivisionError",
        "explanation": "Division by zero is mathematically undefined. The denominator in your division operation evaluates to zero.",
        "root_cause": "A division or modulo operation has a zero divisor.",
        "suggestions": [
            "Add a check: if denominator != 0 before dividing",
            "Use try/except ZeroDivisionError to handle gracefully",
            "Trace back where the denominator value comes from",
            "Consider using a small epsilon value for float comparisons"
        ]
    },
    r"ImportError: No module named '(\w+)'": {
        "type": "ImportError",
        "explanation": "Python cannot find the module '{0}'. It's either not installed or the name is incorrect.",
        "root_cause": "Module '{0}' is not installed or not in the Python path.",
        "suggestions": [
            "Install the module: pip install {0}",
            "Check if you're in the correct virtual environment",
            "Verify the module name spelling",
            "Ensure the module is compatible with your Python version"
        ]
    },
    r"TypeError: unsupported operand type": {
        "type": "TypeError",
        "explanation": "You're performing an operation between incompatible types, like adding a string and an integer.",
        "root_cause": "Type mismatch in an arithmetic or comparison operation.",
        "suggestions": [
            "Convert types explicitly using int(), str(), float()",
            "Check variable types with type() before operations",
            "Ensure function return values are the expected types",
            "Use isinstance() checks where appropriate"
        ]
    },
    r"ValueError: (.+)": {
        "type": "ValueError",
        "explanation": "A function received an argument of the right type but inappropriate value: '{0}'.",
        "root_cause": "Invalid value provided to a function or operation.",
        "suggestions": [
            "Validate input data before passing to functions",
            "Add try/except ValueError for user input handling",
            "Check for empty strings when converting to numbers",
            "Verify data format matches expected format"
        ]
    },
    r"RecursionError": {
        "type": "RecursionError",
        "explanation": "The maximum recursion depth has been exceeded. This usually means infinite recursion — a function keeps calling itself without reaching a base case.",
        "root_cause": "Missing or incorrect base case in recursive function.",
        "suggestions": [
            "Add or fix the base case in your recursive function",
            "Consider converting recursion to iteration",
            "Use sys.setrecursionlimit() if more depth is genuinely needed",
            "Check for circular references in your data structures"
        ]
    },
    r"FileNotFoundError": {
        "type": "FileNotFoundError",
        "explanation": "The specified file or directory does not exist. The path may be incorrect or the file may have been moved/deleted.",
        "root_cause": "Attempting to access a file that does not exist at the given path.",
        "suggestions": [
            "Verify the file path is correct (use os.path.exists())",
            "Use absolute paths instead of relative paths",
            "Check for typos in the filename",
            "Ensure working directory is correct with os.getcwd()"
        ]
    }
}

JAVASCRIPT_PATTERNS = {
    r"TypeError: Cannot read propert(?:y|ies) of (undefined|null)": {
        "type": "TypeError",
        "explanation": "You're trying to access a property on a value that is {0}. This is one of the most common JavaScript errors.",
        "root_cause": "Accessing a property on an undefined or null reference.",
        "suggestions": [
            "Add null/undefined checks before property access",
            "Use optional chaining: obj?.property",
            "Use nullish coalescing: value ?? defaultValue",
            "Check if async data has loaded before accessing it"
        ]
    },
    r"ReferenceError: (\w+) is not defined": {
        "type": "ReferenceError",
        "explanation": "The variable '{0}' has not been declared. JavaScript cannot find this identifier in the current scope.",
        "root_cause": "Variable '{0}' is used before declaration or is out of scope.",
        "suggestions": [
            "Declare the variable with let, const, or var",
            "Check for typos in the variable name",
            "Ensure the variable is imported if from another module",
            "Check variable scope (block vs function scope)"
        ]
    },
    r"SyntaxError: Unexpected token (.+)": {
        "type": "SyntaxError",
        "explanation": "The JavaScript parser found an unexpected token '{0}'. The code structure is invalid.",
        "root_cause": "Invalid JavaScript syntax near token '{0}'.",
        "suggestions": [
            "Check for missing or extra brackets, braces, or parentheses",
            "Verify commas in arrays and object literals",
            "Ensure arrow function syntax is correct",
            "Check for missing semicolons (if using a style that requires them)"
        ]
    },
    r"TypeError: (.+) is not a function": {
        "type": "TypeError",
        "explanation": "You're trying to call '{0}' as a function, but it's not callable. It might be undefined, null, or a different type.",
        "root_cause": "Attempting to invoke a non-function value.",
        "suggestions": [
            "Verify that '{0}' is properly defined as a function",
            "Check the import/require statement for this function",
            "Ensure you're not accidentally overwriting the function variable",
            "Check for correct this binding in class methods"
        ]
    },
    r"RangeError: Maximum call stack size exceeded": {
        "type": "RangeError",
        "explanation": "Infinite recursion detected. A function is calling itself repeatedly without a proper exit condition.",
        "root_cause": "Uncontrolled recursive function calls.",
        "suggestions": [
            "Add or fix the base case in recursive functions",
            "Check for circular event handler triggers",
            "Convert recursion to iteration for large datasets",
            "Verify that recursive calls converge toward the base case"
        ]
    },
    r"TypeError: Assignment to constant variable": {
        "type": "TypeError",
        "explanation": "You're trying to reassign a variable declared with 'const'. Constants cannot be reassigned after initialization.",
        "root_cause": "Attempting to reassign a const variable.",
        "suggestions": [
            "Use 'let' instead of 'const' if the variable needs reassignment",
            "For objects/arrays declared with const, you can modify properties but not reassign",
            "Consider if the variable really needs to change"
        ]
    },
    r"Uncaught \(in promise\)": {
        "type": "UnhandledPromiseRejection",
        "explanation": "A Promise was rejected but no error handler was attached. This can cause silent failures and hard-to-debug issues.",
        "root_cause": "Missing .catch() handler or try/catch in async function.",
        "suggestions": [
            "Add .catch() to Promise chains",
            "Wrap await calls in try/catch blocks",
            "Add a global unhandledrejection event listener",
            "Check the rejected value for the root error"
        ]
    }
}

JAVA_PATTERNS = {
    r"NullPointerException": {
        "type": "NullPointerException",
        "explanation": "You're calling a method or accessing a field on a null reference. This is the most common Java runtime error.",
        "root_cause": "An object reference is null when a non-null value is expected.",
        "suggestions": [
            "Add null checks before using object references",
            "Use Optional<T> to handle nullable values",
            "Initialize variables at declaration when possible",
            "Use Objects.requireNonNull() for parameter validation"
        ]
    },
    r"ArrayIndexOutOfBoundsException": {
        "type": "ArrayIndexOutOfBoundsException",
        "explanation": "You're accessing an array with an index that is negative or >= the array length.",
        "root_cause": "Array index is out of valid bounds [0, length-1].",
        "suggestions": [
            "Check array length before accessing elements",
            "Verify loop bounds (use < array.length, not <=)",
            "Use enhanced for-each loop when index isn't needed",
            "Consider using ArrayList for dynamic sizing"
        ]
    },
    r"ClassCastException": {
        "type": "ClassCastException",
        "explanation": "An object is being cast to a type it doesn't belong to.",
        "root_cause": "Invalid type casting between incompatible classes.",
        "suggestions": [
            "Use instanceof check before casting",
            "Review the class hierarchy",
            "Consider using generics to enforce type safety",
            "Use pattern matching (Java 16+) for cleaner checks"
        ]
    },
    r"StackOverflowError": {
        "type": "StackOverflowError",
        "explanation": "The call stack has exceeded its limit, typically due to infinite recursion.",
        "root_cause": "Unbounded recursive method calls.",
        "suggestions": [
            "Add or fix the base case in recursive methods",
            "Convert recursion to iteration",
            "Increase stack size with -Xss flag if needed",
            "Check for circular method calls"
        ]
    }
}

CPP_PATTERNS = {
    r"segmentation fault|SIGSEGV": {
        "type": "Segmentation Fault",
        "explanation": "The program tried to access memory it doesn't own. This is a critical memory safety error.",
        "root_cause": "Dereferencing null/invalid pointer or accessing out-of-bounds memory.",
        "suggestions": [
            "Check all pointers for nullptr before dereferencing",
            "Verify array bounds before access",
            "Use smart pointers (unique_ptr, shared_ptr) instead of raw pointers",
            "Use std::vector instead of raw arrays"
        ]
    },
    r"undefined reference to": {
        "type": "Linker Error",
        "explanation": "The linker cannot find the implementation of a declared function or variable.",
        "root_cause": "Function declared but not defined, or missing library linkage.",
        "suggestions": [
            "Ensure all declared functions have implementations",
            "Check that source files are included in the build",
            "Verify library paths and linking flags",
            "Check for name mangling issues with extern \"C\""
        ]
    }
}

GO_PATTERNS = {
    r"undefined: (\w+)": {
        "type": "CompileError",
        "explanation": "The identifier '{0}' is not defined in the current scope or package.",
        "root_cause": "Using an undeclared variable, function, or type.",
        "suggestions": [
            "Check for typos in the identifier name",
            "Ensure the function/variable is exported (capitalized) if from another package",
            "Add the missing import statement",
            "Verify the identifier is in scope"
        ]
    },
    r"cannot use .+ as .+ in": {
        "type": "TypeError",
        "explanation": "Type mismatch — you're passing a value of one type where another is expected.",
        "root_cause": "Incompatible types in assignment or function call.",
        "suggestions": [
            "Check the expected type in the function signature",
            "Use type conversion where appropriate",
            "Verify interface implementations",
            "Check pointer vs value receiver methods"
        ]
    },
    r"nil pointer dereference": {
        "type": "Runtime Panic",
        "explanation": "Attempting to use a nil pointer. This is similar to NullPointerException in Java.",
        "root_cause": "Dereferencing a pointer that is nil.",
        "suggestions": [
            "Add nil checks before using pointers",
            "Initialize pointers before use",
            "Check error returns from functions that may return nil",
            "Use the comma-ok idiom for map lookups"
        ]
    }
}

LANGUAGE_PATTERNS = {
    "python": PYTHON_PATTERNS,
    "javascript": JAVASCRIPT_PATTERNS,
    "typescript": JAVASCRIPT_PATTERNS,  # TS shares JS patterns
    "java": JAVA_PATTERNS,
    "cpp": CPP_PATTERNS,
    "go": GO_PATTERNS,
    "rust": {},
    "csharp": {},
}


def analyze_error(code: str, error_message: str, language: str) -> Dict:
    """
    Analyze code and error to produce an explanation and fix.
    Returns a dictionary with error_type, explanation, root_cause,
    suggestions, fixed_code, and confidence.
    """
    patterns = LANGUAGE_PATTERNS.get(language, {})
    best_match = None
    best_groups = ()

    # Find the best matching pattern
    for pattern, info in patterns.items():
        match = re.search(pattern, error_message, re.IGNORECASE)
        if match:
            best_match = info
            best_groups = match.groups()
            break

    if best_match:
        # Format the explanation with captured groups
        explanation = best_match["explanation"]
        root_cause = best_match["root_cause"]
        suggestions = list(best_match["suggestions"])
        error_type = best_match["type"]

        for i, group in enumerate(best_groups):
            placeholder = "{" + str(i) + "}"
            explanation = explanation.replace(placeholder, str(group))
            root_cause = root_cause.replace(placeholder, str(group))
            suggestions = [s.replace(placeholder, str(group)) for s in suggestions]

        fixed_code = generate_fix(code, error_message, language, error_type)
        confidence = 0.85
    else:
        # Generic fallback analysis
        error_type = detect_generic_error_type(error_message)
        explanation = f"The error '{error_message}' occurred in your {language} code. This appears to be a {error_type}."
        root_cause = f"The {error_type.lower()} suggests an issue with code logic or syntax."
        suggestions = generate_generic_suggestions(language, error_type)
        fixed_code = generate_fix(code, error_message, language, error_type)
        confidence = 0.55

    return {
        "error_type": error_type,
        "explanation": explanation,
        "root_cause": root_cause,
        "suggestions": suggestions,
        "fixed_code": fixed_code,
        "confidence": confidence,
    }


def detect_generic_error_type(error_message: str) -> str:
    """Detect error type from the error message text."""
    error_lower = error_message.lower()
    if "syntax" in error_lower:
        return "Syntax Error"
    if "type" in error_lower:
        return "Type Error"
    if "reference" in error_lower or "undefined" in error_lower:
        return "Reference Error"
    if "memory" in error_lower or "overflow" in error_lower:
        return "Memory Error"
    if "timeout" in error_lower:
        return "Timeout Error"
    if "permission" in error_lower or "access" in error_lower:
        return "Permission Error"
    if "network" in error_lower or "connection" in error_lower:
        return "Network Error"
    if "import" in error_lower or "module" in error_lower:
        return "Import Error"
    return "Runtime Error"


def generate_generic_suggestions(language: str, error_type: str) -> List[str]:
    """Generate generic suggestions based on language and error type."""
    common = [
        f"Review the error message carefully for line numbers and context",
        f"Add error handling (try/catch or try/except) around the problematic code",
        f"Use a debugger or print statements to trace variable values",
        f"Check the official {language} documentation for related patterns",
    ]
    return common


def generate_fix(code: str, error_message: str, language: str, error_type: str) -> str:
    """Generate a fixed version of the code based on the error analysis."""
    lines = code.split("\n")

    if language == "python":
        return _fix_python(code, lines, error_message, error_type)
    elif language in ("javascript", "typescript"):
        return _fix_javascript(code, lines, error_message, error_type)
    elif language == "java":
        return _fix_java(code, lines, error_message, error_type)
    else:
        return _add_generic_comment(code, language, error_type)


def _fix_python(code: str, lines: List[str], error: str, error_type: str) -> str:
    """Generate Python-specific fixes."""
    # NameError: add a variable definition
    name_match = re.search(r"NameError: name '(\w+)' is not defined", error)
    if name_match:
        var_name = name_match.group(1)
        return f"{var_name} = None  # TODO: Initialize with correct value\n{code}"

    # IndexError: add bounds checking
    if "IndexError" in error:
        fixed = "# Added bounds checking\n"
        for line in lines:
            idx_match = re.search(r'(\w+)\[(\w+)\]', line)
            if idx_match:
                arr, idx = idx_match.groups()
                fixed += f"if {idx} < len({arr}):\n    {line}\nelse:\n    print(f'Index {{{idx}}} out of range for {arr}')\n"
            else:
                fixed += line + "\n"
        return fixed.rstrip()

    # KeyError: use .get()
    if "KeyError" in error:
        fixed = code
        fixed = re.sub(
            r'(\w+)\[([\'"]?\w+[\'"]?)\]',
            r'\1.get(\2, None)',
            fixed
        )
        return f"# Using .get() for safe dictionary access\n{fixed}"

    # ZeroDivisionError: add zero check
    if "ZeroDivisionError" in error:
        fixed = "# Added zero division protection\n"
        for line in lines:
            if "/" in line and not line.lstrip().startswith("#"):
                div_match = re.search(r'(.+)/\s*(.+)', line)
                if div_match:
                    fixed += f"if {div_match.group(2).strip()} != 0:\n    {line}\nelse:\n    print('Warning: Division by zero avoided')\n"
                else:
                    fixed += line + "\n"
            else:
                fixed += line + "\n"
        return fixed.rstrip()

    # IndentationError: standardize indentation
    if "IndentationError" in error:
        fixed = "# Fixed indentation (standardized to 4 spaces)\n"
        for line in lines:
            stripped = line.lstrip()
            indent_level = (len(line) - len(stripped))
            # Rough normalization
            spaces = " " * ((indent_level // 2) * 4 if indent_level > 0 else 0)
            fixed += spaces + stripped + "\n"
        return fixed.rstrip()

    # SyntaxError: try common fixes
    if "SyntaxError" in error:
        fixed = code
        # Check for missing colons after control statements
        for i, line in enumerate(lines):
            stripped = line.strip()
            if re.match(r'^(if|elif|else|for|while|def|class|try|except|finally|with)\b', stripped):
                if not stripped.endswith(":"):
                    lines[i] = line.rstrip() + ":"
        return "# Fixed syntax (added missing colons)\n" + "\n".join(lines)

    # ImportError: add import suggestion
    import_match = re.search(r"No module named '(\w+)'", error)
    if import_match:
        module = import_match.group(1)
        return f"# Run: pip install {module}\nimport {module}\n\n{code}"

    return _add_generic_comment(code, "python", error_type)


def _fix_javascript(code: str, lines: List[str], error: str, error_type: str) -> str:
    """Generate JavaScript-specific fixes."""
    # TypeError: Cannot read properties of undefined/null
    if "Cannot read propert" in error:
        fixed = code
        # Add optional chaining
        fixed = re.sub(r'(\w+)\.(\w+)\.(\w+)', r'\1?.\2?.\3', fixed)
        fixed = re.sub(r'(\w+)\.(\w+)', r'\1?.\2', fixed)
        return f"// Added optional chaining for null safety\n{fixed}"

    # ReferenceError
    ref_match = re.search(r"ReferenceError: (\w+) is not defined", error)
    if ref_match:
        var_name = ref_match.group(1)
        return f"let {var_name}; // TODO: Initialize with correct value\n{code}"

    # TypeError: is not a function
    func_match = re.search(r"(\w+) is not a function", error)
    if func_match:
        return f"// Verify that '{func_match.group(1)}' is properly imported and is a function\n// typeof {func_match.group(1)} === 'function' before calling\n{code}"

    # Unhandled promise
    if "Uncaught (in promise)" in error or "unhandled" in error.lower():
        fixed = code
        if "await" in code and "try" not in code:
            fixed = f"try {{\n  {code}\n}} catch (error) {{\n  console.error('Error:', error.message);\n}}"
        elif ".then" in code and ".catch" not in code:
            fixed = code.rstrip() + "\n  .catch(error => console.error('Error:', error.message));"
        return f"// Added error handling\n{fixed}"

    return _add_generic_comment(code, "javascript", error_type)


def _fix_java(code: str, lines: List[str], error: str, error_type: str) -> str:
    """Generate Java-specific fixes."""
    if "NullPointerException" in error:
        fixed = "// Added null checks\n"
        for line in lines:
            dot_match = re.search(r'(\w+)\.(\w+)', line)
            if dot_match and not line.strip().startswith("//"):
                obj = dot_match.group(1)
                if obj not in ("System", "String", "Integer", "Math", "Arrays", "Collections"):
                    fixed += f"if ({obj} != null) {{\n    {line}\n}}\n"
                else:
                    fixed += line + "\n"
            else:
                fixed += line + "\n"
        return fixed.rstrip()

    if "ArrayIndexOutOfBoundsException" in error:
        return f"// Added array bounds checking\n// Use: if (index >= 0 && index < array.length)\n{code}"

    return _add_generic_comment(code, "java", error_type)


def _add_generic_comment(code: str, language: str, error_type: str) -> str:
    """Add a generic fix comment when no specific fix is available."""
    comment_styles = {
        "python": "#",
        "javascript": "//",
        "typescript": "//",
        "java": "//",
        "cpp": "//",
        "go": "//",
        "rust": "//",
        "csharp": "//",
    }
    comment = comment_styles.get(language, "//")
    return f"{comment} TODO: Fix {error_type} - Review the error analysis above\n{comment} The code below needs manual review and correction\n{code}"
