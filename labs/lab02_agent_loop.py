"""Lab 2 - Write the agent loop by hand.

An agent is a while-loop: the model asks for a tool, your code runs it, the result goes
back, repeat until the model answers. Build it once and frameworks stop being magic.
Run: python -m labs.lab02_agent_loop
"""

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from labs.common import banner, call, get_model

STOCK = {"KETTLE-1": 0, "KETTLE-2": 14}


@tool
def check_stock(sku: str) -> str:
    """Return units in stock for one SKU, for example KETTLE-1."""
    if sku not in STOCK:
        # Tell the model what went wrong AND how to recover.
        return f"Unknown SKU {sku!r}. Known SKUs: {', '.join(STOCK)}"
    return f"{sku}: {STOCK[sku]} units"


TOOLS = {t.name: t for t in [check_stock]}


def policy(messages, tools):
    results = [m.text for m in messages if isinstance(m, ToolMessage)]
    if not results:
        return call("check_stock", sku="KETTLE-1")
    if len(results) == 1:
        return call("check_stock", sku="KETTLE-2")
    return AIMessage("KETTLE-1 is sold out. KETTLE-2 is available (14 units).")


def run_agent(question: str, max_steps: int = 6) -> list:
    model = get_model(policy).bind_tools(list(TOOLS.values()))
    messages = [
        SystemMessage("Answer stock questions using tools. If an item is out, check KETTLE-2."),
        HumanMessage(question),
    ]
    for _ in range(max_steps):  # a hard limit: never ship an agent without one
        reply = model.invoke(messages)
        messages.append(reply)
        if not reply.tool_calls:
            return messages
        for tc in reply.tool_calls:
            chosen = TOOLS.get(tc["name"])
            output = chosen.invoke(tc["args"]) if chosen else f"No tool named {tc['name']}"
            messages.append(ToolMessage(output, tool_call_id=tc["id"]))
    raise RuntimeError(f"Agent did not finish in {max_steps} steps")


def main():
    banner("Lab 2: agent loop by hand")
    for m in run_agent("Is KETTLE-1 available? If not, what can I offer?"):
        print(f"{m.type:>7}: {m.text or [(c['name'], c['args']) for c in m.tool_calls]}")


if __name__ == "__main__":
    main()
