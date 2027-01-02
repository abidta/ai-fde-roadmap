# 2. Engineering foundations

Most of an AI deployment is ordinary software: reading data, calling APIs, handling failures, controlling access. The model is a small part. Weak foundations show up at the worst time, in front of the customer.

## Python that survives real data

Learn type hints, dataclasses, Pydantic, exceptions, context managers, `async` basics and `pytest`.

Customer data is never as clean as the sample they send. Validate it where it enters your system:

```python
from datetime import date
from pydantic import BaseModel, ValidationError, field_validator


class Invoice(BaseModel):
    number: str
    amount: float
    due: date

    @field_validator("amount", mode="before")
    @classmethod
    def european_decimals(cls, value):
        # "1.250,00" in the German office is "1250.00" everywhere else
        if isinstance(value, str) and "," in value:
            return value.replace(".", "").replace(",", ".")
        return value


good, rejected = [], []
for row in [
    {"number": "7", "amount": "1.250,00", "due": "2026-07-01"},
    {"number": "8", "amount": "n/a", "due": "2026-07-01"},
]:
    try:
        good.append(Invoice(**row))
    except ValidationError as error:
        rejected.append((row, error.errors()[0]["msg"]))

assert good[0].amount == 1250.0 and len(rejected) == 1
```

Keep the rejected rows and show them to the customer. "4% of your invoices have no amount" is often the first useful thing you deliver.

This validator has its own trap: `"1,250.00"` from the UK office becomes `1.25`. Never guess a format per value. Ask which system produced the file, and choose the rule from that.

## APIs and authentication

You will spend more time on access than on prompts.

| Topic | What to know |
|---|---|
| HTTP | Status codes, headers, timeouts, pagination, rate limits |
| Retries | Exponential backoff with random delay. Retry 429 and 5xx, not other 4xx |
| Idempotency | A retried "create payment" must not pay twice. Send a unique key |
| OAuth 2.0 / OIDC | Acting *as the user* versus as a service account. Token refresh |
| Webhooks | Verify signatures. Expect duplicates and wrong order |

**Example.** Your agent creates a support ticket. The request times out, but the ticket was created. A blind retry makes a second one. The fix is an idempotency key, not a better prompt. [Lab 6](../labs/lab06_human_approval.py) builds this.

### Sample: retries that behave

```python
import random
import time


class Temporary(Exception):
    """429, 503 or a timeout: worth trying again."""


def with_retries(action, tries=4, base=0.5, sleep=time.sleep):
    for attempt in range(tries):
        try:
            return action()
        except Temporary:
            if attempt == tries - 1:
                raise
            # Up to 0.5s, 1s, 2s... The randomness stops 100 clients retrying together.
            sleep(random.uniform(0, base * 2**attempt))


answers = iter([Temporary(), Temporary(), "ok"])


def flaky():
    result = next(answers)
    if isinstance(result, Exception):
        raise result
    return result


assert with_retries(flaky, sleep=lambda seconds: None) == "ok"
```

Any other exception, such as a wrong password, is not caught and fails at once. Passing `sleep` in as an argument means the test finishes immediately.

**Scenario.** A nightly job calls a customer's stock system at 02:00, just as its backup makes it slow. Without retries the job fails twice a week. With immediate retries it sends four times the traffic to a system that is already struggling. Waiting longer each time solves both.

## SQL

Customer data lives in databases. Be fluent in joins, `GROUP BY`, common table expressions, window functions and `EXPLAIN`.

A question you will be asked: "What is the latest status of each order?"

```sql
SELECT order_id, status
FROM (
  SELECT order_id, status,
         ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY changed_at DESC) AS n
  FROM order_events
) AS ranked
WHERE n = 1;
```

Always check row counts before and after a join. A join that silently doubles rows doubles the revenue in your report.

## Shipping

- **Git:** small commits, reviewed branches, no secrets in history
- **Docker:** build an image, run it as a non-root user, pass configuration through environment variables
- **CI:** tests and evals on every push. See [this repo's workflow](../.github/workflows/ci.yml)
- **One cloud, properly:** compute, object storage, a managed database, secrets, IAM, logs. Concepts transfer between AWS, Azure and Google Cloud

Kubernetes appears in infrastructure-focused FDE roles. Learn enough to read a deployment file, and leave the rest until a job needs it.

## Reading unfamiliar code

FDEs join systems they did not write. Practise this order:

1. Run it. Note every undocumented step.
2. Trace one request from entry to database and back.
3. Read the tests, then the most recently changed files.
4. Draw it on one page and ask someone who knows: "What have I got wrong?"

## Common mistakes

- Building the AI part before confirming you can get the data
- Catching every exception and carrying on, so failures stay hidden
- Testing only with the clean sample

## Exercises

1. Take a messy public CSV. Load it with validation and produce a report of rejected rows, grouped by reason.
2. Put a FastAPI service over it with API-key authentication, pagination and tests.
3. Write a client for an API you use. Make it survive a timeout, a 429 and an expired token. Test all three with fakes.
4. Clone an open-source project of 5,000+ lines and draw its request flow in under two hours.

**You are ready to move on when** your service is deployed, tested in CI, and fails with clear messages.

Next: [How LLMs behave](03-llm-fundamentals.md)
