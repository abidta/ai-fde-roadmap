# 6. LangGraph

LangGraph runs a process you draw as a graph and saves its progress after each step. Use it when work has to pause, resume, branch or survive a crash.

**Labs:** `lab05_langgraph_basics`, `lab06_human_approval`, `lab07_parallel_workers`

## The five ideas

| Idea | Meaning |
|---|---|
| **State** | A typed dictionary shared by all steps |
| **Node** | A function that reads the state and returns *only what changed* |
| **Edge** | What runs next. It can depend on the state |
| **Reducer** | How an update combines with the old value |
| **Checkpointer** | Saves state after each step, under a `thread_id` |

```python
import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    total: int                                  # replaced on update
    log: Annotated[list[str], operator.add]     # appended on update


def double(state: State) -> dict:
    return {"total": state["total"] * 2, "log": ["doubled"]}


graph = StateGraph(State)
graph.add_node("double", double)
graph.add_edge(START, "double")
graph.add_conditional_edges("double", lambda s: END if s["total"] > 10 else "double")
app = graph.compile()

assert app.invoke({"total": 3, "log": []}) == {"total": 12, "log": ["doubled", "doubled"]}
```

If two parallel nodes write the same field without a reducer, LangGraph raises an error. That is useful: it found a conflict you would otherwise have lost.

## Patterns

| Pattern | Shape | Example |
|---|---|---|
| Chain | A → B → C | Extract, check, save |
| Router | Classify, then branch | Refund or delivery question |
| Loop with a check | Write → check → rewrite | Lab 5 |
| Parallel workers | Split → many → combine | Lab 7: one worker per contract clause |
| Agent as a node | Fixed steps around a flexible one | Research step inside an approval process |

The last is the most useful in enterprises: rules outside, flexibility inside.

## Waiting for a person

`interrupt()` stops the graph and saves it. Hours later, on another server, `Command(resume=...)` continues it.

**The trap:** on resume, the interrupted node runs again **from its first line**.

```python
from langgraph.types import interrupt


def pay_invoice(invoice): ...


def wrong(state):
    pay_invoice(state["invoice"])           # runs again on resume: paid twice
    interrupt("Was that right?")


def approve(state):                         # right: only ask here
    return {"approved": interrupt(f"Pay {state['invoice']}?")}


def pay(state):                             # act in a later node, with an idempotency key
    if state["approved"]:
        pay_invoice(state["invoice"])
```

Also, do not wrap `interrupt()` in a broad `try/except`. It works by raising an exception, and you would swallow it.

Saving a request *before* `interrupt()` is fine if repeating it changes nothing. The capstone does this to list what is waiting for a manager.

Separate nodes are not enough alone. If the process dies after paying but before saving, the node runs again. The database key in Lab 6 is what makes payment happen once.

## Durability and failure

- **Storage:** `InMemorySaver` for tests, SQLite for one machine, Postgres for production
- **`durability=`** `"exit"`, `"async"` or `"sync"`: from fastest to safest. Use `"sync"` when losing a step is costly
- **`RetryPolicy`** on nodes that call unreliable services
- **`timeout=`** on nodes. Works on async nodes only
- **Changing a live graph:** saved runs may refer to nodes you renamed. Let them finish first, or keep the old names

## Streaming

`app.stream(..., stream_mode="updates")` shows each step, and `"messages"` shows tokens. Users will wait longer if they can see progress. The newer typed format needs `version="v2"` passed explicitly. Avoid `stream_events(version="v3")` on graphs: it arrived in May 2026 and is already deprecated.

## One agent or many?

| Evidence | Finding |
|---|---|
| [Anthropic's research system](https://www.anthropic.com/engineering/multi-agent-research-system) | A lead with subagents beat one agent by 90.2% on an internal test, using about 15 times the tokens of a chat |
| [Cognition, 2025](https://cognition.com/blog/dont-build-multi-agents) | Parallel agents make conflicting decisions. Avoid them |
| [Cognition, 2026](https://cognition.ai/blog/multi-agents-working) | Extra agents help when only one of them writes |

They mostly agree. **Use several agents for independent reading. Use one writer for connected work.** Start with one agent, and split only when you can measure the gain.

## Real examples

**LinkedIn.** Its internal SQL assistant uses several LangGraph agents to turn questions into queries. Most sessions, 80% by [its account](https://www.zenml.io/llmops-database/building-a-production-text-to-sql-assistant-with-multi-agent-architecture), start from a "Fix with AI" button shown when a query fails. The lesson is about placement: put help where people are already stuck.

**Uber.** Its test-writing agent reuses a separate code-checking agent as one step, a benefit of building with composable graphs. Uber reports about 10% more test coverage, which it [converts to 21,000 hours saved](https://www.zenml.io/llmops-database/building-ai-developer-tools-using-langgraph-for-large-scale-software-development). That is a calculation, not a measurement. Expect a customer's finance team to notice the difference.

## Common mistakes

- Using a graph for three steps that a plain function could do
- Storing large files in state, which is saved at every step. Store a reference
- Running the same `thread_id` twice at once. Lock it first, as the capstone does
- Reusing a `thread_id` between customers, which leaks one's data to another

## Exercises

1. In Lab 5, remove the attempt limit and make the check impossible to pass. What stops it?
2. In Lab 6, move the payment above `interrupt()` and remove the primary key. Confirm it pays twice.
3. In Lab 7, make one clause fail every time. Change the graph so the report still appears and names the missing clause.

**You are ready to move on when** you pass the phase 3 checkpoint: kill it, restart it, approve it, and it happens once.

Next: [MCP and integration](07-mcp-and-integration.md)
