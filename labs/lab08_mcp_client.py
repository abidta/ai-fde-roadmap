"""Lab 8b - Use an MCP server's tools from a LangChain agent.

The agent never imports the orders code. It discovers the tool over the protocol, so the
same server also works in any other MCP client.

langchain.mcp is in beta. It replaces langchain-mcp-adapters, which is no longer maintained.
Run: python -m labs.lab08_mcp_client
"""

import asyncio
from pathlib import Path

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain_core.messages import AIMessage, ToolMessage

from labs.common import banner, call, get_model


def policy(messages, tools):
    last = messages[-1]
    if isinstance(last, ToolMessage):
        return AIMessage(f"Order A-1002 is {last.text}.")
    return call("order_status", order_id="A-1002")


async def ask(question: str) -> tuple[list[str], str]:
    async with MCPAdapter(Path(__file__).with_name("lab08_mcp_server.py")) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(get_model(policy), tools)
        result = await agent.ainvoke({"messages": [("user", question)]})
    return [t.name for t in tools], result["messages"][-1].text


def main():
    banner("Lab 8: MCP")
    names, reply = asyncio.run(ask("Where is order A-1002?"))
    print("Discovered tools:", names)
    print("Answer:", reply)


if __name__ == "__main__":
    main()
