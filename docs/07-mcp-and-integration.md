# 7. MCP and enterprise integration

An agent is only as useful as the systems it can reach. This is where much of an FDE's time goes.

**Lab:** `python -m labs.lab08_mcp_client`

## What MCP is

The Model Context Protocol is an open standard for connecting AI applications to tools and data. You write a server once, and any compatible client can use it.

```mermaid
flowchart LR
  A[Your agent] --> P((MCP))
  B[Claude, an IDE,<br/>other clients] --> P
  P --> O[Orders server]
  P --> K[Documents server]
```

| Use MCP when | Use a plain function when |
|---|---|
| Several AI apps need the same system | Only your app needs it |
| Another team owns the integration | It lives in the same codebase |
| The customer wants to plug in their own tools | You want the fewest moving parts |

A server can offer **tools** (actions), **resources** (data to read) and **prompts** (templates). It can run locally over standard input and output, or remotely over HTTP.

## What changed recently

Most tutorials are out of date here:

- **SDK 2.x** renamed `FastMCP` to `MCPServer`. The separate `fastmcp` package is a different project.
- **The [2026-07-28 specification](https://raw.githubusercontent.com/modelcontextprotocol/modelcontextprotocol/main/docs/specification/2026-07-28/changelog.mdx)** removed sessions and the `initialize` handshake. Sampling, roots, logging and the old HTTP+SSE transport are deprecated.
- **LangChain** now includes `langchain.mcp`, still in beta. It replaces `langchain-mcp-adapters`.

## Before you connect a server

An MCP server runs code and returns text your model will read. Treat it like any dependency:

- Read the source, or trust the publisher. Pin the version.
- Give it the least access that works, read-only first.
- Allow only the tools you need.
- Treat what it returns as untrusted ([chapter 9](09-security.md)).

## Enterprise reality

| What you will meet | How to handle it |
|---|---|
| No API | Ask for database views, scheduled exports or existing reports before considering screen automation |
| SSO and approvals | Request access in week one. It can take longer than the code |
| No outbound internet | Find out where the model can run: their cloud, a private endpoint, on site |
| Test data unlike production | Ask for an anonymised production sample |
| "Customer" means three things | Write a one-page glossary and have both teams agree |
| Slow legacy system | Cache reads, queue writes, respect its limits |

## Whose identity does the agent use?

This is the most important integration decision.

- **As the user:** the source system enforces its own permissions. Prefer this.
- **As a service account:** simpler, but the account can see everything, so *your* code must check every request.

**Example.** An HR assistant uses one admin account. An employee asks, "What does my manager earn?" The API returns it, because the account is allowed to. Nothing was hacked. The design was wrong.

## Writing back

Reading can embarrass you. Writing can cause damage. Go in stages:

1. **Suggest:** the agent drafts and a person copies it
2. **Approve:** the agent prepares and a person clicks
3. **Act, with limits:** small, reversible actions only
4. **Act:** once you have months of evidence

Every write needs an idempotency key, an audit record and a way to undo it.

## Common mistakes

- Wrapping all 200 endpoints of an API as tools. Build the few that match the user's tasks
- Assuming the test environment behaves like production
- Finding out about the security review the week before launch

## Exercises

1. Add `cancel_order(order_id)` to the lab's server, refusing orders already delivered. Return an error the model can act on.
2. Write an MCP server for a read-only API you use. Connect it to a client such as Claude Code.
3. Draw the data flow of the capstone. Mark each point where identity is checked.

**You are ready to move on when** you can say, for every tool, whose permissions it uses.

Next: [Evals](08-evals.md)
