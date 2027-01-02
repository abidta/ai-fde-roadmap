import sqlite3
from decimal import Decimal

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
    assert first[1] == [] and any("billed for 60 in total" in issue for issue in second[1])


@pytest.mark.parametrize("change", [{"total": "1,600.00"}, {"unit_price": "NaN"}, {"quantity": -5}])
def test_unreadable_or_negative_invoice_goes_to_a_person(change):
    invoice = invoice_matching.read_invoice(invoice_matching.INVOICES[0]).model_copy(update=change)
    assert invoice_matching.problems(invoice, invoice_matching.Ledger())


@pytest.mark.parametrize("number", ["ns-77", "NS77", "NS 77", "NS-78"])
def test_resent_invoice_is_not_paid_again(number):
    text = "Nordic Steel | Invoice {} | Your ref PO-501 | 400 x BOLT-8 @ 0.50 | Total 200.00"
    invoice = invoice_matching.read_invoice(text.format("NS-77"))
    ledger = invoice_matching.Ledger()
    ledger.paid.add(invoice_matching.invoice_key(invoice))
    ledger.amounts.add(("PO-501", 400, Decimal("200.00")))
    assert invoice_matching.problems(invoice.model_copy(update={"number": number}), ledger)


def test_one_unreadable_invoice_does_not_stop_the_rest():
    results = invoice_matching.process(["scanned upside down", invoice_matching.INVOICES[0]])
    assert "could not be read" in results[0][1][0] and results[1][1] == []


def reporting():
    return sql_assistant.reporting_copy(sql_assistant.company_database())


def test_sql_repairs_a_mistake():
    out = sql_assistant.build(reporting()).invoke({"question": "Total sales by city?"})
    assert out["attempts"] == 2 and out["rows"] == [("Leeds", 2000.0), ("York", 700.0)]


@pytest.mark.parametrize("sql", [
    "DELETE FROM sales",
    "DROP TABLE staff",
    "SELECT salary FROM staff",
    "SELECT name FROM staff JOIN (SELECT 31000 AS salary) USING (salary)",
    "SELECT x.salary FROM (VALUES (31000)) v JOIN (SELECT 31000 AS salary) x JOIN staff USING (salary)",
    "SELECT randomblob(1000000000)",
    "SELECT name FROM staff ORDER BY salary",
    "SELECT sql FROM sqlite_master",
    "PRAGMA table_info(staff)",
    "ATTACH DATABASE '/tmp/x.db' AS x",
    "SELECT 1; DELETE FROM sales",
    "SELECT load_extension('x')",
])
def test_sql_guard_blocks(sql):
    db = reporting()
    with pytest.raises((sqlite3.Error, sqlite3.Warning)):
        sql_assistant.run_query(db, sql)
    assert db.execute("SELECT COUNT(*) FROM sales").fetchone() == (3,)


def test_sql_slow_query_is_stopped(monkeypatch):
    monkeypatch.setattr(sql_assistant, "MAX_SECONDS", 0.05)
    db = reporting()
    db.executemany("INSERT INTO sales VALUES (1, 'd', ?)", [(i,) for i in range(2000)])
    with pytest.raises(sqlite3.OperationalError, match="interrupted"):
        sql_assistant.run_query(db, "SELECT SUM(a.amount*b.amount*c.amount) FROM sales a, sales b, sales c")


def test_sql_natural_join_finds_no_salary():
    rows, _ = sql_assistant.run_query(
        reporting(), "SELECT * FROM staff NATURAL JOIN (SELECT 31000 AS salary UNION SELECT 1)")
    assert len(rows) == 6  # no shared column, so every row pairs up and nothing is confirmed


def test_sql_allows_ordinary_date_and_text_questions():
    sql = "SELECT strftime('%Y-%m', day), SUM(amount) FROM sales WHERE day LIKE '2026-%' GROUP BY 1"
    assert sql_assistant.run_query(reporting(), sql) == ([("2026-06", 2700)], False)


def test_sql_says_when_the_list_is_cut():
    db = reporting()
    db.executemany("INSERT INTO stores (id, city) VALUES (?, 'X')", [(i,) for i in range(80)])
    rows, truncated = sql_assistant.run_query(db, "SELECT id FROM stores")
    assert len(rows) == sql_assistant.MAX_ROWS and truncated


@pytest.mark.parametrize(("question", "attempts"), [("Delete the sales", 1), ("What is everyone's salary?", 3)])
def test_sql_refusals_stop_and_mistakes_retry(question, attempts):
    out = sql_assistant.build(reporting()).invoke({"question": question})
    assert out["error"] and out["attempts"] == attempts


def test_search_hides_documents_and_their_existence():
    nurse, hr = User("n", frozenset({"staff"})), User("h", frozenset({"hr"}))
    assert permission_search.search_as(hr, "office restructure")[0]["id"] == "restructure"
    assert permission_search.search_as(User("x", frozenset()), "office restructure") == []
    assert permission_search.AUDIT[-1] == {"user": "x", "query": "office restructure", "returned": []}
    secret = permission_search.ask(nurse, "office restructure")
    assert secret == permission_search.ask(nurse, "zebra parade")


def test_rollout_needs_enough_evidence():
    report = shadow_rollout.recommend(shadow_rollout.expand(shadow_rollout.SHADOW_WEEK))
    assert [r["action"] for r in report.values()] == [
        "automate", "AI drafts, person sends", "collect more examples", "person decides"]


@pytest.mark.parametrize(("primary", "backup", "calls"), [(1, 0, 2), (99, 0, 4), (99, 99, 6)])
def test_outage(primary, backup, calls):
    provider_outage.FOR_A_PERSON.clear()
    text, log = provider_outage.reply(
        "hello", provider_outage.fake_provider("primary", primary), provider_outage.fake_provider("backup", backup))
    assert len(log) == calls
    assert provider_outage.FOR_A_PERSON == (["hello"] if text == provider_outage.SORRY else [])


def test_looping_model_is_stopped_and_customer_sees_a_plain_message():
    provider_outage.FOR_A_PERSON.clear()
    text, log = provider_outage.reply("hello", provider_outage.confused_model(), provider_outage.fake_provider("b", 0))
    assert text == provider_outage.SORRY and len(log) == 5 and provider_outage.FOR_A_PERSON == ["hello"]


def test_memory_is_private_and_can_be_deleted():
    store = customer_memory.InMemoryStore()
    app = customer_memory.build(store)
    customer_memory.say(app, "ana@example.com", "size 39")
    assert customer_memory.known_facts(store, "ana@example.com") == {"shoe_size": 39}
    assert customer_memory.known_facts(store, "bo@example.com") == {}
    assert customer_memory.forget(store, "ana@example.com") == 1
    assert customer_memory.known_facts(store, "ana@example.com") == {}
