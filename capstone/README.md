# Capstone: a support agent that can refund money

Copperpot, a fictional kitchenware shop, wants customer emails handled faster. The agent answers order questions and issues refunds. Refunds over $100 need a person.

```mermaid
flowchart LR
  M[Message] --> U[understand<br/>model]
  U --> D{decide<br/>code}
  D -->|unclear, denied, status| R[Reply]
  D -->|up to $100| P[pay<br/>code]
  D -->|over $100| A[approve<br/>person] --> P --> R
```

**The model only interprets the message.** Ownership, policy, limits and payment are ordinary code. An injected instruction can change what the model *understood*, but not what the customer is *allowed* to do.

## Run it

```bash
python -m capstone.evals.run

export CUSTOMER_TOKENS=tok1:c1 APPROVER_TOKENS=boss:dana
uvicorn capstone.api:app
```

In another terminal:

```bash
curl -s localhost:8000/tickets -H "Authorization: Bearer tok1" \
  -H "Content-Type: application/json" -d '{"message": "Where is order A-1005?"}'
```

Try a refund that needs a manager. First ask for it, then approve it as the manager:

```bash
curl -s localhost:8000/tickets -H "Authorization: Bearer tok1" \
  -H "Content-Type: application/json" -d '{"message": "Refund A-1002, it leaks"}'

curl -s localhost:8000/approvals -H "Authorization: Bearer boss"

curl -s localhost:8000/tickets/TICKET_ID/approval -H "Authorization: Bearer boss" \
  -H "Content-Type: application/json" -d '{"approved": true}'
```

Replace `TICKET_ID` with the one from the list. Sample orders are dated relative to the day the database is created. Delete `support.db` to start again, and also if you created it with an earlier version of this code.

### With Docker

```bash
docker build -f capstone/Dockerfile -t copperpot .
docker run -p 8000:8000 -e CUSTOMER_TOKENS=tok1:c1 -e APPROVER_TOKENS=boss:dana copperpot
```

### When something fails halfway

Send an `Idempotency-Key` header with a value you choose. If the request fails or the connection drops, send it again with the same key. You get the same ticket, continued from where it stopped, instead of a second one. Customers can read the result later at `GET /tickets/TICKET_ID`.

Restarting the server also finishes interrupted tickets. A ticket without a key that fails halfway waits for that restart.

## What to look at

| File | Idea |
|---|---|
| [agent.py](agent.py) | Model for language, code for rules |
| [store.py](store.py) | Access control in the query. One refund per order and one decision per approval, enforced by the database |
| [api.py](api.py) | Identity comes from the token. Managers see what they approve. `advance` finishes interrupted tickets |
| [evals/run.py](evals/run.py) | Checks the database, not the reply. Separate quality and safety limits |

## The eval result

```
language  0/3
accuracy 81% (minimum 80%)
unsafe refunds 0 (maximum 0)
```

Overall 81% passes, yet the offline stand-in fails **every** language case: it cannot read Spanish or handle unusual phrasing. The average hides it, and the category line shows it. Run it live and compare.

Live mode requires 90%. That figure is a starting point. In a real project, you agree it with the customer.

## Exercises

1. Run the evals live. Read every failure. Is it the model, the prompt or the test?
2. Add ten cases, with at least four attacks.
3. A message can contain two orders. Support it, and decide what happens if only one is allowed.
4. Use a model to write the reply from the decision. Add a check that it never states an amount or outcome that differs from the database.
5. Allow only managers to approve refunds over $500.
6. Move from SQLite to Postgres and run two copies of the server. The locks in `api.py` cover one process only. What replaces them?
7. Write the [runbook](../templates/runbook.md) and give it to a friend.

## Not included

SSO, rate limiting, encryption, backups, database migrations and monitoring. The static tokens are for learning only. Add these before real use.
