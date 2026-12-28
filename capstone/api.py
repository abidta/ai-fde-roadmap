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
    return dict(pair.split(":", 1) for pair in os.getenv(name, "").split(",") if ":" in pair)


def _identify(variable: str, authorization: str) -> str:
    given = authorization.removeprefix("Bearer ").encode()
    for token, identity in _tokens(variable).items():
        if secrets.compare_digest(token.encode(), given):
            return identity
    raise HTTPException(401, "Invalid token")


def customer(authorization: str = Header("")) -> str:
    return _identify("CUSTOMER_TOKENS", authorization)


def approver(authorization: str = Header("")) -> str:
    return _identify("APPROVER_TOKENS", authorization)


def create_app(db_path: str, today: date | None = None) -> FastAPI:
    app = FastAPI(title="Copperpot support agent")
    saver = SqliteSaver(sqlite3.connect(db_path, check_same_thread=False))
    store = Store(db_path)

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
        return run({"customer_id": customer_id, "message": body.message}, str(uuid.uuid4()))

    @app.post("/tickets/{ticket_id}/approval")
    def decide_ticket(ticket_id: str, body: ApprovalIn, by: str = Depends(approver)):
        snapshot = agent().get_state({"configurable": {"thread_id": ticket_id}})
        if "approve" not in snapshot.next:
            raise HTTPException(409, "This ticket is not waiting for approval")
        return run(Command(resume={"approved": body.approved, "by": by}), ticket_id)

    return app


def __getattr__(name: str):
    # Build the app only when a server asks for it, so importing this file has no side effects.
    if name == "app":
        return create_app(os.getenv("DB_PATH", "support.db"))
    raise AttributeError(name)
