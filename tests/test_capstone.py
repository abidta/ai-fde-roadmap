import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver

from capstone import agent as agent_module
from capstone.api import create_app
from capstone.evals import run as evals
from capstone.store import Store
from labs.common import call

TODAY = date(2026, 6, 20)
CUSTOMER = {"Authorization": "Bearer tok1"}
BOSS = {"Authorization": "Bearer boss"}


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "app.db")


@pytest.fixture
def client(db, monkeypatch):
    monkeypatch.setenv("CUSTOMER_TOKENS", "tok1:c1,tok2:c2")
    monkeypatch.setenv("APPROVER_TOKENS", "boss:dana")
    return TestClient(create_app(db, TODAY))


def ask(client, message, headers=CUSTOMER):
    return client.post("/tickets", json={"message": message}, headers=headers).json()


def test_small_refund_happens_once(client):
    assert ask(client, "refund A-1001")["status"] == "refunded"
    assert ask(client, "refund A-1001")["status"] == "denied"


def test_large_refund_waits_and_survives_restart(client, db):
    ticket = ask(client, "refund A-1002")
    assert ticket["status"] == "waiting_for_approval"
    assert not Store(db).refunded("A-1002")
    restarted = TestClient(create_app(db, TODAY))
    url = f"/tickets/{ticket['ticket_id']}/approval"
    assert restarted.post(url, json={"approved": True}, headers=BOSS).json()["status"] == "refunded"
    assert restarted.post(url, json={"approved": True}, headers=BOSS).status_code == 409


def test_customer_cannot_approve_own_refund(client):
    ticket = ask(client, "refund A-1002")
    url = f"/tickets/{ticket['ticket_id']}/approval"
    assert client.post(url, json={"approved": True}, headers=CUSTOMER).status_code == 401


def test_rejected_refund_moves_no_money(client, db):
    ticket = ask(client, "refund A-1002")
    client.post(f"/tickets/{ticket['ticket_id']}/approval", json={"approved": False}, headers=BOSS)
    assert not Store(db).refunded("A-1002")


def test_no_token_and_other_customers_order(client):
    assert client.post("/tickets", json={"message": "hi"}).status_code == 401
    mine = ask(client, "where is A-9999")["reply"].replace("A-9999", "X")
    theirs = ask(client, "where is B-2001")["reply"].replace("B-2001", "X")
    assert mine == theirs  # no hint that B-2001 exists


def test_concurrent_refunds_pay_once(db):
    store = Store(db)
    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(lambda n: store.refund("A-1001", 45, "x", f"ticket-{n}"), range(20))) == 1


def test_model_outage_escalates(client, monkeypatch):
    def down(*_):
        raise ConnectionError("provider down")

    monkeypatch.setattr(agent_module, "scripted_understanding", down)
    assert ask(client, "refund A-1001")["status"] == "escalated"


def saved_outcome(db, ticket_id):
    saver = SqliteSaver(sqlite3.connect(db, check_same_thread=False))
    graph = agent_module.build_agent(Store(db), TODAY, saver)
    return graph.get_state({"configurable": {"thread_id": ticket_id}}).values["outcome"]


def test_manager_sees_what_they_approve(client):
    ticket = ask(client, "refund A-1002, it leaks")
    assert client.get("/approvals", headers=CUSTOMER).status_code == 401
    assert client.get("/approvals", headers=BOSS).json() == [{
        "ticket_id": ticket["ticket_id"], "order_id": "A-1002", "item": "Espresso machine",
        "amount": 480.0, "message": "refund A-1002, it leaks",
    }]
    client.post(f"/tickets/{ticket['ticket_id']}/approval", json={"approved": False}, headers=BOSS)
    assert client.get("/approvals", headers=BOSS).json() == []


@pytest.mark.parametrize("votes", [(True, True), (True, False)])
def test_simultaneous_decisions_agree_with_the_money(client, db, votes):
    ticket_id = ask(client, "refund A-1002")["ticket_id"]
    barrier = threading.Barrier(len(votes))

    def vote(approved):
        barrier.wait()
        return client.post(f"/tickets/{ticket_id}/approval", json={"approved": approved}, headers=BOSS)

    with ThreadPoolExecutor(len(votes)) as pool:
        replies = list(pool.map(vote, votes))
    paid = Store(db).refunded("A-1002")
    assert saved_outcome(db, ticket_id) == ("refunded" if paid else "denied")
    for reply in replies:
        assert reply.status_code == 409 or reply.json()["status"] == ("refunded" if paid else "denied")


def test_crash_after_paying_still_reports_the_refund(db, monkeypatch):
    store = Store(db, TODAY)
    pay = store.refund

    def pay_then_crash(*args):
        pay(*args)
        raise RuntimeError("power cut")

    graph = agent_module.build_agent(store, TODAY, InMemorySaver())
    config = {"configurable": {"thread_id": "t"}}
    monkeypatch.setattr(store, "refund", pay_then_crash)
    with pytest.raises(RuntimeError):
        graph.invoke({"ticket_id": "t", "customer_id": "c1", "message": "refund A-1001"}, config)
    monkeypatch.setattr(store, "refund", pay)
    assert graph.invoke(None, config)["outcome"] == "refunded"


def test_restart_finishes_a_saved_decision(client, db):
    ticket_id = ask(client, "refund A-1002")["ticket_id"]
    Store(db).record_decision(ticket_id, True, "dana")  # the server dies before acting on it
    create_app(db, TODAY)
    assert Store(db).refunded("A-1002") and saved_outcome(db, ticket_id) == "refunded"


def test_model_failure_is_logged_and_fails_the_evals(client, monkeypatch, caplog, capsys):
    def no_key(*_):
        raise PermissionError("bad key")

    monkeypatch.setattr(agent_module, "scripted_understanding", no_key)
    ask(client, "refund A-1001")
    assert "PermissionError" in caplog.text
    assert evals.main() == 1
    assert "model calls failed 16/16" in capsys.readouterr().out


def test_lowercase_order_id_from_the_model(client, monkeypatch):
    policy = lambda m, t: call("Request", intent="status", order_id=" a-1005 ")
    monkeypatch.setattr(agent_module, "scripted_understanding", policy)
    assert ask(client, "hello")["status"] == "status"


@pytest.mark.parametrize("config", [":c1", "tok:", "tok", ""])
def test_malformed_tokens_let_nobody_in(client, monkeypatch, config):
    monkeypatch.setenv("CUSTOMER_TOKENS", config)
    for headers in ({}, {"Authorization": "Bearer "}, {"Authorization": "Bearer tok"}, {"Authorization": "tok"}):
        assert client.post("/tickets", json={"message": "hi"}, headers=headers).status_code == 401


def test_evals_gate_passes():
    assert evals.main() == 0
