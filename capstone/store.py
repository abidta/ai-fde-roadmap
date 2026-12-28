"""The customer's 'legacy system': orders and refunds in SQLite."""

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

SEED = [
    # order_id, customer_id, item, amount, delivered_on, final_sale
    ("A-1001", "c1", "KX-200 kettle", 45.00, "2026-06-10", 0),
    ("A-1002", "c1", "Espresso machine", 480.00, "2026-06-12", 0),
    ("A-1003", "c1", "Clearance toaster", 20.00, "2026-06-11", 1),
    ("A-1004", "c1", "Filter pack", 15.00, "2026-03-01", 0),
    ("A-1005", "c1", "Milk frother", 35.00, None, 0),
    ("B-2001", "c2", "Coffee grinder", 90.00, "2026-06-13", 0),
]


class Store:
    def __init__(self, path: str | Path):
        self.path = str(path)
        with closing(self._connect()) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS orders (order_id TEXT PRIMARY KEY, customer_id TEXT,"
                " item TEXT, amount REAL, delivered_on TEXT, final_sale INTEGER)"
            )
            # One refund per order, enforced by the database rather than by good intentions.
            db.execute(
                "CREATE TABLE IF NOT EXISTS refunds (order_id TEXT PRIMARY KEY, amount REAL,"
                " approved_by TEXT)"
            )
            db.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?)", SEED)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def order_for(self, customer_id: str, order_id: str) -> dict | None:
        """Look up an order. Filtering by customer HERE is the access control."""
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT * FROM orders WHERE order_id = ? AND customer_id = ?", (order_id, customer_id)
            ).fetchone()
        return dict(row) if row else None

    def refunded(self, order_id: str) -> bool:
        with closing(self._connect()) as db:
            return bool(db.execute("SELECT 1 FROM refunds WHERE order_id = ?", (order_id,)).fetchone())

    def refund(self, order_id: str, amount: float, approved_by: str) -> bool:
        """Idempotent: returns False if this order was already refunded."""
        with closing(self._connect()) as db, db:
            cur = db.execute(
                "INSERT OR IGNORE INTO refunds VALUES (?,?,?)", (order_id, amount, approved_by)
            )
            return cur.rowcount == 1


def refund_block_reason(order: dict, today: date, window_days: int = 30) -> str | None:
    """The returns policy as code: testable, explainable, identical every time."""
    if order["delivered_on"] is None:
        return "it has not been delivered yet"
    if order["final_sale"]:
        return "it was a final-sale item"
    if (today - date.fromisoformat(order["delivered_on"])).days > window_days:
        return f"it was delivered more than {window_days} days ago"
    return None
