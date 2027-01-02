# 10. Production

A demo works when you run it. Production works when you are asleep and the provider is down.

**Project:** the [capstone](../capstone/README.md)

## A reference shape

```mermaid
flowchart LR
  U[User] --> G[API<br/>login, limits] --> A[Agent<br/>LangGraph]
  A --> M[Model provider]
  A --> T[Customer systems]
  A --> D[(Postgres<br/>state, audit)]
  A --> H[Approval queue]
  A -.-> O[Traces and alerts]
```

Requests that take longer than a few seconds should go to a queue. Return a ticket number straight away and send updates.

## When things break

| Failure | Plan |
|---|---|
| Provider down or slow | Timeout, retry with backoff, fall back to another model, then to a person |
| Rate limited | Queue and limit concurrency. Request more quota before launch |
| Invalid output | Validate, retry once with the error, then escalate |
| Tool fails | Tell the model it failed. Never let it guess |
| Server restarts | Checkpointed state and idempotent actions |
| Model version changes | Pin it, and run evals before upgrading |

A fallback model is a different model. Run your evals on it too, or you will find out how it behaves during an outage.

## Speed

In order of usual payoff: remove unnecessary model calls, run independent calls in parallel, use a smaller model for simple steps, cache fixed prompt content, and stream the reply so people see progress.

Watch the slowest 5% of requests (p95) as well as the average. Those are the ones users remember.

## Cost

Measure **cost per completed task**, not per call. A cheap model that fails and needs a person can cost more overall.

```python
def cost_per_task(model_cost: float, success_rate: float, human_cost: float) -> float:
    """Every attempt costs money. Failures also cost a person's time."""
    return model_cost + (1 - success_rate) * human_cost


cheap = cost_per_task(model_cost=0.01, success_rate=0.80, human_cost=4.00)
strong = cost_per_task(model_cost=0.06, success_rate=0.93, human_cost=4.00)
assert round(cheap, 2) == 0.81 and round(strong, 2) == 0.34
```

**Scenario.** With these invented figures, the model that costs six times more per call is less than half the price per finished task. The result depends on what a failure costs, so measure that first. If nobody had to fix the failures, the cheap model would win.

Set a limit per request, per user and per day, with alerts before you reach them.

## Hosting

| Option | Good for |
|---|---|
| Your own container, as in the capstone | Full control, fits the customer's existing platform |
| LangSmith Agent Server, previously LangSmith Deployment and LangGraph Platform | Managed persistence, queues and a visual debugger. Check the plan and cost |
| The customer's cloud AI service | Strict data location or purchasing rules |

The customer's platform team often decides. Ask early.

## Rolling out

1. **Shadow:** it runs on real traffic, but nobody sees the output. Compare it with what people did.
2. **Assist:** a few volunteers see its drafts.
3. **Limited:** 5% of traffic, simple cases only.
4. **Expand:** when the agreed numbers hold for an agreed time.

Decide in advance what makes you roll back, and who has the authority. Practise it once. A switch that turns the agent off without a deployment is worth building first.

## Real example: Klarna

Klarna's LangGraph-based assistant is the best-known deployment in customer service. OpenAI reported [2.3 million conversations in its first month](https://openai.com/index/klarna), two-thirds of service chats.

In 2025 its chief executive said the focus on cost had [lowered quality](https://www.entrepreneur.com/business-news/klarna-ceo-reverses-course-by-hiring-more-humans-not-ai/491396), and the company began hiring so customers could always reach a person. It was not a retreat from AI. Klarna later [raised its estimate](https://www.customerexperiencedive.com/news/klarna-says-ai-agent-work-853-employees/805987/) of the assistant's workload from 700 to 853 full-time staff.

**What to take from it**
- Measure quality and cost together. A single metric will be met at the expense of the other.
- Always offer a route to a person.
- These are the company's own figures. "Equivalent to 853 staff" describes workload, not people dismissed.

## Launch checklist

- [ ] Evals pass, including zero tolerance on safety cases
- [ ] A person can take over at any point
- [ ] The off switch works, and somebody other than you has used it
- [ ] Limits on steps, spending and request rate
- [ ] Logs hold no secrets, and personal data has an agreed retention period
- [ ] Alerts reach a named person
- [ ] [Runbook](../templates/runbook.md) tested by someone who did not write it
- [ ] Backups restored at least once

## Common mistakes

- Launching to everyone on the first day
- Alerts that nobody owns
- Upgrading the model and the prompt together, so you cannot tell which caused the change

## Exercises

1. Work through the capstone exercises.
2. Stop the model provider in the middle of a run by blocking the network. What does the user see?
3. Work out cost per completed task for your own project, including human time on failures.
4. Run [the outage example](../examples/provider_outage.py), then read [its explanation](13-worked-examples.md#example-5-surviving-a-provider-outage).

**You are ready to move on when** someone else can operate your system using only the runbook.

Next: [Working with customers](11-customer-work.md)
