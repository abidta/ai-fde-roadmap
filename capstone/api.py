"""HTTP API for the support agent.

Run:  CUSTOMER_TOKENS=tok1:c1,tok2:c2 APPROVER_TOKENS=boss:dana uvicorn capstone.api:app
Static tokens keep the example small. Use your customer's SSO in a real deployment.
"""

import json
import logging
import os
import secrets
import sqlite3
import time
import uuid
from datetime import date

from fastapi import Depends, FastAPI, Header, HTTPException
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from pydantic import BaseModel, Field

from capstone.agent import build_agent
from capstone.store import Store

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
    store = Store(db_path, today)

    def agent():
        return build_agent(store, today or date.today(), saver)

    def run(payload, ticket_id: str) -> dict:
        started = time.monotonic()
        state = agent().invoke(payload, {"configurable": {"thread_id": ticket_id}})
        waiting = bool(state.get("__interrupt__"))
        result = {
            "ticket_id": ticket_id,
            "status": "waiting_for_approval" if waiting else state["outcome"],
            "reply": "A colleague is reviewing your refund." if waiting else state["reply"],
        }
        # Log decisions, not message text: customer messages contain personal data.
        log.info(json.dumps({
            "ticket_id": ticket_id, "status": result["status"], "intent": state.get("intent"),
            "ms": round((time.monotonic() - started) * 1000),
        }))
        return result

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.post("/tickets")
    def create_ticket(body: TicketIn, customer_id: str = Depends(customer)):
        ticket_id = str(uuid.uuid4())
        return run({"ticket_id": ticket_id, "customer_id": customer_id, "message": body.message}, ticket_id)

    @app.get("/approvals")
    def list_approvals(_: str = Depends(approver)):
        """Everything a manager needs to decide. Show `message` as plain text: a customer wrote it."""
        return store.pending_approvals()

    @app.post("/tickets/{ticket_id}/approval")
    def decide_ticket(ticket_id: str, body: ApprovalIn, by: str = Depends(approver)):
        snapshot = agent().get_state({"configurable": {"thread_id": ticket_id}})
        if "approve" not in snapshot.next:
            raise HTTPException(409, "This ticket is not waiting for approval")
        # Save the decision before acting on it. If two managers answer at once, the database
        # keeps the first, and the graph is only ever resumed with that one.
        decision = store.record_decision(ticket_id, body.approved, by)
        if bool(decision["approved"]) != body.approved:
            raise HTTPException(409, f"Already decided by {decision['decided_by']}")
        return carry_out(decision)

    def carry_out(decision: dict) -> dict:
        ticket_id = decision["ticket_id"]
        waiting = agent().get_state({"configurable": {"thread_id": ticket_id}}).next
        resume = Command(resume={"approved": bool(decision["approved"]), "by": decision["decided_by"]})
        # None means "continue from the last saved step", for a crash after the approval step.
        result = run(resume if "approve" in waiting else None, ticket_id)
        store.complete_approval(ticket_id)
        return result

    # Finish any decision that was saved but not carried out before the last shutdown.
    for decision in store.unfinished_decisions():
        carry_out(decision)

    return app


def __getattr__(name: str):
    # Build the app only when a server asks for it, so importing this file has no side effects.
    if name == "app":
        return create_app(os.getenv("DB_PATH", "support.db"))
    raise AttributeError(name)
