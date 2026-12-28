"""Lab 3 - The same agent with LangChain's create_agent, plus middleware.

create_agent replaces the loop from Lab 2. Middleware is where production concerns go:
limits, redaction, retries, approvals. Compare the line counts.
Run: python -m labs.lab03_create_agent
"""

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, PIIMiddleware, wrap_tool_call
from langchain_core.messages import ToolMessage

from labs.common import banner, get_model
from labs.lab02_agent_loop import check_stock, policy

TOOL_LOG: list[str] = []


@wrap_tool_call
def log_and_contain(request, handler):
    """Record every tool call, and turn a crash into a message the model can react to."""
    TOOL_LOG.append(request.tool_call["name"])
    try:
        return handler(request)
    except Exception as exc:  # noqa: BLE001 - this is the containment boundary
        return ToolMessage(
            f"Tool failed: {type(exc).__name__}. Do not guess; tell the user it is unavailable.",
            tool_call_id=request.tool_call["id"],
            status="error",
        )


def build():
    return create_agent(
        get_model(policy),
        tools=[check_stock],
        system_prompt="Answer stock questions using tools. If an item is out, check KETTLE-2.",
        middleware=[
            ModelCallLimitMiddleware(run_limit=6, exit_behavior="end"),
            PIIMiddleware("email", strategy="redact"),
            log_and_contain,
        ],
    )


def main():
    banner("Lab 3: create_agent + middleware")
    result = build().invoke(
        {"messages": [("user", "Is KETTLE-1 available? Reply to priya@example.com")]}
    )
    for m in result["messages"]:
        print(f"{m.type:>7}: {m.text or [(c['name'], c['args']) for c in m.tool_calls]}")
    print("Tool log:", TOOL_LOG)


if __name__ == "__main__":
    main()
