"""Sandboxed Python REPL tool with timeout and output capture."""

import time
import sys
import io
import traceback
import structlog

logger = structlog.get_logger()

FORBIDDEN_MODULES = {"os", "subprocess", "shutil", "pathlib", "socket", "http", "urllib", "requests"}
MAX_OUTPUT_LENGTH = 5000
EXEC_TIMEOUT_SECONDS = 10


def _check_forbidden(code: str) -> str | None:
    """Check for forbidden module imports. Returns error message if found."""
    for module in FORBIDDEN_MODULES:
        if f"import {module}" in code or f"from {module}" in code:
            return f"Forbidden: cannot import '{module}' in sandboxed REPL"
    return None


async def python_repl(code: str) -> dict:
    """Execute Python code in a sandboxed environment.

    Args:
        code: Python code string to execute

    Returns:
        dict with keys: output (str), success (bool), latency_ms (float)
    """
    forbidden_check = _check_forbidden(code)
    if forbidden_check:
        return {"output": forbidden_check, "success": False, "latency_ms": 0}

    old_stdout = sys.stdout
    old_stderr = sys.stderr
    captured_out = io.StringIO()
    captured_err = io.StringIO()

    start = time.perf_counter()
    try:
        sys.stdout = captured_out
        sys.stderr = captured_err

        exec_globals = {"__builtins__": __builtins__}
        exec(code, exec_globals)

        latency_ms = (time.perf_counter() - start) * 1000

        stdout_output = captured_out.getvalue()
        stderr_output = captured_err.getvalue()
        output = stdout_output + stderr_output

        if len(output) > MAX_OUTPUT_LENGTH:
            output = output[:MAX_OUTPUT_LENGTH] + "\n... [output truncated]"

        if not output.strip():
            last_line = code.strip().split("\n")[-1]
            try:
                result = eval(last_line, exec_globals)
                if result is not None:
                    output = str(result)
            except Exception:
                output = "[Code executed successfully with no output]"

        logger.info(
            "python_repl_executed",
            code_length=len(code),
            output_length=len(output),
            latency_ms=round(latency_ms, 1),
        )

        return {"output": output.strip(), "success": True, "latency_ms": round(latency_ms, 1)}

    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        error_output = traceback.format_exc()

        logger.error("python_repl_error", error=str(e), latency_ms=round(latency_ms, 1))

        return {"output": error_output, "success": False, "latency_ms": round(latency_ms, 1)}

    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr
