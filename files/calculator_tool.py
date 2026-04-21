"""
Calculator Tool
Safe mathematical expression evaluator for agents.
"""

import ast
import math
import operator
import logging
from typing import Union

logger = logging.getLogger(__name__)

# Allowed operators
_OPS = {
    ast.Add:      operator.add,
    ast.Sub:      operator.sub,
    ast.Mult:     operator.mul,
    ast.Div:      operator.truediv,
    ast.Pow:      operator.pow,
    ast.USub:     operator.neg,
    ast.FloorDiv: operator.floordiv,
    ast.Mod:      operator.mod,
}

# Safe math functions
_SAFE_FUNCS = {
    "sqrt": math.sqrt,
    "log":  math.log,
    "log2": math.log2,
    "exp":  math.exp,
    "abs":  abs,
    "round": round,
    "floor": math.floor,
    "ceil":  math.ceil,
    "pi":    math.pi,
    "e":     math.e,
}


class CalculatorTool:
    """
    Safe arithmetic evaluator — no exec/eval of arbitrary code.
    Agents can use this for numeric reasoning tasks.
    """

    def compute(self, expression: str) -> Union[float, str]:
        """
        Evaluate a mathematical expression safely.

        Args:
            expression: e.g. "sqrt(16) + 2 ** 8"

        Returns:
            Numeric result or error message string
        """
        try:
            tree   = ast.parse(expression, mode="eval")
            result = self._eval_node(tree.body)
            logger.debug("calc(%s) = %s", expression, result)
            return result
        except Exception as exc:
            return f"Error: {exc}"

    def _eval_node(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in _OPS:
                raise ValueError(f"Unsupported operator: {op_type}")
            return _OPS[op_type](self._eval_node(node.left), self._eval_node(node.right))
        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in _OPS:
                raise ValueError(f"Unsupported operator: {op_type}")
            return _OPS[op_type](self._eval_node(node.operand))
        if isinstance(node, ast.Call):
            func_name = node.func.id if isinstance(node.func, ast.Name) else None
            if func_name not in _SAFE_FUNCS:
                raise ValueError(f"Function not allowed: {func_name}")
            args = [self._eval_node(a) for a in node.args]
            return _SAFE_FUNCS[func_name](*args)
        if isinstance(node, ast.Name):
            if node.id in _SAFE_FUNCS:
                return _SAFE_FUNCS[node.id]
            raise ValueError(f"Unknown name: {node.id}")
        raise TypeError(f"Unsupported node type: {type(node)}")
