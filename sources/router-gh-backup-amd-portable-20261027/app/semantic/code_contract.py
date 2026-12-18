from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from typing import Any, Literal


SemanticStatus = Literal[
    "VERIFIED",
    "REJECTED",
    "UNVERIFIED",
]


@dataclass(frozen=True)
class CodeValidationResult:
    status: SemanticStatus
    reasons: tuple[str, ...]
    evidence: dict[str, Any]


_DEBUG_INTENT_RE = re.compile(
    r"\b(?:"
    r"fix"
    r"|debug"
    r"|correct"
    r"|bug"
    r"|error"
    r"|indexerror"
    r"|off[- ]by[- ]one"
    r"|confirm\s+correct"
    r"|if\s+any"
    r")\b",
    re.I,
)


_DANGEROUS_CALLS = {
    "__import__",
    "breakpoint",
    "compile",
    "delattr",
    "dir",
    "eval",
    "exec",
    "getattr",
    "globals",
    "help",
    "input",
    "locals",
    "open",
    "setattr",
    "vars",
}


_FORBIDDEN_NODES = (
    ast.Import,
    ast.ImportFrom,
    ast.Global,
    ast.Nonlocal,
    ast.AsyncFunctionDef,
    ast.Await,
    ast.AsyncFor,
    ast.AsyncWith,
    ast.With,
    ast.Yield,
    ast.YieldFrom,
)


def _normalize_text(value: str) -> str:
    return re.sub(
        r"\s+",
        " ",
        value.lower(),
    ).strip()


def _function_name_from_prompt(prompt: str) -> str | None:
    match = re.search(
        r"\bdef\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        prompt,
    )

    if match:
        return match.group(1)

    return None


def infer_code_contract(
    prompt: str,
) -> dict[str, Any] | None:
    low = _normalize_text(prompt)
    debug = bool(_DEBUG_INTENT_RE.search(prompt))

    expected_function = (
        _function_name_from_prompt(prompt)
        if debug
        else None
    )

    if debug:
        if (
            expected_function == "add"
            or (
                " add(" in f" {low}"
                and "return a - b" in low
            )
        ):
            return {
                "name": "debug_add",
                "mode": "function",
                "expected_function": expected_function or "add",
                "tests": [
                    {"args": [2, 3], "expected": 5},
                    {"args": [-2, 5], "expected": 3},
                ],
            }

        if expected_function == "multiply":
            return {
                "name": "debug_multiply",
                "mode": "function",
                "expected_function": "multiply",
                "tests": [
                    {"args": [3, 4], "expected": 12},
                    {"args": [-2, 5], "expected": -10},
                ],
            }

        if "off-by-one" in low or "off by one" in low:
            return {
                "name": "debug_off_by_one",
                "mode": "script_stdout",
                "globals": {"n": 3},
                "expected_stdout": ["1", "2", "3"],
            }

        if expected_function == "average":
            return {
                "name": "debug_average",
                "mode": "function",
                "expected_function": "average",
                "tests": [
                    {"args": [[2, 4, 6]], "expected": 4},
                    {"args": [[1, 2]], "expected": 1.5},
                ],
            }

        if expected_function == "is_palindrome":
            return {
                "name": "debug_palindrome",
                "mode": "function",
                "expected_function": "is_palindrome",
                "tests": [
                    {"args": ["level"], "expected": True},
                    {"args": ["hello"], "expected": False},
                    {"args": [""], "expected": True},
                ],
            }

        if expected_function == "count_vowels":
            return {
                "name": "debug_count_vowels",
                "mode": "function",
                "expected_function": "count_vowels",
                "tests": [
                    {"args": ["Hello"], "expected": 2},
                    {"args": ["AEIOU"], "expected": 5},
                    {"args": ["rhythm"], "expected": 0},
                ],
            }

        if expected_function == "double":
            return {
                "name": "debug_double",
                "mode": "function",
                "expected_function": "double",
                "tests": [
                    {"args": [4], "expected": 8},
                    {"args": [-3], "expected": -6},
                ],
            }

        if expected_function == "factorial":
            return {
                "name": "debug_factorial",
                "mode": "function",
                "expected_function": "factorial",
                "tests": [
                    {"args": [0], "expected": 1},
                    {"args": [1], "expected": 1},
                    {"args": [5], "expected": 120},
                ],
            }

        if expected_function == "subtract":
            return {
                "name": "debug_subtract",
                "mode": "function",
                "expected_function": "subtract",
                "tests": [
                    {"args": [8, 3], "expected": 5},
                    {"args": [-2, 5], "expected": -7},
                ],
            }

        if expected_function == "square":
            return {
                "name": "debug_square",
                "mode": "function",
                "expected_function": "square",
                "tests": [
                    {"args": [4], "expected": 16},
                    {"args": [-3], "expected": 9},
                ],
            }

        if expected_function == "max_of_two":
            return {
                "name": "debug_max_two",
                "mode": "function",
                "expected_function": "max_of_two",
                "tests": [
                    {"args": [2, 5], "expected": 5},
                    {"args": [5, 2], "expected": 5},
                    {"args": [-1, -3], "expected": -1},
                ],
            }

        if expected_function == "is_even":
            return {
                "name": "debug_is_even",
                "mode": "function",
                "expected_function": "is_even",
                "tests": [
                    {"args": [2], "expected": True},
                    {"args": [3], "expected": False},
                    {"args": [0], "expected": True},
                ],
            }

        if (
            "result.append" in low
            and "i * 2" in low
        ):
            return {
                "name": "debug_result_loop",
                "mode": "script_state",
                "expected_state": {
                    "result": [
                        0, 2, 4, 6, 8,
                        10, 12, 14, 16, 18,
                    ],
                },
            }

        if "indexerror" in low:
            return {
                "name": "debug_index_error",
                "mode": "script_stdout",
                "expected_stdout": ["3"],
            }

        if expected_function == "identity":
            return {
                "name": "debug_identity_confirm",
                "mode": "function",
                "expected_function": "identity",
                "tests": [
                    {"args": [7], "expected": 7},
                    {"args": ["x"], "expected": "x"},
                ],
            }

        if expected_function == "noop":
            return {
                "name": "debug_noop_confirm",
                "mode": "function",
                "expected_function": "noop",
                "tests": [
                    {"args": [], "expected": None},
                ],
            }

    if (
        re.search(
            r"\b(?:add|adds|sum)\b"
            r".{0,32}"
            r"\btwo\s+numbers\b",
            low,
        )
        or "sum of two numbers" in low
    ):
        return {
            "name": "generate_add_two",
            "mode": "function",
            "tests": [
                {
                    "args": [2, 3],
                    "expected": 5,
                },
                {
                    "args": [-2, 5],
                    "expected": 3,
                },
                {
                    "args": [0, 0],
                    "expected": 0,
                },
            ],
        }

    if (
        "maximum of two" in low
        or "larger of two" in low
        or "larger of two numbers" in low
    ):
        return {
            "name": "generate_max_two",
            "mode": "function",
            "tests": [
                {"args": [2, 5], "expected": 5},
                {"args": [5, 2], "expected": 5},
                {"args": [-1, -3], "expected": -1},
            ],
        }

    if (
        "even numbers from a list" in low
        or "even integers from a list" in low
        or (
            "filter even" in low
            and "list" in low
        )
    ):
        return {
            "name": "generate_even_filter",
            "mode": "function",
            "tests": [
                {
                    "args": [[1, 2, 3, 4, 6]],
                    "expected": [2, 4, 6],
                },
                {
                    "args": [[]],
                    "expected": [],
                },
            ],
        }

    if (
        "reverse" in low
        and "string" in low
    ):
        return {
            "name": "generate_reverse_string",
            "mode": "function",
            "tests": [
                {"args": ["abc"], "expected": "cba"},
                {"args": [""], "expected": ""},
            ],
        }

    if (
        "prime" in low
        and "function" in low
    ):
        return {
            "name": "generate_prime",
            "mode": "function",
            "tests": [
                {"args": [2], "expected": True},
                {"args": [9], "expected": False},
                {"args": [1], "expected": False},
                {"args": [17], "expected": True},
            ],
        }

    if (
        "flatten" in low
        and "nested list" in low
    ):
        return {
            "name": "generate_flatten",
            "mode": "function",
            "tests": [
                {
                    "args": [[1, [2, [3]], 4]],
                    "expected": [1, 2, 3, 4],
                },
                {
                    "args": [[]],
                    "expected": [],
                },
            ],
        }

    if (
        "character frequency" in low
        or "character frequencies" in low
    ):
        return {
            "name": "generate_character_frequency",
            "mode": "function",
            "tests": [
                {
                    "args": ["aba"],
                    "expected": {"a": 2, "b": 1},
                },
                {
                    "args": [""],
                    "expected": {},
                },
            ],
        }

    if (
        "celsius" in low
        and "fahrenheit" in low
    ):
        return {
            "name": "generate_celsius_to_fahrenheit",
            "mode": "function",
            "tests": [
                {"args": [0], "expected": 32},
                {"args": [100], "expected": 212},
                {"args": [-40], "expected": -40},
            ],
        }

    if (
        "factorial" in low
        and not debug
    ):
        return {
            "name": "generate_factorial",
            "mode": "function",
            "tests": [
                {"args": [0], "expected": 1},
                {"args": [1], "expected": 1},
                {"args": [5], "expected": 120},
            ],
        }

    if "absolute value" in low:
        return {
            "name": "generate_absolute_value",
            "mode": "function",
            "tests": [
                {"args": [-3], "expected": 3},
                {"args": [4], "expected": 4},
                {"args": [0], "expected": 0},
            ],
        }

    if (
        "sort" in low
        and "descending" in low
    ):
        return {
            "name": "generate_sort_descending",
            "mode": "function",
            "require_docstring": "docstring" in low,
            "tests": [
                {
                    "args": [[3, 1, 2]],
                    "expected": [3, 2, 1],
                },
                {
                    "args": [[]],
                    "expected": [],
                },
            ],
        }

    if (
        "minimum of a list" in low
        or "minimum from a list" in low
    ):
        return {
            "name": "generate_minimum",
            "mode": "function",
            "tests": [
                {"args": [[3, 1, 2]], "expected": 1},
                {"args": [[-1, -5, 2]], "expected": -5},
            ],
        }

    if (
        "remove" in low
        and "duplicates" in low
        and "preserv" in low
        and "order" in low
    ):
        return {
            "name": "generate_dedupe_preserve_order",
            "mode": "function",
            "tests": [
                {
                    "args": [[1, 2, 1, 3, 2]],
                    "expected": [1, 2, 3],
                },
                {
                    "args": [[]],
                    "expected": [],
                },
            ],
        }

    if "always returns none" in low:
        return {
            "name": "generate_always_none",
            "mode": "function_any_none",
        }

    if (
        "two strings" in low
        and (
            "concatenation" in low
            or "concatenate" in low
        )
    ):
        return {
            "name": "generate_concat_strings",
            "mode": "function",
            "tests": [
                {"args": ["a", "b"], "expected": "ab"},
                {"args": ["", "x"], "expected": "x"},
            ],
        }

    return None


def _audit_ast(
    tree: ast.AST,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, _FORBIDDEN_NODES):
            reasons.append(
                "unsafe_ast_node:"
                + type(node).__name__
            )

        if isinstance(node, ast.Name):
            if node.id.startswith("__"):
                reasons.append(
                    "unsafe_dunder_name:"
                    + node.id
                )

        if isinstance(node, ast.Attribute):
            if node.attr.startswith("__"):
                reasons.append(
                    "unsafe_dunder_attribute:"
                    + node.attr
                )

        if isinstance(node, ast.Call):
            if (
                isinstance(node.func, ast.Name)
                and node.func.id in _DANGEROUS_CALLS
            ):
                reasons.append(
                    "unsafe_call:"
                    + node.func.id
                )

    return not reasons, list(dict.fromkeys(reasons))


_RUNNER = r"""
import ast
import contextlib
import inspect
import io
import json
import sys


SAFE_BUILTINS = {
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "Exception": Exception,
    "float": float,
    "int": int,
    "isinstance": isinstance,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "object": object,
    "print": print,
    "range": range,
    "reversed": reversed,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "TypeError": TypeError,
    "ValueError": ValueError,
    "zip": zip,
}


def normalize(value):
    if isinstance(value, tuple):
        return [normalize(item) for item in value]

    if isinstance(value, list):
        return [normalize(item) for item in value]

    if isinstance(value, set):
        return sorted(normalize(item) for item in value)

    if isinstance(value, dict):
        return {
            str(key): normalize(item)
            for key, item in value.items()
        }

    return value


def equivalent(actual, expected):
    actual = normalize(actual)
    expected = normalize(expected)

    if (
        isinstance(actual, (int, float))
        and isinstance(expected, (int, float))
        and not isinstance(actual, bool)
        and not isinstance(expected, bool)
    ):
        return abs(float(actual) - float(expected)) <= 1e-9

    if isinstance(actual, list) and isinstance(expected, list):
        return (
            len(actual) == len(expected)
            and all(
                equivalent(a, e)
                for a, e in zip(actual, expected)
            )
        )

    if isinstance(actual, dict) and isinstance(expected, dict):
        return (
            set(actual) == set(expected)
            and all(
                equivalent(actual[key], expected[key])
                for key in actual
            )
        )

    return actual == expected


payload = json.load(sys.stdin)

code = payload["code"]
contract = payload["contract"]
function_names = payload["function_names"]

namespace = {
    "__builtins__": SAFE_BUILTINS,
    "__name__": "__candidate__",
}

namespace.update(
    contract.get("globals", {})
)

stdout = io.StringIO()

try:
    with contextlib.redirect_stdout(stdout):
        exec(
            compile(
                code,
                "<candidate>",
                "exec",
            ),
            namespace,
            namespace,
        )
except Exception as exc:
    print(
        json.dumps(
            {
                "ok": False,
                "reason": "execution_failed",
                "exception": repr(exc),
            }
        )
    )
    raise SystemExit(0)

mode = contract["mode"]

if mode in {
    "function",
    "function_any_none",
}:
    expected_name = contract.get(
        "expected_function"
    )

    selected_name = None

    if (
        expected_name
        and callable(namespace.get(expected_name))
    ):
        selected_name = expected_name
    else:
        for name in function_names:
            if callable(namespace.get(name)):
                selected_name = name
                break

    if selected_name is None:
        print(
            json.dumps(
                {
                    "ok": False,
                    "reason": "function_missing",
                }
            )
        )
        raise SystemExit(0)

    function = namespace[selected_name]

    if mode == "function_any_none":
        signature = inspect.signature(function)
        args = []

        for parameter in signature.parameters.values():
            if parameter.kind in {
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            }:
                continue

            if parameter.default is not inspect.Parameter.empty:
                continue

            args.append(1)

        try:
            actual = function(*args)
        except Exception as exc:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "reason": "behavior_call_failed",
                        "exception": repr(exc),
                    }
                )
            )
            raise SystemExit(0)

        ok = actual is None

        print(
            json.dumps(
                {
                    "ok": ok,
                    "reason": (
                        None
                        if ok
                        else "behavior_mismatch"
                    ),
                    "function": selected_name,
                    "test_count": 1,
                }
            )
        )
        raise SystemExit(0)

    failures = []

    for index, test in enumerate(
        contract.get("tests", [])
    ):
        args = test.get("args", [])
        expected = test.get("expected")

        try:
            actual = function(*args)
        except Exception as exc:
            failures.append(
                {
                    "index": index,
                    "reason": "behavior_call_failed",
                    "exception": repr(exc),
                }
            )
            continue

        if not equivalent(actual, expected):
            failures.append(
                {
                    "index": index,
                    "reason": "behavior_mismatch",
                    "actual": normalize(actual),
                    "expected": normalize(expected),
                }
            )

    print(
        json.dumps(
            {
                "ok": not failures,
                "reason": (
                    None
                    if not failures
                    else "behavior_mismatch"
                ),
                "function": selected_name,
                "test_count": len(
                    contract.get("tests", [])
                ),
                "failures": failures,
            }
        )
    )
    raise SystemExit(0)

if mode == "script_stdout":
    lines = [
        line.strip()
        for line in stdout.getvalue().splitlines()
        if line.strip()
    ]

    expected = contract.get(
        "expected_stdout",
        [],
    )

    ok = lines == expected

    print(
        json.dumps(
            {
                "ok": ok,
                "reason": (
                    None
                    if ok
                    else "stdout_mismatch"
                ),
                "actual_stdout": lines,
                "expected_stdout": expected,
            }
        )
    )
    raise SystemExit(0)

if mode == "script_state":
    expected_state = contract.get(
        "expected_state",
        {},
    )

    actual_state = {
        key: normalize(namespace.get(key))
        for key in expected_state
    }

    ok = all(
        equivalent(
            actual_state.get(key),
            expected,
        )
        for key, expected in expected_state.items()
    )

    print(
        json.dumps(
            {
                "ok": ok,
                "reason": (
                    None
                    if ok
                    else "state_mismatch"
                ),
                "actual_state": actual_state,
                "expected_state": expected_state,
            }
        )
    )
    raise SystemExit(0)

print(
    json.dumps(
        {
            "ok": False,
            "reason": "unsupported_execution_mode",
        }
    )
)
"""


def validate_code_candidate(
    prompt: str,
    candidate: str,
    *,
    timeout_seconds: float = 2.0,
) -> CodeValidationResult:
    reasons: list[str] = []
    evidence: dict[str, Any] = {}

    try:
        tree = ast.parse(candidate)
    except SyntaxError as exc:
        evidence["ast_parse"] = False
        evidence["syntax_error"] = {
            "line": exc.lineno,
            "offset": exc.offset,
            "message": exc.msg,
        }

        return CodeValidationResult(
            status="REJECTED",
            reasons=("python_syntax_invalid",),
            evidence=evidence,
        )

    evidence["ast_parse"] = True

    try:
        compile(
            candidate,
            "<candidate>",
            "exec",
        )
    except Exception as exc:
        evidence["compile_valid"] = False
        evidence["compile_error"] = repr(exc)

        return CodeValidationResult(
            status="REJECTED",
            reasons=("python_compile_invalid",),
            evidence=evidence,
        )

    evidence["compile_valid"] = True

    safe, safety_reasons = _audit_ast(tree)
    evidence["safe_ast"] = safe

    if not safe:
        evidence["safety_reasons"] = safety_reasons

        return CodeValidationResult(
            status="REJECTED",
            reasons=tuple(safety_reasons),
            evidence=evidence,
        )

    function_nodes = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    ]

    function_names = [
        node.name
        for node in function_nodes
    ]

    evidence["function_names"] = function_names
    evidence["definition_count"] = len(function_nodes)

    contract = infer_code_contract(prompt)
    evidence["contract_detected"] = (
        contract is not None
    )

    if contract is None:
        reasons.append("code_contract_unsupported")

        return CodeValidationResult(
            status="UNVERIFIED",
            reasons=tuple(reasons),
            evidence=evidence,
        )

    evidence["contract_name"] = contract["name"]
    evidence["execution_mode"] = contract["mode"]

    if contract["mode"] in {
        "function",
        "function_any_none",
    }:
        if not function_nodes:
            reasons.append("code_definition_missing")

            return CodeValidationResult(
                status="REJECTED",
                reasons=tuple(reasons),
                evidence=evidence,
            )

        expected_function = contract.get(
            "expected_function"
        )

        if (
            expected_function
            and expected_function not in function_names
        ):
            reasons.append(
                "expected_function_missing:"
                + expected_function
            )

            return CodeValidationResult(
                status="REJECTED",
                reasons=tuple(reasons),
                evidence=evidence,
            )

        if contract.get("require_docstring"):
            selected = None

            if expected_function:
                selected = next(
                    (
                        node
                        for node in function_nodes
                        if node.name == expected_function
                    ),
                    None,
                )

            if selected is None and function_nodes:
                selected = function_nodes[0]

            has_docstring = bool(
                selected
                and ast.get_docstring(selected)
            )

            evidence["docstring_present"] = (
                has_docstring
            )

            if not has_docstring:
                reasons.append(
                    "required_docstring_missing"
                )

                return CodeValidationResult(
                    status="REJECTED",
                    reasons=tuple(reasons),
                    evidence=evidence,
                )

    payload = {
        "code": candidate,
        "contract": contract,
        "function_names": function_names,
    }

    try:
        completed = subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                _RUNNER,
            ],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        evidence["behavior_timeout"] = True

        return CodeValidationResult(
            status="REJECTED",
            reasons=("code_behavior_timeout",),
            evidence=evidence,
        )

    evidence["behavior_returncode"] = (
        completed.returncode
    )

    raw_output = completed.stdout.strip()

    if not raw_output:
        evidence["behavior_stderr"] = (
            completed.stderr.strip()
        )

        return CodeValidationResult(
            status="REJECTED",
            reasons=("code_behavior_no_result",),
            evidence=evidence,
        )

    try:
        behavior = json.loads(
            raw_output.splitlines()[-1]
        )
    except Exception:
        evidence["behavior_stdout"] = raw_output
        evidence["behavior_stderr"] = (
            completed.stderr.strip()
        )

        return CodeValidationResult(
            status="REJECTED",
            reasons=("code_behavior_invalid_result",),
            evidence=evidence,
        )

    evidence["behavior"] = behavior
    evidence["behavior_verified"] = bool(
        behavior.get("ok")
    )

    if behavior.get("ok"):
        return CodeValidationResult(
            status="VERIFIED",
            reasons=(),
            evidence=evidence,
        )

    reason = (
        str(behavior.get("reason"))
        if behavior.get("reason")
        else "code_behavior_failed"
    )

    return CodeValidationResult(
        status="REJECTED",
        reasons=(reason,),
        evidence=evidence,
    )
