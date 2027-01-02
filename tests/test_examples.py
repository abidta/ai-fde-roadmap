import sqlite3

import pytest

from examples import (
    customer_memory,
    invoice_matching,
    permission_search,
    provider_outage,
    shadow_rollout,
    sql_assistant,
)
from examples.permission_search import User


def test_invoices_pay_only_clean_ones():
    results = invoice_matching.process(invoice_matching.INVOICES)
    assert [number for number, issues in results if not issues] == ["NS-77", "HP-13"]


def test_invoices_cannot_exceed_delivery_in_pieces():
    half = "Hale Paints | Invoice {} | Your ref PO-502 | 30 x RED-5L @ 32.00 | Total 960.00"
    first, second = invoice_matching.process([half.format("A"), half.format("B")])
    assert first[1] == [] and "billed for 60 in total" in second[1][0]


@pytest.mark.parametrize("change", [{"total": "1,600.00"}, {"unit_price": "NaN"}, {"quantity": -5}])
def test_unreadable_or_negative_invoice_goes_to_a_person(change):
    invoice = invoice_matching.read_invoice(invoice_matching.INVOICES[0]).model_copy(update=change)
    assert invoice_matching.problems(invoice, invoice_matching.Ledger())


def test_sql_repairs_a_mistake():
    out = sql_assistant.build(sql_assistant.demo_database()).invoke({"question": "Total sales by city?"})
    assert out["attempts"] == 2 and out["rows"] == [("Leeds", 2000.0), ("York", 700.0)]


@pytest.mark.parametrize("sql", [
    "DELETE FROM sales",
    "DROP TABLE staff",
    "SELECT salary FROM staff",
    "SELECT * FROM staff",
    "SELECT name FROM staff ORDER BY salary",
    "SELECT sql FROM sqlite_master",
    "PRAGMA table_info(staff)",
    "ATTACH DATABASE '/tmp/x.db' AS x",
    "SELECT 1; DELETE FROM sales",
    "SELECT load_extension('x')",
])
def test_sql_guard_blocks(sql):
    db = sql_assistant.demo_database()
    with pytest.raises((sqlite3.Error, sqlite3.Warning)):
        sql_assistant.run_query(db, sql)
    assert db.execute("SELECT COUNT(*) FROM sales").fetchone() == (3,)


def test_sql_slow_query_is_stopped(monkeypatch):
    monkeypatch.setattr(sql_assistant, "MAX_SECONDS", 0.05)
    db = sql_assistant.demo_database()
    db.executemany("INSERT INTO sales VALUES (1, 'd', ?)", [(i,) for i in range(2000)])
    with pytest.raises(sqlite3.OperationalError, match="interrupted"):
        sql_assistant.run_query(db, "SELECT SUM(a.amount*b.amount*c.amount) FROM sales a, sales b, sales c")


def test_search_hides_documents_and_their_existence():
    nurse, hr = User("n", frozenset({"staff"})), User("h", frozenset({"hr"}))
    assert permission_search.search_as(hr, "office restructure")[0]["id"] == "restructure"
    assert permission_search.search_as(User("x", frozenset()), "office restructure") == []
    secret = permission_search.ask(nurse, "office restructure")
    assert secret == permission_search.ask(nurse, "zebra parade")


def test_rollout_needs_enough_evidence():
    report = shadow_rollout.recommend(shadow_rollout.expand(shadow_rollout.SHADOW_WEEK))
    assert [r["action"] for r in report.values()] == [
        "automate", "AI drafts, person sends", "collect more examples", "person decides"]


@pytest.mark.parametrize(("primary", "backup", "calls"), [(1, 0, 2), (99, 0, 4), (99, 99, 6)])
def test_outage(primary, backup, calls):
    provider_outage.FOR_A_PERSON.clear()
    text, log = provider_outage.reply("hello", primary, backup)
    assert len(log) == calls
    assert provider_outage.FOR_A_PERSON == (["hello"] if text == provider_outage.SORRY else [])


def test_memory_is_private_and_can_be_deleted():
    store = customer_memory.InMemoryStore()
    app = customer_memory.build(store)
    customer_memory.say(app, "ana", "size 39")
    assert customer_memory.known_facts(store, "ana") == {"shoe_size": 39}
    assert customer_memory.known_facts(store, "bo") == {}
    assert customer_memory.forget(store, "ana") == 1
    assert customer_memory.known_facts(store, "ana") == {}
