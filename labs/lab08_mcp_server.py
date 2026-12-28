"""Lab 8a - A small MCP server exposing one read-only tool over stdio.

Uses the MCP Python SDK 2.x. Older tutorials import FastMCP from mcp.server.fastmcp;
version 2 renamed that class to MCPServer. Lab 8b starts this file for you.
"""

from mcp.server import MCPServer

server = MCPServer("orders")
ORDERS = {"A-1001": "delivered", "A-1002": "in transit"}


@server.tool()
def order_status(order_id: str) -> str:
    """Look up the delivery status of one order, for example A-1001."""
    return ORDERS.get(order_id, f"No order {order_id}. IDs look like A-1001.")


if __name__ == "__main__":
    server.run()
