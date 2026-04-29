"""Node 3: Coder — Python code generation and execution.

Uses GPT-4 (complex reasoning) with sandboxed Python REPL tool.
"""

import structlog
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.agents.state import AgentState
from app.agents.tools.python_repl import python_repl
from app.config import get_settings

logger = structlog.get_logger()

CODER_SYSTEM_PROMPT = """You are a Python coding specialist. Your job is to:
1. Understand the user's coding request
2. Write clean, efficient Python code to solve it
3. The code MUST print its output using print() statements

IMPORTANT RULES:
- Always use print() to display results
- Handle edge cases
- Keep code concise but readable
- Do NOT import os, subprocess, shutil, socket, http, or requests (sandboxed environment)
- For math: use the math module or basic arithmetic
- For data: you can use list comprehensions, dicts, etc.

Respond with ONLY the Python code to execute, no markdown fences, no explanation.
Just pure Python code."""


async def coder_node(state: AgentState) -> dict:
    """Generates and executes Python code.

    Input: state.query, state.analysis (optional context from analyst)
    Output: state.code_output, state.active_node, state.execution_path, state.latency_ms
    Tools: Python REPL (sandboxed)
    """
    settings = get_settings()
    query = state.get("query", "")
    analysis = state.get("analysis", "")

    llm = ChatOpenAI(
        model=settings.coder_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )

    context = f"User Query: {query}"
    if analysis:
        context += f"\n\nAnalysis Context: {analysis}"

    messages = [
        SystemMessage(content=CODER_SYSTEM_PROMPT),
        HumanMessage(content=context),
    ]

    try:
        response = await llm.ainvoke(messages)
        code = response.content.strip()

        if code.startswith("```python"):
            code = code[9:]
        if code.startswith("```"):
            code = code[3:]
        if code.endswith("```"):
            code = code[:-3]
        code = code.strip()

        repl_result = await python_repl(code)

        if not repl_result["success"]:
            logger.warning("coder_first_attempt_failed", error=repl_result["output"][:200])
            retry_messages = messages + [
                HumanMessage(
                    content=f"The code failed with error:\n{repl_result['output']}\n\nPlease fix it and try again. Respond with ONLY the corrected code."
                ),
            ]
            retry_response = await llm.ainvoke(retry_messages)
            code = retry_response.content.strip()
            if code.startswith("```python"):
                code = code[9:]
            if code.startswith("```"):
                code = code[3:]
            if code.endswith("```"):
                code = code[:-3]
            code = code.strip()
            repl_result = await python_repl(code)

        output = f"```python\n{code}\n```\n\n**Output:**\n```\n{repl_result['output']}\n```"

        logger.info(
            "coder_completed",
            success=repl_result["success"],
            code_length=len(code),
            repl_latency_ms=repl_result["latency_ms"],
        )

        latency_ms = state.get("latency_ms", {})
        latency_ms["python_repl"] = repl_result["latency_ms"]

        return {
            "code_output": output,
            "active_node": "coder",
            "execution_path": state.get("execution_path", []) + ["coder"],
            "latency_ms": latency_ms,
        }

    except Exception as e:
        logger.error("coder_failed", error=str(e))
        return {
            "code_output": f"[Coder error: {str(e)}]",
            "active_node": "coder",
            "execution_path": state.get("execution_path", []) + ["coder"],
            "error": f"Coder error: {str(e)}",
        }
