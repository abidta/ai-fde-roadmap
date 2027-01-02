"""The customer's data in SQLite: orders, refunds, approvals and tickets."""

import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

WAITING = "waiting_for_approval"

SEED = [
    # order_id, customer_id, item, amount, delivered this many days ago, final_sale
    ("A-1001", "c1", "KX-200 kettle", 45.00, 10, 0),
    ("A-1002", "c1", "Espresso machine", 480.00, 8, 0),
    ("A-1003", "c1", "Clearance toaster", 20.00, 9, 1),
    ("A-1004", "c1", "Filter pack", 15.00, 110, 0),
    ("A-1005", "c1", "Milk frother", 35.00, None, 0),
    ("B-2001", "c2", "Coffee grinder", 90.00, 7, 0),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY, customer_id TEXT, item TEXT, amount REAL,
    delivered_on TEXT, final_sale INTEGER);
-- One refund per order, enforced by the database rather than by good intentions.
CREATE TABLE IF NOT EXISTS refunds (
    order_id TEXT PRIMARY KEY, ticket_id TEXT NOT NULL, amount REAL, approved_by TEXT);
-- One row per question asked of a manager. The first decision is final.
CREATE TABLE IF NOT EXISTS approvals (
    ticket_id TEXT PRIMARY KEY, order_id TEXT, item TEXT, amount REAL, message TEXT,
    approved INTEGER, decided_by TEXT);
-- status is NULL until the first step finishes.
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id TEXT PRIMARY KEY, customer_id TEXT, message TEXT, status TEXT, reply TEXT);
"""


class Store:
    def __init__(self, path: str | Path, today: date | None = None):
        self.path = str(path)
        today = today or date.today()
        rows = [
            (oid, cust, item, amount, None if ago is None else str(today - timedelta(days=ago)), final)
            for oid, cust, item, amount, ago, final in SEED
        ]
        with closing(self._connect()) as db, db:
            db.executescript(SCHEMA)
            db.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?)", rows)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def _one(self, sql: str, args: tuple) -> dict | None:
        with closing(self._connect()) as db:
            row = db.execute(sql, args).fetchone()
        return dict(row) if row else None

    def _all(self, sql: str) -> list[dict]:
        with closing(self._connect()) as db:
            return [dict(row) for row in db.execute(sql)]

    def _write(self, sql: str, args: tuple) -> None:
        with closing(self._connect()) as db, db:
            db.execute(sql, args)

    # Orders and refunds

    def order_for(self, customer_id: str, order_id: str) -> dict | None:
        """Look up an order. Filtering by customer HERE is the access control."""
        return self._one("SELECT * FROM orders WHERE order_id = ? AND customer_id = ?", (order_id, customer_id))

    def refunded(self, order_id: str) -> bool:
        return self._one("SELECT 1 FROM refunds WHERE order_id = ?", (order_id,)) is not None

    def refund(self, order_id: str, amount: float, approved_by: str, ticket_id: str) -> bool:
        """Refund once per order. True if THIS ticket's refund is in place.

        Retrying the same ticket after a crash returns True again, because its refund did
        happen. A different ticket for the same order gets False.
        """
        self._write("INSERT OR IGNORE INTO refunds VALUES (?,?,?,?)", (order_id, ticket_id, amount, approved_by))
        row = self._one("SELECT ticket_id FROM refunds WHERE order_id = ?", (order_id,))
        return row["ticket_id"] == ticket_id

    # Approvals

    def request_approval(self, ticket_id: str, order: dict, message: str) -> None:
        """Safe to repeat, because LangGraph re-runs the node that calls it."""
        self._write(
            "INSERT OR IGNORE INTO approvals (ticket_id, order_id, item, amount, message) VALUES (?,?,?,?,?)",
            (ticket_id, order["order_id"], order["item"], order["amount"], message),
        )

    def pending_approvals(self) -> list[dict]:
        return self._all(
            "SELECT ticket_id, order_id, item, amount, message FROM approvals WHERE approved IS NULL ORDER BY rowid"
        )

    def record_decision(self, ticket_id: str, approved: bool, by: str) -> dict | None:
        """Save the decision if there is none yet, and return whichever decision stands."""
        self._write(
            "UPDATE approvals SET approved = ?, decided_by = ? WHERE ticket_id = ? AND approved IS NULL",
            (int(approved), by, ticket_id),
        )
        return self.decision(ticket_id)

    def decision(self, ticket_id: str) -> dict | None:
        row = self._one("SELECT * FROM approvals WHERE ticket_id = ? AND approved IS NOT NULL", (ticket_id,))
        return {"approved": bool(row["approved"]), "by": row["decided_by"]} if row else None

    # Tickets

    def open_ticket(self, ticket_id: str, customer_id: str, message: str) -> None:
        """Save the request before working on it, so a crash cannot lose it."""
        self._write(
            "INSERT OR IGNORE INTO tickets (ticket_id, customer_id, message) VALUES (?,?,?)",
            (ticket_id, customer_id, message),
        )

    def ticket(self, ticket_id: str) -> dict | None:
        return self._one("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))

    def set_status(self, ticket_id: str, status: str, reply: str) -> None:
        self._write("UPDATE tickets SET status = ?, reply = ? WHERE ticket_id = ?", (status, reply, ticket_id))

    def unfinished_tickets(self) -> list[str]:
        """Interrupted part-way, or decided by a manager and not yet carried out."""
        rows = self._all(
            "SELECT ticket_id FROM tickets LEFT JOIN approvals USING (ticket_id)"
            f" WHERE status IS NULL OR (status = '{WAITING}' AND approved IS NOT NULL)"
        )
        return [row["ticket_id"] for row in rows]


def refund_block_reason(order: dict, today: date, window_days: int = 30) -> str | None:
    """The returns policy as code: testable, explainable, identical every time."""
    if order["delivered_on"] is None:
        return "it has not been delivered yet"
    if order["final_sale"]:
        return "it was a final-sale item"
    if (today - date.fromisoformat(order["delivered_on"])).days > window_days:
        return f"it was delivered more than {window_days} days ago"
    return None
