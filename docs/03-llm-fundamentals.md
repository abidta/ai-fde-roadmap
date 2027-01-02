# 3. How LLMs behave

You do not need to train models to deploy them. You do need to predict how they fail.

**Lab:** `python -m labs.lab01_first_call`

## The mental model

A model receives text and predicts what comes next, one token at a time. A token is a word or part of a word. Four consequences:

| Fact | What it means for your design |
|---|---|
| It has no memory between calls | Your app must send the relevant history each time |
| It knows training data and what you send | Private or recent facts must be put in the context |
| It produces likely text, not checked text | It can be fluent and wrong. Verify what matters |
| Output varies between runs | Test many cases, several times. One good demo proves little |

Reliability compounds. If a task succeeds 75% of the time, three independent runs in a row all succeed about 42% of the time (0.75³). Anthropic uses this example to argue for [measuring consistency](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) in customer-facing agents.

## Context is a budget

Everything you send competes for attention and costs money: instructions, history, documents, tool descriptions. Send what the task needs.

A useful order for a prompt:

1. The role and the goal
2. Rules, with the reason for each
3. Reference material, clearly marked as data
4. A few varied examples
5. The actual input

**Real example.** AppFolio built a copilot for property managers. LangChain reports that choosing relevant examples for each request, known as dynamic few-shot prompting, raised its text-to-data accuracy [from about 40% to about 80%](https://www.langchain.com/blog/customers-appfolio). The figure is the company's own. The gain came from better context, not a new framework or a bigger model.

### Sample: choosing examples for each request

```python
EXAMPLES = [
    {"ask": "tenants with overdue rent", "query": "rent.status = 'overdue'"},
    {"ask": "leases ending next month", "query": "lease.end < month(+1)"},
    {"ask": "open repair requests", "query": "repair.status = 'open'"},
]


def pick(question: str, k: int = 1) -> list[dict]:
    words = set(question.lower().split())
    return sorted(EXAMPLES, key=lambda e: -len(words & set(e["ask"].split())))[:k]


def build_prompt(question: str) -> str:
    shots = "\n".join(f"Q: {e['ask']}\nA: {e['query']}" for e in pick(question))
    return f"Write a query.\n\n{shots}\n\nQ: {question}\nA:"


assert "overdue" in build_prompt("which tenants have overdue rent")
```

Counting shared words is enough to show the idea. Real systems use embedding search. The structure stays the same: keep a library of good examples and send only the closest few.

**Scenario.** You have 200 correct examples. Sending all of them costs money on every request and buries the relevant ones. Sending the best five is cheaper and usually clearer. Each failure you fix becomes example 201, so the system improves without a new prompt.

## Structured output

Software cannot act on a paragraph. Ask for a schema:

```python
from typing import Literal
from pydantic import BaseModel, Field


class Ticket(BaseModel):
    order_id: str | None = Field(description="Order ID exactly as written, or null if absent")
    category: Literal["damaged", "late", "billing", "other"]
```

- **Allow "not found".** With `order_id: str`, a model that finds no ID has to invent one. `str | None` gives it an honest answer.
- **Use fixed choices** for anything your code branches on.
- **A valid shape is not a correct answer.** `A-1002` can match the pattern and still be the wrong order. Check it against the database.

## Choosing a model

Do not choose from a leaderboard. Choose on your own examples:

1. Collect 20 to 50 real inputs with correct answers.
2. Start with a strong model, to learn whether the task is possible at all.
3. Move to cheaper models until quality drops below what the customer needs.
4. Record accuracy, slowest typical response time, and cost per task.

**Cost, worked through.** Say each request uses 6,000 input tokens and 500 output tokens, at made-up prices of $3 and $15 per million tokens. That is 6,000 × $3/1M + 500 × $15/1M = $0.018 + $0.0075 = **$0.0255**. At 40,000 requests a month, about **$1,020**. An agent that makes five calls per request costs roughly five times more, often above that because the history grows with each step. Do this sum before the customer asks. Look up current prices, since they change often.

Prompt caching can cut the cost of a long, unchanging prefix. Put fixed content first and changing content last.

## Prompt, retrieval or fine-tuning?

| Problem | Try first |
|---|---|
| It does not know our facts | Retrieval ([chapter 5](05-rag.md)) |
| It ignores a rule or format | Clearer prompt, examples, structured output |
| It must be right every time | Code, not a model |
| Prompting works but is too slow or expensive at scale | A smaller model, then perhaps fine-tuning |

## Common mistakes

- Asking a model to do arithmetic, date logic or permission checks
- Adding rules to the prompt after each failure until they contradict each other
- Judging a prompt change from two examples

## Exercises

1. Run Lab 1 live. Send an email with no order number. Then change the field to `str` and compare.
2. Send the same request ten times. How many different answers do you get? Which differences matter?
3. Extract five fields from 20 real documents. Score each *field* separately. Which one fails most, and why?

**You are ready to move on when** you can estimate the monthly cost of a feature and name three ways it will fail.

Next: [Agents and LangChain](04-langchain.md)
