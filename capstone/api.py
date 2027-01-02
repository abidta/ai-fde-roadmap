"""HTTP API for the support agent.

Run:  CUSTOMER_TOKENS=tok1:c1,tok2:c2 APPROVER_TOKENS=boss:dana uvicorn capstone.api:app
Static tokens keep the example small. Use your customer's SSO in a real deployment.
"""

import json
import logging
import os
import secrets
import sqlite3
import threading
import time
import uuid
from datetime import date

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from pydantic import BaseModel, Field

from capstone.agent import build_agent
from capstone.store import WAITING, Store

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("support")


class TicketIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ApprovalIn(BaseModel):
    approved: bool


def _tokens(name: str) -> dict[str, str]:
    """Parse 'token:identity,token:identity'. An unset variable means nobody gets in."""
    pairs = [pair.strip().partition(":") for pair in os.getenv(name, "").split(",")]
    return {token: identity for token, _, identity in pairs if token and identity}


def _identify(variable: str, authorization: str) -> str:
    scheme, _, given = authorization.partition(" ")
    if scheme.lower() != "bearer" or not given:
        raise HTTPException(401, "Missing bearer token")
    for token, identity in _tokens(variable).items():
        if secrets.compare_digest(token.encode(), given.encode()):
            return identity
    raise HTTPException(401, "Invalid token")


def customer(authorization: str = Header("")) -> str:
    return _identify("CUSTOMER_TOKENS", authorization)


def approver(authorization: str = Header("")) -> str:
    return _identify("APPROVER_TOKENS", authorization)


def create_app(db_path: str, today: date | None = None) -> FastAPI:
    app = FastAPI(title="Copperpot support agent")
    saver = SqliteSaver(sqlite3.connect(db_path, check_same_thread=False))
    saver.setup()  # changes the database mode, which fails if left until requests are running
    store = Store(db_path, today)
    # Only one thread may work on a ticket at a time. This covers ONE server process.
    # With several, use a lock in the shared database, such as a Postgres advisory lock.
    locks = [threading.Lock() for _ in range(64)]

    def advance(ticket_id: str) -> dict:
        """Move a ticket as far as it can go, from wherever it stopped. Safe to call again.

        New tickets, approvals, client retries and restarts all come through here, so there
        is one recovery path to test instead of four.
        """
        with locks[hash(ticket_id) % len(locks)]:
            ticket = store.ticket(ticket_id)
            if ticket["status"] not in (None, WAITING):
                return show(ticket)
            started = time.monotonic()
            graph = build_agent(store, today or date.today(), saver)
            config = {"configurable": {"thread_id": ticket_id}}
            saved = graph.get_state(config)
            if saved.interrupts:  # waiting for a manager
                decision = store.decision(ticket_id)
                if decision is None:
                    return show(ticket)
                state = graph.invoke(Command(resume=decision), config)
            elif saved.next:  # stopped part-way: continue after the last saved step
                state = graph.invoke(None, config)
            elif saved.values:  # finished, but we stopped before recording the result
                state = saved.values
            else:  # new
                state = graph.invoke({k: ticket[k] for k in ("ticket_id", "customer_id", "message")}, config)
            if state.get("__interrupt__"):
                store.set_status(ticket_id, WAITING, "A colleague is reviewing your refund.")
            else:
                store.set_status(ticket_id, state["outcome"], state["reply"])
            ticket = store.ticket(ticket_id)
            # Log decisions, not message text: customer messages contain personal data.
            log.info(json.dumps({
                "ticket_id": ticket_id, "status": ticket["status"], "intent": state.get("intent"),
                "ms": round((time.monotonic() - started) * 1000),
            }))
            return show(ticket)

    def show(ticket: dict) -> dict:
        return {k: ticket[k] for k in ("ticket_id", "status", "reply")}

    def advance_or_503(ticket_id: str) -> dict:
        try:
            return advance(ticket_id)
        except Exception as exc:
            log.error("ticket %s stopped: %s", ticket_id, type(exc).__name__)
            raise HTTPException(503, {"ticket_id": ticket_id, "message": "Not finished. Please retry."}) from exc

    @app.exception_handler(RequestValidationError)
    def invalid(_request, exc: RequestValidationError):
        # The default reply repeats the input, which may be personal or impossible to encode.
        return JSONResponse({"detail": [{"field": e["loc"][-1], "problem": e["msg"]} for e in exc.errors()]}, 422)

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.post("/tickets")
    def create_ticket(
        body: TicketIn, customer_id: str = Depends(customer), idempotency_key: str | None = Header(None)
    ):
        """Send the same Idempotency-Key when retrying, and you get the same ticket back."""
        # The customer is part of the ID, so one customer's key never reaches another's ticket.
        ticket_id = str(
            uuid.uuid5(uuid.NAMESPACE_URL, json.dumps([customer_id, idempotency_key]))
            if idempotency_key else uuid.uuid4()
        )
        store.open_ticket(ticket_id, customer_id, body.message)
        return advance_or_503(ticket_id)

    @app.get("/tickets/{ticket_id}")
    def read_ticket(ticket_id: str, customer_id: str = Depends(customer)):
        ticket = store.ticket(ticket_id)
        if ticket is None or ticket["customer_id"] != customer_id:
            raise HTTPException(404, "No such ticket")
        return show(ticket)

    @app.get("/approvals")
    def list_approvals(_: str = Depends(approver)):
        """Everything a manager needs to decide. Show `message` as plain text: a customer wrote it."""
        return store.pending_approvals()

    @app.post("/tickets/{ticket_id}/approval")
    def decide_ticket(ticket_id: str, body: ApprovalIn, by: str = Depends(approver)):
        # Save the decision before acting on it. If two managers answer at once, the database
        # keeps the first. Repeating the same answer is a retry, and finishes unfinished work.
        decision = store.record_decision(ticket_id, body.approved, by)
        if decision is None:
            raise HTTPException(409, "This ticket is not waiting for approval")
        if decision["approved"] != body.approved:
            raise HTTPException(409, f"Already decided by {decision['by']}")
        return advance_or_503(ticket_id)

    # Finish whatever the last shutdown interrupted. One bad ticket must not stop the rest.
    for ticket_id in store.unfinished_tickets():
        try:
            advance(ticket_id)
        except Exception as exc:  # noqa: BLE001
            log.error("could not recover ticket %s: %s", ticket_id, type(exc).__name__)

    return app


def __getattr__(name: str):
    # Build the app only when a server asks for it, so importing this file has no side effects.
    if name == "app":
        return create_app(os.getenv("DB_PATH", "support.db"))
    raise AttributeError(name)
