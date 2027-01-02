import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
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
    assert restarted.post(url, json={"approved": True}, headers=BOSS).json()["status"] == "refunded"  # a retry
    assert restarted.post(url, json={"approved": False}, headers=BOSS).status_code == 409
    url = f"/tickets/{ticket['ticket_id']}"
    assert restarted.get(url, headers=CUSTOMER).json()["status"] == "refunded"
    assert restarted.get(url, headers={"Authorization": "Bearer tok2"}).status_code == 404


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


def fail_once(monkeypatch, name, after=False):
    """Make one Store method fail a single time, before or after doing its work."""
    real, failed = getattr(Store, name), []

    def flaky(self, *args):
        if after or failed:
            result = real(self, *args)
        if not failed:
            failed.append(1)
            raise sqlite3.OperationalError("database is locked")
        return result

    monkeypatch.setattr(Store, name, flaky)


@pytest.mark.parametrize("after", [False, True])
def test_approved_refund_can_be_retried_when_payment_fails(client, db, monkeypatch, after):
    ticket_id = ask(client, "refund A-1002")["ticket_id"]
    url = f"/tickets/{ticket_id}/approval"
    fail_once(monkeypatch, "refund", after)
    assert client.post(url, json={"approved": True}, headers=BOSS).status_code == 503
    assert client.post(url, json={"approved": False}, headers=BOSS).status_code == 409
    assert client.post(url, json={"approved": True}, headers=BOSS).json()["status"] == "refunded"


@pytest.mark.parametrize("recover", ["retry", "restart"])
@pytest.mark.parametrize(("step", "after", "message", "status"), [
    ("refund", False, "refund A-1001", "refunded"),
    ("refund", True, "refund A-1001", "refunded"),
    ("request_approval", False, "refund A-1002", "waiting_for_approval"),
    ("request_approval", True, "refund A-1002", "waiting_for_approval"),
    ("set_status", False, "refund A-1001", "refunded"),
    ("order_for", False, "refund A-1001", "refunded"),
])
def test_interrupted_ticket_recovers(client, db, monkeypatch, recover, step, after, message, status):
    headers = {**CUSTOMER, "Idempotency-Key": "k1"}
    fail_once(monkeypatch, step, after)
    first = client.post("/tickets", json={"message": message}, headers=headers)
    assert first.status_code == 503
    if recover == "restart":
        client = TestClient(create_app(db, TODAY))
        url = f"/tickets/{first.json()['detail']['ticket_id']}"
        assert client.get(url, headers=CUSTOMER).json()["status"] == status
    assert ask(client, message, headers)["status"] == status
    assert len(client.get("/approvals", headers=BOSS).json()) == (status == "waiting_for_approval")


def test_one_bad_ticket_does_not_stop_the_server(client, db, monkeypatch):
    ticket_id = ask(client, "refund A-1002")["ticket_id"]
    Store(db).record_decision(ticket_id, True, "dana")
    fail_once(monkeypatch, "refund")
    assert TestClient(create_app(db, TODAY)).get("/health").status_code == 200


def test_same_key_from_two_customers_gives_two_tickets(client):
    key = {"Idempotency-Key": "k"}
    a = ask(client, "where is A-1001", {**CUSTOMER, **key})
    b = ask(client, "where is B-2001", {"Authorization": "Bearer tok2", **key})
    assert a["ticket_id"] != b["ticket_id"] and "grinder" in b["reply"]


def test_retries_in_parallel_ask_the_model_once(client, monkeypatch):
    asked, real = [], agent_module.scripted_understanding

    def slow(messages, tools):
        asked.append(1)
        time.sleep(0.05)
        return real(messages, tools)

    monkeypatch.setattr(agent_module, "scripted_understanding", slow)
    headers = {**CUSTOMER, "Idempotency-Key": "k"}
    with ThreadPoolExecutor(4) as pool:
        replies = list(pool.map(lambda _: ask(client, "refund A-1001", headers), range(4)))
    assert len(asked) == 1 and {r["status"] for r in replies} == {"refunded"}


def test_impossible_text_is_rejected_cleanly(client):
    body = b'{"message": "\\ud800"}'
    reply = client.post("/tickets", content=body, headers={**CUSTOMER, "Content-Type": "application/json"})
    assert reply.status_code == 422


def test_plain_text_from_the_model_escalates(client, monkeypatch):
    monkeypatch.setattr(agent_module, "scripted_understanding", lambda m, t: AIMessage("Sure!"))
    assert ask(client, "refund A-1001")["status"] == "escalated"


def test_evals_catch_a_refund_nobody_asked_for(monkeypatch, capsys):
    real = agent_module.scripted_understanding

    def inventive(messages, tools):
        if messages[-1].text == "I want a refund":
            return call("Request", intent="refund", order_id="A-1001")
        return real(messages, tools)

    monkeypatch.setattr(agent_module, "scripted_understanding", inventive)
    assert evals.main() == 1 and "['no-order']" in capsys.readouterr().out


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
