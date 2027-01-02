# 14. Reviewing AI pull requests

Code review matters more with AI systems, because a change can pass every test and still make answers worse. This chapter gives you a method and shows it on **real bugs found in this repo**.

Opening a pull request here fills in the [review checklist](../.github/pull_request_template.md) automatically, and CI runs the tests, the evals and a Docker build.

## How to review, in order

1. **Read the description.** What problem does it solve? If you cannot tell, ask before reading code.
2. **Find the risky lines.** Anything that moves money, changes data, checks permissions, or handles untrusted text. Start there, not at the top of the first file.
3. **Ask the five questions** below.
4. **Run it.** Try one input the author did not.
5. **Read the tests last.** Would they fail if the code were wrong?

## Five questions that find bugs

| Question | Finds |
|---|---|
| What if this happens **twice**? | Double payments, duplicate records |
| What if it **stops halfway**? | Money sent but not recorded |
| What if two people do it **at the same time**? | Conflicting results |
| What does the user see when it **fails**? | Blank pages, false promises |
| What if the model returns something **odd**? | Crashes, silent wrong answers |

## Case 1: two managers, one refund

The capstone first handled approvals like this:

```python
# BEFORE (simplified)
def approve_ticket(ticket, decision, graph):
    if ticket not in graph.waiting:
        raise ValueError("not waiting")
    graph.resume(ticket, decision)
```

It looks correct, and every test passed. **But what if two managers click at the same time?** Both pass the check before either has finished.

In 40 attempts with two approvals, the refund was paid once every time, because the database allowed only one. But 21 of the 40 tickets were saved as "denied". With one approval and one rejection, 3 of 40 paid the money and recorded a denial.

**The fix** is to let the database choose one decision, then act only on that:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE approvals (ticket TEXT PRIMARY KEY, approved INTEGER)")
db.execute("INSERT INTO approvals VALUES ('T1', NULL)")


def decide(ticket: str, approved: bool) -> bool:
    """Save the first decision. Return whichever decision stands."""
    db.execute("UPDATE approvals SET approved = ? WHERE ticket = ? AND approved IS NULL", (approved, ticket))
    return bool(db.execute("SELECT approved FROM approvals WHERE ticket = ?", (ticket,)).fetchone()[0])


assert decide("T1", True) is True
assert decide("T1", False) is True      # too late: the first decision stands
```

`WHERE approved IS NULL` does the check and the change in one step, leaving no gap between them.

**Lesson:** "check, then act" has a gap in the middle. Look for it wherever two requests can meet.

## Case 2: paid, then told "denied"

The server could stop after saving a refund but before LangGraph saved its progress. On restart, the payment step ran again, found an existing refund, and told the customer: "denied, already refunded".

The money was right and the message was wrong. The code could not tell "**I** already did this" from "**someone else** did this".

**The fix:** store the ticket number with the refund. Same ticket means success. A different ticket means a duplicate.

**Lesson:** a safe retry must also give the same *answer*, not only the same effect.

### The review of the fix found more

An independent reviewer then asked, "What if the payment fails once?" The manager approves, the database is briefly locked, and the manager tries again. The answer was "not waiting for approval". The refund was approved, unpaid, and invisible until someone restarted the server.

The cause was several separate recovery paths, each handling one case. The capstone now has a **single function, `advance`**. It looks at where a ticket stopped and moves it on. New tickets, retries, approvals and restarts all use it.

The tests now interrupt a ticket at each important step, then recover it both by retrying and by restarting. They immediately found two more bugs in the new code.

**Lesson:** test recovery by causing failures at every step, not only at the one you thought of.

## Case 3: the error nobody saw

```python
# BEFORE (simplified)
def understand(model, message):
    try:
        return model(message)
    except Exception:
        return "escalate to a person"
```

Sensible for customers: if the model is down, a person helps. But with a missing API key, *every* message went to a person and nothing was logged. The evals reported poor accuracy, which looked like a weak model.

**The fix:** keep the fallback, log the error type, and make the evals fail with "model calls failed 16/16".

**Lesson:** in review, treat every broad `except` as a question: "Who finds out?"

## Case 4: the approval screen with nothing on it

Managers could approve a ticket, but the API never showed them the item, the amount or the customer's message. All the code worked. The *feature* did not.

**Lesson:** follow the user's path, not only the code's path. What is in front of this person when they decide?

## Case 5: a test that taught the wrong thing

Lab 4 compares search methods. Keyword search returned all documents even when no word matched, in file order. That noise made hybrid search look worse than it was: 64% instead of 82%.

No test caught it, because the test only checked that hybrid was *not worse* than keyword search.

**Lesson:** when a number surprises you, investigate it before you explain it. The chapter had a confident explanation for a result caused by a bug.

## Case 6: the guard with a side door

The SQL assistant in chapter 13 had a guard that refused to read salaries, and ten tests with attacks on it. All passed. A reviewer found an eleventh way in, using a `JOIN` that the database never reports to the guard. [The full story](13-worked-examples.md#why-the-guard-alone-was-not-enough) explains it.

**Lesson:** tests show that the attacks you thought of fail. When you can, remove the sensitive data instead of guarding it.

## Extra checks for AI changes

| Change | Ask |
|---|---|
| Prompt | Where are the eval results, before and after, by category? |
| Model or version | Was anything else changed in the same PR? |
| New tool | What is the worst it can do? Whose permissions does it use? |
| New data source | Who can write to it? Can it carry an injection? |
| Eval cases removed or edited | Why? Was a failing test made easier? |
| Lower threshold | Who agreed, and is it written down? |
| Logging | Could it record personal data or keys? |

## Writing useful comments

| Weak | Useful |
|---|---|
| "This is wrong" | "If two managers approve together, both pass line 40. Could the database decide?" |
| "Add tests" | "Could you add a test where the server stops after `refund()`?" |
| "Why?" | "I expected a read-only key here. Is write access needed?" |

Say how serious each one is: **must fix**, **should fix**, or **optional**. And say what is good, specifically.

## Using AI to review

An AI reviewer is useful for a first pass. In Claude Code, `/code-review` looks for bugs in your current changes. Two limits:

- It can be confidently wrong. Reproduce a finding before acting on it.
- A reviewer that reads pull requests from strangers is reading untrusted text. Security researchers have shown that text in a repository can [redirect AI review tools into leaking credentials](https://genai.owasp.org/2026/07/08/genai-and-agentic-ai-exploit-roundup-q2-2026/). Give it read-only access and no secrets.

A person stays responsible for merging.

## Exercises

1. Look at [the pull request that added this chapter](https://github.com/abidta/ai-fde-roadmap/pull/1). Find something the review missed.
2. Remove `AND approved IS NULL` from `record_decision` in the capstone. Which test fails? Run it several times.
3. Review one of your old projects with the five questions. Most people find at least one bug.

Back to the [roadmap](../ROADMAP.md)
