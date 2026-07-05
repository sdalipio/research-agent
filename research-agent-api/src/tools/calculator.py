"""Safe calculator tool — evaluates arithmetic without using eval().

LLMs are unreliable at exact arithmetic, so we give the agent a real calculator.
Uses ast parsing to allow only math operations (no arbitrary code execution).
"""

import ast
import operator
import math

from src.tools.base import Tool

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

_FUNCTIONS = {
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "exp": math.exp, "abs": abs, "round": round,
    "floor": math.floor, "ceil": math.ceil,
}

_CONSTANTS = {"pi": math.pi, "e": math.e}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants are allowed.")
    if isinstance(node, ast.BinOp):
        return _OPERATORS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp):
        return _OPERATORS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.Name):
        if node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        raise ValueError(f"Unknown name: {node.id}")
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id in _FUNCTIONS:
            args = [_eval(a) for a in node.args]
            return _FUNCTIONS[node.func.id](*args)
        raise ValueError("Unknown or disallowed function.")
    raise ValueError("Unsupported expression.")


def calculate(expression: str) -> str:
    """Evaluate a math expression like '124000000 * 0.995 ** 139'."""
    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval(tree.body)
        return f"{expression} = {result}"
    except Exception as e:
        return f"ERROR: could not evaluate '{expression}': {e}"


calculator_tool = Tool(
    name="calculator",
    description=(
        "Evaluate an exact arithmetic/math expression. Use this for ANY "
        "calculation instead of doing math yourself. Supports + - * / ** % //, "
        "and functions sqrt, log, log10, sin, cos, tan, exp, abs, round, "
        "floor, ceil, plus constants pi and e."
    ),
    parameters={
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The math expression to evaluate, e.g. '(124e6) * 0.995**139'",
            }
        },
        "required": ["expression"],
    },
    func=calculate,
)
