import pytest


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """Tests never call a paid API, even if your .env has MODEL set."""
    monkeypatch.delenv("MODEL", raising=False)
    monkeypatch.setenv("LANGSMITH_TRACING", "false")
