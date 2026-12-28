"""Lab 6 - Pause for a human, survive a restart, never pay twice.

The graph stops before a payment, saves itself to SQLite and exits. A different process
(simulated here by rebuilding everything) resumes it hours later.

The trap: on resume, LangGraph re-runs the interrupted node FROM ITS FIRST LINE. Any side
effect placed before interrupt() happens twice. Pay in a separate, idempotent node.
Run: python -m labs.lab06_human_approval
"""

import sqlite3
import tempfile
from pathlib import Path
from typing import Literal, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from labs.common import banner


class State(TypedDict, total=False):
    invoice: str
    amount: float
    result: str


def build(db: Path):
    def approve(state: State) -> Command[Literal["pay", "__end__"]]:
        decision = interrupt({"question": f"Pay {state['invoice']} for {state['amount']:.2f}?"})
        if decision == "approve":
            return Command(goto="pay")
        return Command(goto=END, update={"result": "rejected"})

    def pay(state: State) -> dict:
        with sqlite3.connect(db) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS payments (invoice TEXT PRIMARY KEY, amount REAL)")
            # The primary key is the idempotency key: a retry inserts nothing.
            row = conn.execute("INSERT OR IGNORE INTO payments VALUES (?, ?)", (state["invoice"], state["amount"]))
        return {"result": "paid" if row.rowcount else "already paid"}

    g = StateGraph(State)
    g.add_node("approve", approve)
    g.add_node("pay", pay)
    g.add_edge(START, "approve")
    g.add_edge("pay", END)
    return g.compile(checkpointer=SqliteSaver(sqlite3.connect(db, check_same_thread=False)))


def main():
    banner("Lab 6: human approval")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        db = Path(tmp) / "app.db"
        config = {"configurable": {"thread_id": "INV-7"}}
        paused = build(db).invoke({"invoice": "INV-7", "amount": 1250.0}, config)
        print("Paused:", paused["__interrupt__"][0].value)
        print("... process exits, manager approves two hours later ...")
        done = build(db).invoke(Command(resume="approve"), config)
        print("Result:", done["result"])


if __name__ == "__main__":
    main()
