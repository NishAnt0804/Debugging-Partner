"""
Static code analysis engine.
Parses entire code to detect syntax errors, common bugs, and code quality issues
for all supported languages — without requiring a runtime error message.
"""

import re
from typing import Dict, List

# ─── Built-in / keyword typo databases ──────────────────────────────────────

PYTHON_BUILTINS = {
    "print", "input", "range", "len", "type", "int", "str", "float", "list",
    "dict", "set", "tuple", "bool", "open", "super", "isinstance", "sorted",
    "enumerate", "zip", "map", "filter", "sum", "min", "max", "abs", "round",
    "any", "all", "next", "iter", "reversed", "hasattr", "getattr", "setattr",
    "delattr", "callable", "format", "repr", "id", "hash", "dir", "vars",
    "globals", "locals", "exec", "eval", "compile", "staticmethod",
    "classmethod", "property", "chr", "ord", "hex", "oct", "bin",
    "ValueError", "TypeError", "KeyError", "IndexError", "AttributeError",
    "ImportError", "FileNotFoundError", "RuntimeError", "Exception",
    "append", "extend", "insert", "remove", "pop", "clear", "index",
    "count", "sort", "reverse", "copy", "keys", "values", "items", "get",
    "update", "join", "split", "strip", "replace", "find", "startswith",
    "endswith", "upper", "lower", "title", "isdigit", "isalpha",
}

PYTHON_TYPO_MAP = {
    "pint": "print", "pritn": "print", "pirnt": "print", "prnt": "print",
    "printo": "print", "prin": "print", "printt": "print", "pritnt": "print",
    "inpt": "input", "inut": "input", "imput": "input", "inptu": "input",
    "ragne": "range", "rnage": "range", "rane": "range", "rangee": "range",
    "lne": "len", "eln": "len", "lenn": "len",
    "tpye": "type", "tyep": "type",
    "flot": "float", "flaot": "float", "flaat": "float",
    "ture": "True", "treu": "True", "flase": "False", "fasle": "False",
    "retrun": "return", "retunr": "return", "reutrn": "return", "retrn": "return",
    "improt": "import", "imoprt": "import", "ipmort": "import",
    "whlie": "while", "whlile": "while",
    "esle": "else", "elze": "else",
    "eliif": "elif", "elf": "elif",
    "breack": "break", "brek": "break",
    "contniue": "continue", "contnue": "continue", "conitnue": "continue",
    "noen": "None", "nonn": "None",
    "apend": "append", "appned": "append", "apppend": "append",
    "lsit": "list", "lis": "list",
    "dcit": "dict", "dict": "dict",
    "strig": "str", "strng": "str",
    "isintance": "isinstance", "isintsance": "isinstance",
    "sorte": "sorted", "soreted": "sorted",
    "enuemrate": "enumerate", "enmerate": "enumerate",
}

JS_COMMON_IDENTIFIERS = {
    "console", "document", "window", "function", "return", "const", "let",
    "var", "class", "async", "await", "import", "export", "require",
    "Promise", "setTimeout", "setInterval", "clearTimeout", "clearInterval",
    "parseInt", "parseFloat", "isNaN", "Array", "Object", "String", "Number",
    "Boolean", "Math", "JSON", "Date", "Error", "Map", "Set", "Symbol",
    "addEventListener", "removeEventListener", "querySelector",
    "querySelectorAll", "getElementById", "createElement", "appendChild",
    "innerHTML", "textContent", "className", "classList", "style",
    "fetch", "then", "catch", "finally", "length", "push", "pop", "shift",
    "unshift", "splice", "slice", "concat", "join", "split", "replace",
    "indexOf", "includes", "filter", "map", "reduce", "forEach", "find",
    "some", "every", "keys", "values", "entries", "assign", "freeze",
    "toString", "valueOf", "hasOwnProperty", "prototype", "constructor",
}

JS_TYPO_MAP = {
    "cosole": "console", "consle": "console", "consloe": "console",
    "consoel": "console", "conosle": "console",
    "docuemnt": "document", "documnet": "document", "docment": "document",
    "documnt": "document", "dcoument": "document",
    "widnow": "window", "winodw": "window", "windw": "window",
    "funciton": "function", "fucntion": "function", "funtion": "function",
    "functoin": "function",
    "retrun": "return", "retunr": "return", "reutrn": "return",
    "conts": "const", "cosnt": "const", "cnst": "const",
    "reqiure": "require", "reuqire": "require", "requrie": "require",
    "paresInt": "parseInt", "parseINt": "parseInt", "praseInt": "parseInt",
    "addEventListner": "addEventListener", "addEventLsitener": "addEventListener",
    "querSelectorAll": "querySelectorAll", "querySelectroAll": "querySelectorAll",
    "getElementByID": "getElementById", "getElementbyId": "getElementById",
    "settimeout": "setTimeout", "setTimout": "setTimeout",
    "setinterval": "setInterval", "setInteval": "setInterval",
    "thn": "then", "thne": "then",
    "catch": "catch",
    "lenght": "length", "legnth": "length", "lenth": "length",
    "inclues": "includes", "incldes": "includes",
    "toStirng": "toString", "toStrign": "toString",
}

JAVA_TYPO_MAP = {
    "Sytem": "System", "Systme": "System", "Ssytem": "System",
    "Stirng": "String", "Strign": "String", "Sting": "String",
    "pritnln": "println", "printlm": "println", "printIn": "println",
    "ArrayLsit": "ArrayList", "ArrrayList": "ArrayList",
    "HahsMap": "HashMap", "HashMpa": "HashMap",
    "Scanenr": "Scanner", "Scaner": "Scanner",
    "Excpetion": "Exception", "Execption": "Exception",
    "retrun": "return", "reutrn": "return",
    "pubilc": "public", "pubic": "public",
    "privte": "private", "priavte": "private",
    "calss": "class", "clss": "class",
}

GO_TYPO_MAP = {
    "fmт": "fmt", "fnt": "fmt", "fmt.Prinltn": "fmt.Println",
    "fmt.Prinftf": "fmt.Printf",
    "fucn": "func", "fuc": "func", "fnuc": "func",
    "retrun": "return", "reutrn": "return",
    "packge": "package", "pacakge": "package",
    "ipmort": "import", "improt": "import",
    "stirng": "string", "strign": "string",
}

RUST_TYPO_MAP = {
    "pritnln": "println", "printlm": "println",
    "fn_main": "fn main", "letmut": "let mut",
    "retrun": "return", "reutrn": "return",
    "Stirng": "String", "Strign": "String",
    "vecc": "vec", "Vec": "Vec",
}

CSHARP_TYPO_MAP = {
    "Consle": "Console", "Consloe": "Console", "Consoel": "Console",
    "Wirte": "Write", "Writeline": "WriteLine", "WirteLine": "WriteLine",
    "Stirng": "String", "Strign": "String",
    "retrun": "return", "reutrn": "return",
    "pubilc": "public", "priavte": "private",
    "calss": "class",
}

LANG_TYPO_MAPS = {
    "python": PYTHON_TYPO_MAP,
    "javascript": JS_TYPO_MAP,
    "typescript": JS_TYPO_MAP,
    "java": JAVA_TYPO_MAP,
    "go": GO_TYPO_MAP,
    "rust": RUST_TYPO_MAP,
    "csharp": CSHARP_TYPO_MAP,
    "cpp": {},
}


def analyze_code_static(code: str, language: str) -> Dict:
    """
    Perform static analysis on the provided code.
    Returns a dict with issues list, summary, and overall severity.
    """
    analyzers = {
        "python": _analyze_python,
        "javascript": _analyze_javascript,
        "typescript": _analyze_typescript,
        "java": _analyze_java,
        "cpp": _analyze_cpp,
        "go": _analyze_go,
        "rust": _analyze_rust,
        "csharp": _analyze_csharp,
    }

    analyzer = analyzers.get(language, _analyze_generic)
    issues = analyzer(code)

    # Add universal checks
    issues.extend(_universal_checks(code, language))

    # Deduplicate by (line, message)
    seen = set()
    unique = []
    for issue in issues:
        key = (issue.get("line"), issue.get("message"))
        if key not in seen:
            seen.add(key)
            unique.append(issue)

    # Sort by severity then line
    severity_order = {"error": 0, "warning": 1, "info": 2}
    unique.sort(key=lambda i: (severity_order.get(i["severity"], 3), i.get("line", 0)))

    worst = "info"
    for i in unique:
        if i["severity"] == "error":
            worst = "error"
            break
        if i["severity"] == "warning":
            worst = "warning"

    return {
        "issues": unique,
        "issue_count": len(unique),
        "overall_severity": worst,
    }


# ─── Universal checks ───────────────────────────────────────────────────────

def _universal_checks(code: str, language: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    # ── Typo detection for built-in functions/keywords ──
    typo_map = LANG_TYPO_MAPS.get(language, {})
    if typo_map:
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments
            if language == "python" and stripped.startswith("#"):
                continue
            if language != "python" and (stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*")):
                continue
            # Extract all word tokens from the line
            tokens = re.findall(r'\b([a-zA-Z_]\w*)\b', stripped)
            for token in tokens:
                if token in typo_map:
                    correct = typo_map[token]
                    issues.append(_issue(i, "error", "NameError",
                                         f"'{token}' is not defined. Did you mean '{correct}'?",
                                         f"Replace '{token}' with '{correct}'."))

    for i, line in enumerate(lines, 1):
        # Trailing whitespace
        if line != line.rstrip() and line.strip():
            issues.append(_issue(i, "info", "Style", "Trailing whitespace detected.",
                                 "Remove trailing whitespace."))

        # Very long lines
        if len(line) > 200:
            issues.append(_issue(i, "info", "Style",
                                 f"Line is {len(line)} characters long (>200).",
                                 "Break long lines for readability."))

    # TODO / FIXME / HACK markers
    for i, line in enumerate(lines, 1):
        for tag in ("TODO", "FIXME", "HACK", "XXX"):
            if tag in line:
                issues.append(_issue(i, "info", "Maintenance",
                                     f"'{tag}' marker found.", "Address or remove the marker."))

    return issues


# ─── Python ──────────────────────────────────────────────────────────────────

def _analyze_python(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    # Bracket/paren/brace balance
    issues.extend(_check_bracket_balance(lines, language="python"))

    # ── Collect defined names (functions, classes, imports, assignments) ──
    defined_names = set(PYTHON_BUILTINS)
    for line in lines:
        s = line.strip()
        # def foo(...)
        m = re.match(r'^(?:async\s+)?def\s+(\w+)', s)
        if m:
            defined_names.add(m.group(1))
        # class Foo
        m = re.match(r'^class\s+(\w+)', s)
        if m:
            defined_names.add(m.group(1))
        # import X / from X import Y
        m = re.match(r'^import\s+(\w+)', s)
        if m:
            defined_names.add(m.group(1))
        m = re.match(r'^from\s+\w+\s+import\s+(.+)', s)
        if m:
            for name in m.group(1).split(","):
                n = name.strip().split(" as ")[-1].strip()
                if n and n != "*":
                    defined_names.add(n)
        # x = ...
        m = re.match(r'^(\w+)\s*=', s)
        if m:
            defined_names.add(m.group(1))
        # for x in ...
        m = re.match(r'^for\s+(\w+)', s)
        if m:
            defined_names.add(m.group(1))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # ── Unnecessary semicolons in Python ──
        if stripped.endswith(";"):
            issues.append(_issue(i, "warning", "Style",
                                 "Unnecessary semicolon at end of line. Semicolons are not needed in Python.",
                                 "Remove the trailing semicolon."))

        # ── Undefined function calls ──
        # Match function calls like foo(...) but not method calls like obj.foo(...)
        func_calls = re.findall(r'(?<!\.)(?<!\w)([a-zA-Z_]\w*)\s*\(', stripped)
        for fname in func_calls:
            if fname not in defined_names and fname not in PYTHON_TYPO_MAP:
                # Check if it looks like a plausible typo of a builtin
                if fname not in ("if", "elif", "while", "for", "with", "assert", "except", "not", "and", "or"):
                    # Use edit distance heuristic: check if it's close to a known builtin
                    close = _find_close_match(fname, PYTHON_BUILTINS)
                    if close:
                        issues.append(_issue(i, "error", "NameError",
                                             f"'{fname}' is not defined. Did you mean '{close}'?",
                                             f"Replace '{fname}' with '{close}'."))
                    elif len(fname) > 1:
                        issues.append(_issue(i, "warning", "NameError",
                                             f"'{fname}' is not a recognized Python built-in or defined name.",
                                             f"Check if '{fname}' is defined or imported elsewhere."))
            continue

        # Missing colon after control statements
        if re.match(r'^(if|elif|else|for|while|def|class|try|except|finally|with)\b', stripped):
            if not stripped.endswith(":") and not stripped.endswith(":\\"):
                # Multi-line check: skip lines ending with \ or (
                if not stripped.endswith("\\") and not stripped.endswith("(") and not stripped.endswith(","):
                    issues.append(_issue(i, "error", "SyntaxError",
                                         f"Missing colon at end of '{stripped.split()[0]}' statement.",
                                         "Add ':' at the end of the statement."))

        # Print statement (Python 2 style)
        if re.match(r'^print\s+[^(]', stripped):
            issues.append(_issue(i, "error", "SyntaxError",
                                 "Python 2-style print statement. Use print() function.",
                                 "Change to print(...)."))

        # Mutable default arguments
        if re.match(r'^def\s+\w+\(.*=\s*(\[\]|\{\})\)', stripped):
            issues.append(_issue(i, "warning", "Bug",
                                 "Mutable default argument (list/dict). This is shared across calls.",
                                 "Use None as default and initialize inside the function."))

        # Bare except
        if re.match(r'^except\s*:', stripped):
            issues.append(_issue(i, "warning", "BestPractice",
                                 "Bare 'except:' catches all exceptions including SystemExit.",
                                 "Use 'except Exception:' or catch specific exceptions."))

        # == None / == True / == False
        if re.search(r'==\s*None', stripped):
            issues.append(_issue(i, "warning", "BestPractice",
                                 "Use 'is None' instead of '== None'.",
                                 "Replace '== None' with 'is None'."))
        if re.search(r'==\s*(True|False)', stripped):
            issues.append(_issue(i, "info", "BestPractice",
                                 "Use 'is True/False' or just the boolean expression directly.",
                                 "Simplify the comparison."))

        # f-string without f prefix
        if re.search(r'[^f]["\'].*\{.*\}.*["\']', stripped) and 'format' not in stripped:
            if not re.search(r'f["\']', stripped) and re.search(r'\{\w+\}', stripped):
                issues.append(_issue(i, "warning", "Bug",
                                     "String contains {variable} but is not an f-string.",
                                     "Add 'f' prefix before the string."))

        # Indentation: mixed tabs and spaces
        if "\t" in line and "    " in line:
            issues.append(_issue(i, "error", "IndentationError",
                                 "Mixed tabs and spaces in indentation.",
                                 "Use consistent indentation (4 spaces recommended)."))

        # Unused variable pattern: assignment but var starts with _
        # (simple heuristic)
        if re.match(r'^\s*import\s+\*', stripped):
            issues.append(_issue(i, "warning", "BestPractice",
                                 "Wildcard import ('import *') makes it unclear which names are used.",
                                 "Import specific names instead."))

    # Check for return outside function
    in_function = False
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if re.match(r'^def\s+', stripped) or re.match(r'^async\s+def\s+', stripped):
            in_function = True
        elif stripped and not stripped.startswith("#") and not line[0:1] in (' ', '\t') and in_function:
            in_function = False
        if re.match(r'^return\b', stripped) and not in_function:
            issues.append(_issue(i, "error", "SyntaxError",
                                 "'return' outside function.",
                                 "Move this return statement inside a function."))

    return issues


# ─── JavaScript ──────────────────────────────────────────────────────────────

def _analyze_javascript(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    issues.extend(_check_bracket_balance(lines, language="javascript"))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("/*"):
            continue

        # var usage
        if re.match(r'\bvar\s+', stripped):
            issues.append(_issue(i, "warning", "BestPractice",
                                 "'var' is function-scoped and can cause bugs.",
                                 "Use 'let' or 'const' instead of 'var'."))

        # == instead of ===
        if re.search(r'[^=!]==[^=]', stripped) and '===' not in stripped:
            issues.append(_issue(i, "warning", "Bug",
                                 "Using '==' (loose equality) instead of '===' (strict equality).",
                                 "Use '===' for type-safe comparisons."))

        # != instead of !==
        if re.search(r'!=[^=]', stripped) and '!==' not in stripped:
            issues.append(_issue(i, "warning", "Bug",
                                 "Using '!=' (loose inequality) instead of '!=='.",
                                 "Use '!==' for type-safe comparisons."))

        # console.log in production code
        if 'console.log(' in stripped:
            issues.append(_issue(i, "info", "Maintenance",
                                 "console.log() found — consider removing for production.",
                                 "Remove or replace with a proper logging library."))

        # Missing semicolons (heuristic for non-block-ending lines)
        if (stripped and not stripped.endswith(';') and not stripped.endswith('{')
                and not stripped.endswith('}') and not stripped.endswith('(')
                and not stripped.endswith(',') and not stripped.endswith(':')
                and not stripped.startswith('if') and not stripped.startswith('else')
                and not stripped.startswith('for') and not stripped.startswith('while')
                and not stripped.startswith('function') and not stripped.startswith('class')
                and not stripped.startswith('import') and not stripped.startswith('export')
                and not stripped.startswith('return') and not stripped.startswith('//')
                and not stripped.startswith('/*') and not stripped.startswith('*')
                and not stripped.startswith('=>')
                and ('=' in stripped or 'const ' in stripped or 'let ' in stripped)):
            issues.append(_issue(i, "info", "Style",
                                 "Possibly missing semicolon at end of statement.",
                                 "Add a semicolon at the end."))

        # Reassigning const
        const_match = re.match(r'\bconst\s+(\w+)', stripped)
        if const_match:
            var_name = const_match.group(1)
            for j, later_line in enumerate(lines[i:], i + 1):
                if re.match(rf'^\s*{re.escape(var_name)}\s*=\s*', later_line):
                    issues.append(_issue(j, "error", "TypeError",
                                         f"Reassignment to constant variable '{var_name}'.",
                                         f"Use 'let' instead of 'const' for '{var_name}', or don't reassign."))
                    break

        # alert() usage
        if 'alert(' in stripped:
            issues.append(_issue(i, "info", "BestPractice",
                                 "alert() blocks execution and is not user-friendly.",
                                 "Use a modal or notification library instead."))

    return issues


# ─── TypeScript ──────────────────────────────────────────────────────────────

def _analyze_typescript(code: str) -> List[Dict]:
    issues = _analyze_javascript(code)  # TS inherits JS checks
    lines = code.split("\n")

    for i, line in enumerate(lines, 1):
        stripped = line.strip()

        # any type usage
        if re.search(r':\s*any\b', stripped):
            issues.append(_issue(i, "warning", "TypeSafety",
                                 "Using 'any' type defeats the purpose of TypeScript.",
                                 "Use a specific type or 'unknown' instead of 'any'."))

        # @ts-ignore
        if '@ts-ignore' in stripped:
            issues.append(_issue(i, "warning", "TypeSafety",
                                 "'@ts-ignore' suppresses type checking.",
                                 "Fix the underlying type error instead of suppressing."))

        # Non-null assertion operator overuse
        if re.search(r'\w+!\.', stripped):
            issues.append(_issue(i, "info", "TypeSafety",
                                 "Non-null assertion '!' used. This bypasses null checks.",
                                 "Use optional chaining '?.' or proper null handling."))

    return issues


# ─── Java ────────────────────────────────────────────────────────────────────

def _analyze_java(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    issues.extend(_check_bracket_balance(lines, language="java"))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
            continue

        # Missing semicolons on statements
        if (stripped and not stripped.endswith(';') and not stripped.endswith('{')
                and not stripped.endswith('}') and not stripped.endswith(')')
                and not stripped.endswith('(') and not stripped.endswith(',')
                and not stripped.startswith('if') and not stripped.startswith('else')
                and not stripped.startswith('for') and not stripped.startswith('while')
                and not stripped.startswith('class') and not stripped.startswith('public')
                and not stripped.startswith('private') and not stripped.startswith('protected')
                and not stripped.startswith('import') and not stripped.startswith('package')
                and not stripped.startswith('@') and not stripped.startswith('try')
                and not stripped.startswith('catch') and not stripped.startswith('finally')
                and not stripped.startswith('switch') and not stripped.startswith('case')
                and not stripped.startswith('default')
                and ('=' in stripped or 'return ' in stripped)):
            issues.append(_issue(i, "error", "SyntaxError",
                                 "Possibly missing semicolon at end of statement.",
                                 "Add ';' at the end of the statement."))

        # String comparison with ==
        if re.search(r'==\s*"', stripped) or re.search(r'"\s*==', stripped):
            issues.append(_issue(i, "warning", "Bug",
                                 "Comparing strings with '==' compares references, not values.",
                                 "Use .equals() for string comparison."))

        # Raw types (e.g., List instead of List<Type>)
        if re.search(r'\b(List|Map|Set|ArrayList|HashMap|HashSet)\s+\w+\s*=', stripped):
            if '<' not in stripped:
                issues.append(_issue(i, "warning", "TypeSafety",
                                     "Raw type used without generic parameter.",
                                     "Add generic type parameter, e.g., List<String>."))

        # System.out.println
        if 'System.out.println' in stripped or 'System.out.print(' in stripped:
            issues.append(_issue(i, "info", "BestPractice",
                                 "System.out.println found — use a logging framework in production.",
                                 "Use Logger (e.g., SLF4J) instead."))

        # Empty catch block
        if stripped == 'catch' or re.match(r'catch\s*\(.*\)\s*\{\s*\}', stripped):
            issues.append(_issue(i, "warning", "Bug",
                                 "Empty catch block silently swallows exceptions.",
                                 "Log the exception or handle it properly."))

    return issues


# ─── C++ ─────────────────────────────────────────────────────────────────────

def _analyze_cpp(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    issues.extend(_check_bracket_balance(lines, language="cpp"))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
            continue

        # Raw pointer usage
        if re.search(r'\w+\s*\*\s*\w+\s*=\s*new\b', stripped):
            issues.append(_issue(i, "warning", "MemorySafety",
                                 "Raw 'new' without smart pointer risks memory leaks.",
                                 "Use std::unique_ptr or std::make_unique instead."))

        # delete without matching new (heuristic)
        if re.match(r'^\s*delete\b', stripped):
            issues.append(_issue(i, "info", "MemorySafety",
                                 "Manual 'delete' found — ensure it matches a 'new'.",
                                 "Prefer RAII and smart pointers to avoid mismatched delete."))

        # using namespace std in header
        if 'using namespace std;' in stripped:
            issues.append(_issue(i, "warning", "BestPractice",
                                 "'using namespace std;' pollutes the global namespace.",
                                 "Use std:: prefix or limit 'using' to function scope."))

        # Missing semicolons after class/struct
        if re.match(r'^\s*\}\s*$', stripped):
            pass  # Hard to detect without full parsing

        # scanf / gets (unsafe)
        if 'gets(' in stripped:
            issues.append(_issue(i, "error", "Security",
                                 "gets() is unsafe and removed in C11. Buffer overflow risk.",
                                 "Use fgets() or std::getline() instead."))

        if 'scanf(' in stripped and '&' not in stripped:
            issues.append(_issue(i, "warning", "Bug",
                                 "scanf() may be missing '&' for non-pointer arguments.",
                                 "Ensure you pass addresses with '&' for non-array types."))

        # cout without endl or \\n
        if 'cout' in stripped and 'endl' not in stripped and '\\n' not in stripped and '"\n"' not in stripped:
            issues.append(_issue(i, "info", "Style",
                                 "cout statement without newline at end.",
                                 "Add std::endl or '\\n' for proper output formatting."))

        # Missing #include
        if re.search(r'\bvector\b', stripped) and '#include' not in stripped:
            if not any('#include <vector>' in l or '#include<vector>' in l for l in lines):
                issues.append(_issue(i, "error", "CompileError",
                                     "Using 'vector' but <vector> may not be included.",
                                     "Add #include <vector> at the top."))
                break  # Only report once

        if re.search(r'\bstring\b', stripped) and '#include' not in stripped and 'char' not in stripped:
            if not any('#include <string>' in l or '#include<string>' in l for l in lines):
                issues.append(_issue(i, "warning", "CompileError",
                                     "Using 'string' but <string> may not be included.",
                                     "Add #include <string> at the top."))
                break

    return issues


# ─── Go ──────────────────────────────────────────────────────────────────────

def _analyze_go(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    issues.extend(_check_bracket_balance(lines, language="go"))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue

        # Ignored error returns
        if re.search(r'^\s*\w+\s*:?=\s*\w+\(', stripped):
            # Single return value when function likely returns error
            if ', err' not in stripped and 'err :=' not in stripped:
                if re.search(r'\b(Open|Read|Write|Close|Get|Post|Scan|Parse|Decode|Encode|Marshal|Unmarshal)\b', stripped):
                    issues.append(_issue(i, "warning", "Bug",
                                         "Function likely returns an error that is not being checked.",
                                         "Capture and handle the error: val, err := func()"))

        # fmt.Println for debugging
        if 'fmt.Println(' in stripped or 'fmt.Printf(' in stripped:
            issues.append(_issue(i, "info", "Maintenance",
                                 "fmt.Print found — consider using log package for production.",
                                 "Use log.Println() or a structured logger."))

        # panic() usage
        if 'panic(' in stripped:
            issues.append(_issue(i, "warning", "BestPractice",
                                 "panic() should be reserved for unrecoverable errors.",
                                 "Return an error instead of panicking."))

        # Exported function without doc comment
        if re.match(r'^func\s+[A-Z]', stripped):
            if i > 1 and not lines[i - 2].strip().startswith("//"):
                issues.append(_issue(i, "info", "Documentation",
                                     "Exported function missing doc comment.",
                                     "Add a comment starting with the function name."))

        # := in global scope (simplified heuristic)
        if re.match(r'^[a-zA-Z].*:=', stripped) and 'func ' not in stripped:
            # Check if we're at top level (rough heuristic)
            indent = len(line) - len(line.lstrip())
            if indent == 0:
                issues.append(_issue(i, "error", "SyntaxError",
                                     "Short variable declaration ':=' not allowed at package level.",
                                     "Use 'var' declaration at package level."))

    return issues


# ─── Rust ────────────────────────────────────────────────────────────────────

def _analyze_rust(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    issues.extend(_check_bracket_balance(lines, language="rust"))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue

        # unwrap() usage
        if '.unwrap()' in stripped:
            issues.append(_issue(i, "warning", "ErrorHandling",
                                 ".unwrap() will panic on None/Err. Can crash at runtime.",
                                 "Use match, if let, unwrap_or, or the '?' operator."))

        # expect() without meaningful message
        if re.search(r'\.expect\(\s*""\s*\)', stripped):
            issues.append(_issue(i, "warning", "ErrorHandling",
                                 ".expect() with empty message. Provide a meaningful panic message.",
                                 "Add a descriptive error message."))

        # clone() overuse
        if '.clone()' in stripped:
            issues.append(_issue(i, "info", "Performance",
                                 ".clone() creates a deep copy. May be unnecessary.",
                                 "Check if you can use references/borrowing instead."))

        # unsafe block
        if 'unsafe' in stripped:
            issues.append(_issue(i, "warning", "Safety",
                                 "'unsafe' block bypasses Rust's safety guarantees.",
                                 "Minimize unsafe code and document why it's needed."))

        # Missing semicolons on let statements
        if re.match(r'^\s*let\b', stripped) and not stripped.endswith(';') and not stripped.endswith('{'):
            issues.append(_issue(i, "error", "SyntaxError",
                                 "Missing semicolon after 'let' statement.",
                                 "Add ';' at the end of the statement."))

        # println! without format
        if 'println!(' in stripped:
            issues.append(_issue(i, "info", "Maintenance",
                                 "println! found — consider using log/tracing for production.",
                                 "Use the log or tracing crate instead."))

    return issues


# ─── C# ──────────────────────────────────────────────────────────────────────

def _analyze_csharp(code: str) -> List[Dict]:
    issues = []
    lines = code.split("\n")

    issues.extend(_check_bracket_balance(lines, language="csharp"))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
            continue

        # String comparison with ==
        if re.search(r'==\s*"', stripped):
            issues.append(_issue(i, "info", "BestPractice",
                                 "Consider using string.Equals() with StringComparison for culture-aware comparison.",
                                 "Use string.Equals(a, b, StringComparison.OrdinalIgnoreCase)."))

        # Empty catch
        if re.match(r'catch\s*(\(.*\))?\s*\{\s*\}', stripped):
            issues.append(_issue(i, "warning", "Bug",
                                 "Empty catch block silently swallows exceptions.",
                                 "Log or handle the exception properly."))

        # Console.WriteLine
        if 'Console.WriteLine' in stripped or 'Console.Write(' in stripped:
            issues.append(_issue(i, "info", "BestPractice",
                                 "Console.WriteLine found — use ILogger in production.",
                                 "Use dependency-injected ILogger instead."))

        # async void (except event handlers)
        if re.match(r'.*async\s+void\s+', stripped) and 'Main' not in stripped:
            issues.append(_issue(i, "warning", "Bug",
                                 "async void methods cannot be awaited and swallow exceptions.",
                                 "Use async Task instead of async void."))

        # Dispose pattern
        if re.search(r'new\s+(SqlConnection|StreamReader|StreamWriter|HttpClient|FileStream)\b', stripped):
            if 'using' not in stripped and 'using' not in lines[max(0, i - 2)]:
                issues.append(_issue(i, "warning", "ResourceLeak",
                                     "IDisposable object created without 'using' statement.",
                                     "Wrap in a 'using' statement to ensure proper disposal."))

    return issues


# ─── Generic fallback ────────────────────────────────────────────────────────

def _analyze_generic(code: str) -> List[Dict]:
    """Fallback analysis for unsupported languages."""
    return []


# ─── Shared helpers ──────────────────────────────────────────────────────────

def _check_bracket_balance(lines: List[str], language: str) -> List[Dict]:
    """Check for unmatched brackets, braces, and parentheses."""
    issues = []
    pairs = {'(': ')', '[': ']', '{': '}'}
    stack = []  # (char, line_number)

    in_string = False
    string_char = None
    in_line_comment = False
    in_block_comment = False
    comment_start = "//" if language != "python" else "#"

    for i, line in enumerate(lines, 1):
        j = 0
        in_line_comment = False
        while j < len(line):
            ch = line[j]

            # Handle block comments
            if not in_string and not in_line_comment:
                if language != "python" and j + 1 < len(line) and line[j:j+2] == "/*":
                    in_block_comment = True
                    j += 2
                    continue
                if in_block_comment and j + 1 < len(line) and line[j:j+2] == "*/":
                    in_block_comment = False
                    j += 2
                    continue

            if in_block_comment:
                j += 1
                continue

            # Handle line comments
            if not in_string:
                if language == "python" and ch == '#':
                    break
                if language != "python" and j + 1 < len(line) and line[j:j+2] == "//":
                    break

            # Handle strings
            if ch in ('"', "'", '`') and not in_line_comment:
                if not in_string:
                    in_string = True
                    string_char = ch
                elif ch == string_char:
                    # Check for escape
                    backslashes = 0
                    k = j - 1
                    while k >= 0 and line[k] == '\\':
                        backslashes += 1
                        k -= 1
                    if backslashes % 2 == 0:
                        in_string = False
                j += 1
                continue

            if in_string:
                j += 1
                continue

            # Check brackets
            if ch in pairs:
                stack.append((ch, i))
            elif ch in pairs.values():
                if stack:
                    top_char, top_line = stack[-1]
                    if pairs.get(top_char) == ch:
                        stack.pop()
                    else:
                        issues.append(_issue(i, "error", "SyntaxError",
                                             f"Mismatched bracket: found '{ch}' but expected '{pairs[top_char]}'.",
                                             f"Check brackets starting from line {top_line}."))
                else:
                    issues.append(_issue(i, "error", "SyntaxError",
                                         f"Unexpected closing bracket '{ch}' with no matching opener.",
                                         "Remove the extra closing bracket or add the matching opener."))
            j += 1

    for char, line_num in stack:
        issues.append(_issue(line_num, "error", "SyntaxError",
                             f"Unclosed '{char}' — missing matching '{pairs[char]}'.",
                             f"Add the closing '{pairs[char]}' bracket."))

    return issues


def _issue(line: int, severity: str, category: str, message: str, fix: str) -> Dict:
    """Create a standardized issue dictionary."""
    return {
        "line": line,
        "severity": severity,
        "category": category,
        "message": message,
        "fix": fix,
    }
