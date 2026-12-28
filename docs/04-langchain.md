# 4. Agents and LangChain

**Labs:** `python -m labs.lab02_agent_loop`, then `python -m labs.lab03_create_agent`

## An agent is a loop

```mermaid
flowchart LR
  Q[Question] --> M[Model]
  M -->|wants a tool| T[Your code runs it]
  T -->|result| M
  M -->|no tool needed| A[Answer]
```

The model never runs anything. It *asks*, and your code decides whether to do it. That gap is where permissions, logging and approvals belong.

Do Lab 2 before Lab 3. Once you have written the loop, you can debug any framework.

## Workflow or agent?

Anthropic draws a [useful line](https://www.anthropic.com/engineering/building-effective-agents): in a **workflow**, your code fixes the steps. In an **agent**, the model chooses them.

| Situation | Use |
|---|---|
| One question, one answer | A single call |
| Steps are known in advance | Workflow |
| Steps depend on what is found along the way | Agent |
| Mistakes are expensive and hard to undo | Workflow, with a person approving |

Its main advice is to find the simplest solution and add complexity only when needed. Customers rarely want "an agent". They want invoices processed.

## LangChain, LangGraph, Deep Agents

They are layers from the same company, and the [docs](https://docs.langchain.com/oss/python/langchain/overview) describe them like this:

| Layer | What it is | Use it when |
|---|---|---|
| **LangChain** | Framework: models, tools, `create_agent`, middleware | You want a standard agent quickly, or need to switch model providers |
| **LangGraph** | Runtime: explicit state and steps, saved progress | You mix fixed and agentic steps, wait for people, or must survive crashes |
| **Deep Agents** | Ready-made harness: files, subagents, context management | Long, open-ended tasks. Still pre-1.0, so expect breaking changes |
| **LangSmith** | Separate commercial product: tracing, evals, hosting | You need to see what happened in production |

LangChain agents run on LangGraph. You can also use LangGraph without LangChain.

## create_agent and middleware

`create_agent` is Lab 2's loop, maintained by someone else. **Middleware** is code that runs around each step. It is where production requirements go:

| Need | Middleware |
|---|---|
| Stop runaway loops and cost | `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware` |
| Survive a provider outage | `ModelRetryMiddleware`, `ModelFallbackMiddleware` |
| Remove personal data | `PIIMiddleware` |
| Ask a person first | `HumanInTheLoopMiddleware` |
| Keep long conversations within limits | `SummarizationMiddleware` |
| Your own rule | `@wrap_tool_call`, `@before_model`, `@dynamic_prompt` |

This runs offline and pauses before sending money:

```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from labs.common import ScriptedModel, call


def send_payment(invoice: str) -> str:
    """Pay one invoice."""
    return f"{invoice} paid"


def policy(messages, tools):
    if isinstance(messages[-1], ToolMessage):
        return AIMessage(messages[-1].text)
    return call("send_payment", invoice="INV-7")


agent = create_agent(
    ScriptedModel(policy=policy),
    [send_payment],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"send_payment": True})],
    checkpointer=InMemorySaver(),  # required: the pause has to be stored somewhere
)
config = {"configurable": {"thread_id": "1"}}
paused = agent.invoke({"messages": [("user", "Pay INV-7")]}, config)
assert "__interrupt__" in paused
done = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config)
assert done["messages"][-1].text == "INV-7 paid"
```

For new agents the docs recommend adding `interrupt_mode="per_call"`, where each pending tool call gets its own decision. Its resume format differs from the one above, so check the docs when you switch.

## Designing tools

A tool description is a prompt. The model picks tools by reading it.

| Weak | Better |
|---|---|
| `query(sql)` | `order_status(order_id)` |
| "Gets data" | "Look up delivery status of one order, for example A-1001" |
| Returns `null` | Returns "No order A-9. IDs look like A-1001" |
| Returns 5,000 rows | Returns the top 20 and says how to narrow the search |

**Real example.** While building a coding agent, Anthropic found its model made mistakes with relative file paths after changing directory. They changed the tool to [require absolute paths](https://www.anthropic.com/engineering/building-effective-agents) and the error went away. Fix the tool before you write another paragraph of instructions.

## Do you need a framework at all?

The lasting criticism is that frameworks hide the prompt and make debugging harder. Octomind [explained why it removed LangChain](https://octomind.dev/blog/why-we-no-longer-use-langchain-for-building-our-ai-agents): its high-level abstractions became limiting as requirements grew. That was about an older version, but the point still applies.

- **Skip it** for one call or a short fixed chain with one provider.
- **Use LangChain** to swap providers or get tested middleware.
- **Use LangGraph** when runs must pause, resume or survive crashes.
- **Follow the customer.** If their team already runs something else, that usually decides it.

Alternatives worth recognising: OpenAI Agents SDK, Claude Agent SDK, Pydantic AI, Google ADK, CrewAI and LlamaIndex. All share the loop you wrote in Lab 2.

## Outdated code you will meet

Many tutorials predate LangChain 1.0. Tested on langchain 1.7.1 and langgraph 1.3.6:

| Old | Today | Use instead |
|---|---|---|
| `from langchain.chains import LLMChain` | Import error | Call the model directly |
| `from langchain.agents import AgentExecutor` | Import error | `create_agent` |
| `initialize_agent(...)` | Import error | `create_agent` |
| `langgraph.prebuilt.create_react_agent` | Works, with a warning | `create_agent` |
| `langchain-mcp-adapters` | Works with old MCP SDK only, unmaintained | `langchain.mcp` |
| `mcp.server.fastmcp.FastMCP` | Import error on MCP SDK 2 | `mcp.server.MCPServer` |

Old projects can keep running with the `langchain-classic` package. You may be asked to migrate one.

## Common mistakes

- No limit on steps
- Twenty overlapping tools, when five clear ones would do
- Letting an exception from a tool end the whole run

## Exercises

1. Add `restock_date(sku)` to Lab 2. Rewrite its description badly, run it live, and see how tool choice changes.
2. Make `check_stock` raise an error at random. Compare Lab 2 with Lab 3.
3. Rebuild Lab 3 without LangChain, using a provider's own SDK. Which parts did you miss?

**You are ready to move on when** you can write the loop from memory and argue both for and against using a framework.

Next: [Retrieval](05-rag.md)
