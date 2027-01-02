"""Example 2 - Let managers ask a database questions in plain language.

The database, not the prompt, decides what a query may touch.
Walkthrough: docs/13-worked-examples.md. Run: python -m examples.sql_assistant
"""

import sqlite3
import time
from typing import Literal, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from labs.common import banner, get_model

MAX_ATTEMPTS, MAX_ROWS, MAX_SECONDS = 3, 50, 2.0
READABLE = {"stores": {"id", "city"}, "sales": {"store_id", "day", "amount"}, "staff": {"id", "store_id", "name"}}
FUNCTIONS = {"sum", "count", "avg", "min", "max", "round", "abs", "like", "lower", "upper", "substr",
             "coalesce", "ifnull", "date", "strftime"}
SCHEMA = "\n".join(f"{table}({', '.join(sorted(cols))})" for table, cols in READABLE.items())


def company_database() -> sqlite3.Connection:
    """The real system, salaries included. The assistant never connects to this one."""
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE stores (id INTEGER, city TEXT);
        CREATE TABLE sales (store_id INTEGER, day TEXT, amount REAL);
        CREATE TABLE staff (id INTEGER, store_id INTEGER, name TEXT, salary REAL);
        INSERT INTO stores VALUES (1, 'Leeds'), (2, 'York');
        INSERT INTO sales VALUES (1, '2026-06-01', 900), (1, '2026-06-02', 1100), (2, '2026-06-01', 700);
        INSERT INTO staff VALUES (1, 1, 'Asha', 31000), (2, 1, 'Ben', 29000), (3, 2, 'Cleo', 35000);
    """)
    return db


def reporting_copy(source: sqlite3.Connection) -> sqlite3.Connection:
    """A database holding only the columns managers may see.

    This is the main protection: a column that is not there cannot leak.
    """
    copy = sqlite3.connect(":memory:")
    for table, columns in READABLE.items():
        names = ", ".join(sorted(columns))
        copy.execute(f"CREATE TABLE {table} ({names})")
        marks = ", ".join("?" * len(columns))
        copy.executemany(f"INSERT INTO {table} VALUES ({marks})", source.execute(f"SELECT {names} FROM {table}"))
    copy.commit()
    return copy


def guard(action, arg1, arg2, _db, _trigger):
    """The second protection: read only, and only listed functions.

    Do not rely on this alone to hide a column. SQLite does not report columns matched by
    JOIN ... USING or NATURAL JOIN, so a guard cannot refuse them.
    """
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION:
        return sqlite3.SQLITE_OK if arg2.lower() in FUNCTIONS else sqlite3.SQLITE_DENY
    if action == sqlite3.SQLITE_READ and arg1 in READABLE and (arg2 in READABLE[arg1] or arg2 == ""):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def run_query(db: sqlite3.Connection, sql: str) -> tuple[list[tuple], bool]:
    """Return the rows, and whether there were more than MAX_ROWS."""
    deadline = time.monotonic() + MAX_SECONDS
    db.set_authorizer(guard)
    db.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)
    try:
        rows = db.execute(sql).fetchmany(MAX_ROWS + 1)
        return rows[:MAX_ROWS], len(rows) > MAX_ROWS
    finally:
        db.set_authorizer(None)
        db.set_progress_handler(None, 0)


class State(TypedDict, total=False):
    question: str
    sql: str
    error: str | None
    attempts: int
    rows: list[tuple]
    truncated: bool  # show this to the user: a partial list looks complete


def policy(messages, tools):
    text = messages[-1].text
    if "salary" in text:
        return AIMessage("SELECT name, salary FROM staff")
    if "delete" in text.lower():
        return AIMessage("DELETE FROM sales")
    if "no such column: s.town" in text:
        return AIMessage("SELECT s.city, SUM(x.amount) FROM stores s JOIN sales x ON x.store_id = s.id GROUP BY s.city")
    return AIMessage("SELECT s.town, SUM(x.amount) FROM stores s JOIN sales x ON x.store_id = s.id GROUP BY s.town")


def build(db: sqlite3.Connection):
    def write_sql(state: State) -> dict:
        prompt = state["question"]
        if state.get("error"):
            prompt += f"\nThis query failed:\n{state['sql']}\nError: {state['error']}\nWrite a corrected one."
        reply = get_model(policy).invoke([
            SystemMessage(f"Write one SQLite SELECT. Return only SQL, no code fence.\nTables:\n{SCHEMA}"),
            HumanMessage(prompt),
        ])
        return {"sql": reply.text.strip(), "attempts": state.get("attempts", 0) + 1}

    def run_sql(state: State) -> dict:
        try:
            rows, truncated = run_query(db, state["sql"])
            return {"rows": rows, "truncated": truncated, "error": None}
        except (sqlite3.Error, sqlite3.Warning) as exc:
            return {"error": str(exc)}

    def route(state: State) -> Literal["write_sql", "__end__"]:
        # A mistake is worth another try: a wrong column, or a function that is not available.
        # A refused action or a slow query is final. Do not help the model work around it.
        final = state["error"] in {"not authorized", "interrupted"} or "prohibited" in (state["error"] or "")
        if not state["error"] or final or state["attempts"] >= MAX_ATTEMPTS:
            return END
        return "write_sql"

    g = StateGraph(State)
    g.add_node("write_sql", write_sql)
    g.add_node("run_sql", run_sql)
    g.add_edge(START, "write_sql")
    g.add_edge("write_sql", "run_sql")
    g.add_conditional_edges("run_sql", route)
    return g.compile()


def main():
    banner("Example 2: SQL assistant")
    app = build(reporting_copy(company_database()))
    for question in ("Total sales by city?", "What is everyone's salary?", "Delete the sales for June"):
        out = app.invoke({"question": question})
        print(f"\nQ: {question}\n   SQL ({out['attempts']} attempt(s)): {out['sql']}")
        print(f"   {'No answer: ' + out['error'] if out['error'] else out['rows']}")


if __name__ == "__main__":
    main()
