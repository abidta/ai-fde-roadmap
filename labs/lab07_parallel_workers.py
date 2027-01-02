"""Lab 7 - Fan out work with Send, then combine it.

Use case: review a contract clause by clause. The number of clauses is known only at run
time, so the graph creates one worker per clause and merges the results.
Run: python -m labs.lab07_parallel_workers
"""

import operator
import re
from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy, Send
from pydantic import BaseModel

from labs.common import banner, call, get_model, structured

CONTRACT = """1. Either party may terminate with 30 days written notice.
2. The supplier's liability is unlimited.
3. Invoices are payable within 60 days.
4. This agreement renews automatically for 36 months."""


class Finding(BaseModel):
    """Risk assessment of one contract clause."""

    clause: int
    risky: bool
    reason: str


class State(TypedDict):
    contract: str
    findings: Annotated[list[Finding], operator.add]  # parallel writers need a reducer
    report: str


class WorkerInput(TypedDict):
    number: int
    text: str


def policy(messages, tools):
    text = messages[-1].text
    number = int(re.search(r"Clause (\d+)", text).group(1))
    risky = "unlimited" in text or "automatically" in text
    return call("Finding", clause=number, risky=risky, reason="needs legal review" if risky else "standard")


def fan_out(state: State) -> list[Send]:
    clauses = re.findall(r"^(\d+)\. (.+)$", state["contract"], re.MULTILINE)
    return [Send("review", {"number": int(n), "text": t}) for n, t in clauses]


def review(job: WorkerInput) -> dict:
    model = structured(get_model(policy), Finding)
    return {"findings": [model.invoke([HumanMessage(f"Clause {job['number']}: {job['text']}\nIs it risky for the supplier?")])]}


def combine(state: State) -> dict:
    # Merging is arithmetic, so it is code. Do not pay a model to join strings.
    risky = [f for f in sorted(state["findings"], key=lambda f: f.clause) if f.risky]
    lines = [f"- Clause {f.clause}: {f.reason}" for f in risky]
    return {"report": f"{len(risky)} of {len(state['findings'])} clauses flagged\n" + "\n".join(lines)}


def build():
    g = StateGraph(State)
    g.add_node("review", review, retry_policy=RetryPolicy(max_attempts=3))
    g.add_node("combine", combine)
    g.add_conditional_edges(START, fan_out, ["review"])
    g.add_edge("review", "combine")
    g.add_edge("combine", END)
    return g.compile()


def main():
    banner("Lab 7: parallel workers")
    # max_concurrency keeps you inside the provider's rate limit.
    print(build().invoke({"contract": CONTRACT, "findings": []}, {"max_concurrency": 2})["report"])


if __name__ == "__main__":
    main()
