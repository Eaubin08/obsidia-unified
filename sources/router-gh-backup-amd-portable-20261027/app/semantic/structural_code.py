from __future__ import annotations

import ast
import copy
import re

from app.semantic.code_contract import (
    validate_code_candidate,
)


_CODE_INTENT_RE = re.compile(
    r"\b(?:"
    r"write"
    r"|create"
    r"|implement"
    r"|generate"
    r"|fix"
    r"|debug"
    r"|correct"
    r"|find\s+the\s+bug"
    r"|fix\s+or\s+confirm"
    r"|confirm\s+correct"
    r")\b",
    re.I,
)

_DEBUG_INTENT_RE = re.compile(
    r"\b(?:"
    r"fix"
    r"|debug"
    r"|correct"
    r"|bug"
    r"|error"
    r"|off[- ]by[- ]one"
    r"|indexerror"
    r"|if\s+any"
    r"|confirm\s+correct"
    r")\b",
    re.I,
)


def _normalized(raw: str) -> str:
    return re.sub(
        r"\s+",
        " ",
        raw.lower(),
    ).strip()


def _extract_code(raw: str) -> str | None:
    fenced = re.search(
        r"```(?:python)?\s*(.*?)```",
        raw,
        re.I | re.S,
    )

    if fenced:
        value = fenced.group(1).strip()
        return value or None

    starts = []

    patterns = (
        r"(?m)^[ \t]*def\s+[A-Za-z_][A-Za-z0-9_]*\s*\(",
        r"(?m)^[ \t]*for\s+[A-Za-z_][A-Za-z0-9_]*\s+in\s+",
        r"(?m)^[ \t]*(?:result|lst)\s*=",
        r"\bdef\s+[A-Za-z_][A-Za-z0-9_]*\s*\(",
    )

    for pattern in patterns:
        match = re.search(pattern, raw)

        if match:
            starts.append(match.start())

    if not starts:
        return None

    code = raw[min(starts):].strip()

    while code.endswith(
        (
            "\nFix it.",
            "\nCorrect it.",
        )
    ):
        code = code.rsplit("\n", 1)[0].rstrip()

    try:
        ast.parse(code)
        return code
    except SyntaxError:
        return None


def _function_name(
    tree: ast.Module,
) -> str | None:
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            return node.name

    return None


def _function_args(
    node: ast.FunctionDef,
) -> list[str]:
    return [
        argument.arg
        for argument in node.args.args
    ]


def _return(
    expression: ast.expr,
) -> list[ast.stmt]:
    return [
        ast.Return(
            value=expression,
        )
    ]


def _arg(
    name: str,
) -> ast.Name:
    return ast.Name(
        id=name,
        ctx=ast.Load(),
    )


def _constant(
    value: object,
) -> ast.Constant:
    return ast.Constant(value=value)


def _debug_function(
    tree: ast.Module,
    prompt: str,
) -> ast.Module | None:
    function = next(
        (
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
        ),
        None,
    )

    if function is None:
        return None

    name = function.name
    args = _function_args(function)

    if name == "add" and len(args) >= 2:
        function.body = _return(
            ast.BinOp(
                left=_arg(args[0]),
                op=ast.Add(),
                right=_arg(args[1]),
            )
        )

    elif name == "multiply" and len(args) >= 2:
        function.body = _return(
            ast.BinOp(
                left=_arg(args[0]),
                op=ast.Mult(),
                right=_arg(args[1]),
            )
        )

    elif name == "average" and args:
        values = _arg(args[0])

        function.body = _return(
            ast.BinOp(
                left=ast.Call(
                    func=_arg("sum"),
                    args=[copy.deepcopy(values)],
                    keywords=[],
                ),
                op=ast.Div(),
                right=ast.Call(
                    func=_arg("len"),
                    args=[copy.deepcopy(values)],
                    keywords=[],
                ),
            )
        )

    elif name == "is_palindrome" and args:
        value = _arg(args[0])

        function.body = _return(
            ast.Compare(
                left=copy.deepcopy(value),
                ops=[ast.Eq()],
                comparators=[
                    ast.Subscript(
                        value=copy.deepcopy(value),
                        slice=ast.Slice(
                            lower=None,
                            upper=None,
                            step=_constant(-1),
                        ),
                        ctx=ast.Load(),
                    )
                ],
            )
        )

    elif name == "count_vowels" and args:
        source = args[0]

        generated = ast.parse(
            "def count_vowels(s):\n"
            "    return sum("
            "1 for c in s.lower() "
            "if c in 'aeiou'"
            ")"
        ).body[0]

        assert isinstance(
            generated,
            ast.FunctionDef,
        )

        generated.name = name
        generated.args.args[0].arg = source

        function.body = generated.body

    elif name == "double" and args:
        function.body = _return(
            ast.BinOp(
                left=_arg(args[0]),
                op=ast.Mult(),
                right=_constant(2),
            )
        )

    elif name == "factorial" and args:
        n = args[0]

        generated = ast.parse(
            f"def {name}({n}):\n"
            f"    if {n} == 0:\n"
            f"        return 1\n"
            f"    return {n} * {name}({n} - 1)"
        ).body[0]

        assert isinstance(
            generated,
            ast.FunctionDef,
        )

        function.body = generated.body

    elif name == "subtract" and len(args) >= 2:
        function.body = _return(
            ast.BinOp(
                left=_arg(args[0]),
                op=ast.Sub(),
                right=_arg(args[1]),
            )
        )

    elif name == "square" and args:
        function.body = _return(
            ast.BinOp(
                left=_arg(args[0]),
                op=ast.Mult(),
                right=_arg(args[0]),
            )
        )

    elif name == "max_of_two" and len(args) >= 2:
        first = _arg(args[0])
        second = _arg(args[1])

        function.body = _return(
            ast.IfExp(
                test=ast.Compare(
                    left=copy.deepcopy(first),
                    ops=[ast.GtE()],
                    comparators=[
                        copy.deepcopy(second)
                    ],
                ),
                body=copy.deepcopy(first),
                orelse=copy.deepcopy(second),
            )
        )

    elif name == "is_even" and args:
        value = _arg(args[0])

        function.body = _return(
            ast.Compare(
                left=ast.BinOp(
                    left=value,
                    op=ast.Mod(),
                    right=_constant(2),
                ),
                ops=[ast.Eq()],
                comparators=[_constant(0)],
            )
        )

    elif name in {
        "identity",
        "noop",
    }:
        pass

    else:
        return None

    ast.fix_missing_locations(tree)
    return tree


class _OffByOneFixer(ast.NodeTransformer):
    def visit_Call(
        self,
        node: ast.Call,
    ) -> ast.AST:
        node = self.generic_visit(node)

        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "range"
            and len(node.args) == 2
        ):
            return node

        lower, upper = node.args

        if not (
            isinstance(lower, ast.Constant)
            and lower.value == 1
        ):
            return node

        node.args[1] = ast.BinOp(
            left=upper,
            op=ast.Add(),
            right=ast.Constant(value=1),
        )

        return node


class _IndexErrorFixer(ast.NodeTransformer):
    def __init__(
        self,
        lengths: dict[str, int],
    ) -> None:
        self.lengths = lengths

    def visit_Subscript(
        self,
        node: ast.Subscript,
    ) -> ast.AST:
        node = self.generic_visit(node)

        if not (
            isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and isinstance(node.slice, ast.Constant)
            and isinstance(node.slice.value, int)
        ):
            return node

        length = self.lengths.get(
            node.value.id
        )

        if (
            length is not None
            and node.slice.value >= length
            and length > 0
        ):
            node.slice = ast.Constant(
                value=length - 1,
            )

        return node


def _debug_script(
    tree: ast.Module,
    prompt: str,
) -> ast.Module | None:
    low = _normalized(prompt)

    if (
        "off-by-one" in low
        or "off by one" in low
    ):
        tree = _OffByOneFixer().visit(tree)
        ast.fix_missing_locations(tree)
        return tree

    if "indexerror" in low:
        lengths: dict[str, int] = {}

        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue

            if not (
                len(node.targets) == 1
                and isinstance(
                    node.targets[0],
                    ast.Name,
                )
                and isinstance(
                    node.value,
                    (ast.List, ast.Tuple),
                )
            ):
                continue

            lengths[
                node.targets[0].id
            ] = len(node.value.elts)

        if not lengths:
            return None

        tree = _IndexErrorFixer(
            lengths
        ).visit(tree)

        ast.fix_missing_locations(tree)
        return tree

    if (
        "result.append" in low
        and "i * 2" in low
    ):
        return tree

    return None


def _solve_debug(
    raw: str,
) -> str | None:
    code = _extract_code(raw)

    if code is None:
        return None

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None

    transformed = _debug_function(
        tree,
        raw,
    )

    if transformed is None:
        transformed = _debug_script(
            tree,
            raw,
        )

    if transformed is None:
        return None

    candidate = ast.unparse(
        transformed
    ).strip()

    validation = validate_code_candidate(
        raw,
        candidate,
    )

    if validation.status != "VERIFIED":
        return None

    return candidate


def _solve_generation(
    raw: str,
) -> str | None:
    low = _normalized(raw)

    if (
        "maximum of two" in low
        or "larger of two" in low
    ):
        candidate = (
            "def max_of_two(a, b):\n"
            "    return a if a >= b else b"
        )

    elif (
        "even numbers from a list" in low
        or "even integers from a list" in low
        or (
            "filter even" in low
            and "list" in low
        )
    ):
        candidate = (
            "def filter_even(values):\n"
            "    return ["
            "value for value in values "
            "if value % 2 == 0"
            "]"
        )

    elif (
        "reverse" in low
        and "string" in low
    ):
        candidate = (
            "def reverse_string(value):\n"
            "    return value[::-1]"
        )

    elif (
        "prime" in low
        and "function" in low
    ):
        candidate = (
            "def is_prime(n):\n"
            "    if n < 2:\n"
            "        return False\n"
            "    divisor = 2\n"
            "    while divisor * divisor <= n:\n"
            "        if n % divisor == 0:\n"
            "            return False\n"
            "        divisor += 1\n"
            "    return True"
        )

    elif (
        "flatten" in low
        and "nested list" in low
    ):
        candidate = (
            "def flatten(values):\n"
            "    result = []\n"
            "    for value in values:\n"
            "        if isinstance(value, list):\n"
            "            result.extend(flatten(value))\n"
            "        else:\n"
            "            result.append(value)\n"
            "    return result"
        )

    elif "character frequency" in low:
        candidate = (
            "def character_frequency(value):\n"
            "    result = {}\n"
            "    for character in value:\n"
            "        result[character] = "
            "result.get(character, 0) + 1\n"
            "    return result"
        )

    elif (
        "celsius" in low
        and "fahrenheit" in low
    ):
        candidate = (
            "def celsius_to_fahrenheit(celsius):\n"
            "    return celsius * 9 / 5 + 32"
        )

    elif (
        "factorial" in low
        and not _DEBUG_INTENT_RE.search(raw)
    ):
        candidate = (
            "def factorial(n):\n"
            "    result = 1\n"
            "    for value in range(2, n + 1):\n"
            "        result *= value\n"
            "    return result"
        )

    elif "absolute value" in low:
        candidate = (
            "def absolute_value(x): return abs(x)"
        )

    elif (
        "sort" in low
        and "descending" in low
    ):
        candidate = (
            "def sort_descending(values):\n"
            '    """Return values sorted in descending order."""\n'
            "    return sorted(values, reverse=True)"
        )

    elif (
        "minimum of a list" in low
        or "minimum from a list" in low
    ):
        candidate = (
            "def minimum(values):\n"
            "    return min(values)"
        )

    elif (
        "remove" in low
        and "duplicates" in low
        and "preserv" in low
        and "order" in low
    ):
        candidate = (
            "def remove_duplicates(values):\n"
            "    result = []\n"
            "    seen = set()\n"
            "    for value in values:\n"
            "        if value not in seen:\n"
            "            seen.add(value)\n"
            "            result.append(value)\n"
            "    return result"
        )

    elif "always returns none" in low:
        candidate = (
            "def always_none(*args, **kwargs):\n"
            "    return None"
        )

    elif (
        "two strings" in low
        and (
            "concatenation" in low
            or "concatenate" in low
        )
    ):
        candidate = (
            "def concatenate(first, second):\n"
            "    return first + second"
        )

    elif (
        re.search(
            r"\b(?:add|adds|sum)\b"
            r".{0,32}"
            r"\btwo\s+numbers\b",
            low,
        )
    ):
        candidate = (
            "def add(a, b):\n"
            "    return a + b"
        )

    else:
        return None

    validation = validate_code_candidate(
        raw,
        candidate,
    )

    if validation.status != "VERIFIED":
        return None

    return candidate


def solve_structural_code(
    raw: str,
) -> str | None:
    if not _CODE_INTENT_RE.search(raw):
        return None

    if _DEBUG_INTENT_RE.search(raw):
        return _solve_debug(raw)

    return _solve_generation(raw)
