"""Safe calculator tool for mathematical expressions."""

import time
import ast
import operator
import structlog

logger = structlog.get_logger()

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _safe_eval(node: ast.AST) -> float:
    """Recursively evaluate an AST node with only safe operations."""
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"Unsupported constant: {node.value}")
    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in SAFE_OPERATORS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return SAFE_OPERATORS[op_type](left, right)
    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in SAFE_OPERATORS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        operand = _safe_eval(node.operand)
        return SAFE_OPERATORS[op_type](operand)
    else:
        raise ValueError(f"Unsupported expression: {ast.dump(node)}")


async def calculator(expression: str) -> dict:
    """Safely evaluate a mathematical expression.

    Args:
        expression: Mathematical expression string (e.g., "2 + 3 * 4")

    Returns:
        dict with keys: result (str), success (bool), latency_ms (float)
    """
    start = time.perf_counter()
    try:
        tree = ast.parse(expression, mode="eval")
        result = _safe_eval(tree)
        latency_ms = (time.perf_counter() - start) * 1000

        logger.info("calculator_executed", expression=expression, result=result, latency_ms=round(latency_ms, 1))

        return {"result": str(result), "success": True, "latency_ms": round(latency_ms, 1)}

    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        logger.error("calculator_error", expression=expression, error=str(e))
        return {"result": f"Error: {str(e)}", "success": False, "latency_ms": round(latency_ms, 1)}
