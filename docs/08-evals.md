# 8. Evals and observability

An eval is a test for a system whose output varies. It answers the customer's real question: "How do we know it works?"

**Lab:** `python -m labs.lab09_evals`

## Start by reading, not scoring

Hamel Husain and Shreya Shankar call error analysis the most important activity in evals ([FAQ](https://hamel.dev/blog/posts/evals-faq/)). The method:

1. Collect 50 to 100 real outputs, with all the steps in between.
2. Read each one and write a short note on the *first* thing that went wrong.
3. Group the notes into categories.
4. Count them. Fix the biggest.

**Example of a result** (invented numbers):

| Failure | Count of 60 |
|---|---|
| Used an outdated policy document | 14 |
| Missed the second question in the email | 9 |
| Wrong tone | 2 |

You might have spent the week on tone, since that is what people mention. The data says to clean up the documents.

Do this with the customer's expert. People also [change their criteria as they see more outputs](https://arxiv.org/abs/2404.12272), so a rubric written on day one will be wrong. Plan to revise it.

## Build the test set

- Start with 20 to 50 tasks taken from real failures ([Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).
- Two experts should agree on the right answer. If they do not, the task is unclear, not the model.
- Include normal cases, edge cases, attacks, and cases where the right answer is "I don't know".
- Label each with a category, so you can see *what* broke.
- Keep some cases aside that you never tune against.

## Three kinds of grader

| Grader | Use for | Weakness |
|---|---|---|
| **Code** | Exact values, database state, format, limits | Cannot judge meaning |
| **LLM judge** | Tone, completeness, faithfulness | Has biases, and must itself be tested |
| **Person** | Setting the standard, unclear cases | Slow and costly |

**Check what happened, not what was said.** If the agent says "refund issued", look in the refunds table. The [capstone eval](../capstone/evals/run.py) does this.

## Testing the judge

A judge is a classifier. Compare it with human labels before you trust it:

- **Of the good answers, how many did it pass?**
- **Of the bad answers, how many did it catch?**

Accuracy alone misleads. In Lab 9 a judge that always says "pass" is 67% accurate and catches no failures.

Practical rules: ask for pass or fail rather than 1 to 5, judge one thing at a time, allow "unknown", and re-check after changing the judge's model. Known biases include favouring [longer answers and certain positions](https://arxiv.org/abs/2306.05685).

### Sample: a judge you can test

```python
from typing import Literal

from pydantic import BaseModel

from labs.common import ScriptedModel, call, structured


class Verdict(BaseModel):
    """Does the reply claim only what the source supports?"""

    reason: str                                 # first, so it reasons before deciding
    verdict: Literal["pass", "fail", "unknown"]


def fake_judge(messages, tools):                # replace with get_model(...) when live
    supported = "30 days" in messages[-1].text.split("REPLY:")[1]
    return call("Verdict", reason="compared the limits", verdict="pass" if supported else "fail")


def judge(source: str, reply: str) -> str:
    model = structured(ScriptedModel(policy=fake_judge), Verdict)
    return model.invoke(f"SOURCE: {source}\nREPLY: {reply}").verdict


labelled = [("Return it within 30 days.", "pass"), ("You have 90 days.", "fail")]
source = "Returns are accepted for 30 days."
for want in ("pass", "fail"):       # check both: a judge that fails everything catches every bad answer
    group = [reply for reply, human in labelled if human == want]
    assert sum(judge(source, reply) == want for reply in group) / len(group) == 1.0
```

**Scenario.** A travel company's judge passed 96% of replies, and everyone was pleased. Someone then labelled 100 by hand and found 15 bad ones. The judge had caught 4. It was asked "is this reply good?", and polite replies looked good. Asking instead "does it state a price or date that is not in the source?" gave it something it could check. (Invented figures.)

## Evals can be wrong too

Anthropic describes a model scoring 42% on a benchmark. After fixing over-strict grading, unclear tasks and tasks that could not be reproduced, it scored [95%](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents). If a score surprises you, read the transcripts before changing the model.

## Turn it into a gate

```mermaid
flowchart LR
  P[Change] --> C[Evals in CI] -->|pass| S[Small rollout] --> M[Monitor]
  M --> F[New failures] --> T[Add to test set] --> C
  C -->|fail| P
```

Use two kinds of threshold:
- **Quality:** an average, such as 90% correct
- **Safety:** zero. One unauthorised refund fails the build, whatever the average

Agree both with the customer *before* you see the results.

## Observability

Offline evals cover what you thought of. Production shows the rest. Record for each run: inputs, retrieved documents, tool calls, model and prompt version, tokens, time and outcome.

LangSmith does this with `LANGSMITH_TRACING=true`. Alternatives include Langfuse, Arize Phoenix and plain OpenTelemetry. Traces contain customer data, so agree on where they are stored, for how long, and who can read them before turning this on.

Watch signals from users as well: how often they edit a draft, ask again, or give up and ask for a person.

## Real example: evals during discovery

OpenAI describes engineers joining a chip-verification team, [studying their work and building evals with them](https://openai.com/index/forward-deployed-engineering-means/) to test whether the AI wrote useful tests and diagnosed failures correctly. The evals did two jobs: they defined "good" in the customer's terms, and they decided whether to go ahead.

## Common mistakes

- Buying an eval tool before reading 50 outputs
- Reporting one average that hides a broken category
- Letting the same model write the answer, the test and the grade with no human check

## Exercises

1. In Lab 9, add a case that v2 fails. Fix v2 without breaking the others.
2. Take 50 outputs from your own app. Do the four steps above.
3. Write an LLM judge for one failure type, and report both rates against 40 of your own labels.
4. Run a live test set five times. Which cases are unstable?

**You are ready to move on when** you can defend your quality number to someone who doubts it.

Next: [Security](09-security.md)
