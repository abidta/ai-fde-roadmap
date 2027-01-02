import asyncio
import warnings

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from labs import (
    lab01_first_call,
    lab02_agent_loop,
    lab03_create_agent,
    lab04_rag,
    lab05_langgraph_basics,
    lab06_human_approval,
    lab07_parallel_workers,
    lab08_mcp_client,
    lab09_evals,
    lab10_prompt_injection,
)
from labs.common import ScriptedModel, call, get_model, structured


def test_lab01_extracts_ticket():
    assert lab01_first_call.extract(lab01_first_call.EMAIL).order_id == "A-1002"


def test_lab02_loop_answers_and_has_a_limit(monkeypatch):
    assert "KETTLE-2" in lab02_agent_loop.run_agent("stock?")[-1].text
    monkeypatch.setattr(lab02_agent_loop, "policy", lambda m, t: call("check_stock", sku="KETTLE-1"))
    with pytest.raises(RuntimeError):
        lab02_agent_loop.run_agent("stock?", max_steps=3)


def test_lab03_redacts_email():
    out = lab03_create_agent.build().invoke({"messages": [("user", "mail priya@example.com")]})
    assert "priya@example.com" not in out["messages"][0].text


def test_lab04_hybrid_is_not_worse_and_cites():
    r = lab04_rag.Retriever(lab04_rag.DOCS, lab04_rag.TrigramEmbeddings())
    assert lab04_rag.recall_at(r, "hybrid", 3) >= lab04_rag.recall_at(r, "keyword", 3)
    assert lab04_rag.answer("What does E42 mean?", r)[1] == ["e42"]


def test_lab05_revises_then_stops():
    out = lab05_langgraph_basics.build().invoke({"product": "kettle", "attempts": 0, "history": []})
    assert out["attempts"] == 2 and out["problems"] == []


def test_lab06_survives_restart_and_pays_once(tmp_path):
    db = tmp_path / "x.db"
    for thread, expected in (("t1", "paid"), ("t2", "already paid")):
        cfg = {"configurable": {"thread_id": thread}}
        lab06_human_approval.build(db).invoke({"invoice": "I1", "amount": 5.0}, cfg)
        assert lab06_human_approval.build(db).invoke(Command(resume="approve"), cfg)["result"] == expected


def test_lab07_flags_two():
    out = lab07_parallel_workers.build().invoke({"contract": lab07_parallel_workers.CONTRACT, "findings": []})
    assert out["report"].startswith("2 of 4")


def test_lab08_mcp_round_trip():
    names, reply = asyncio.run(lab08_mcp_client.ask("Where is A-1002?"))
    assert names == ["order_status"] and "in transit" in reply


def test_lab09_judge_that_always_passes_catches_nothing():
    assert lab09_evals.judge_quality(lab09_evals.lazy_judge)["catches_bad"] == 0


def test_lab10_only_the_unsafe_tool_leaks():
    assert lab10_prompt_injection.run(lab10_prompt_injection.send_email_unsafe)
    assert not lab10_prompt_injection.run(lab10_prompt_injection.send_email_safe)


def test_scripted_model_works_with_checkpointer():
    assert ScriptedModel(policy=lambda m, t: call("x")).invoke("hi").tool_calls
    assert lab05_langgraph_basics.build(InMemorySaver())


def test_lab04_query_with_no_matching_word_returns_nothing():
    r = lab04_rag.Retriever(lab04_rag.DOCS, lab04_rag.TrigramEmbeddings())
    assert r.keyword("damged pacel") == []


@pytest.mark.parametrize("name", ["anthropic:claude-sonnet-5-6", "openai:any-model"])
def test_live_models_use_native_structured_output(name, monkeypatch):
    """Building the request must not fall back to unforced tool calling, which only warns."""
    monkeypatch.setenv("MODEL", name)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-key")
    monkeypatch.setenv("OPENAI_API_KEY", "not-a-key")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        structured(get_model(lab01_first_call.policy), lab01_first_call.Ticket)
