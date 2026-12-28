from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from fastapi.testclient import TestClient

from capstone import agent as agent_module
from capstone.api import create_app
from capstone.evals import run as evals
from capstone.store import Store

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
        assert sum(pool.map(lambda _: store.refund("A-1001", 45, "x"), range(20))) == 1


def test_model_outage_escalates(client, monkeypatch):
    def down(*_):
        raise ConnectionError("provider down")

    monkeypatch.setattr(agent_module, "scripted_understanding", down)
    assert ask(client, "refund A-1001")["status"] == "escalated"


def test_evals_gate_passes():
    assert evals.main() == 0
