"""Example 5 - Keep working when the model provider does not.

Retry short problems, switch model for long ones, stop runaway cost, and tell the truth
when nothing works.
Walkthrough: docs/13-worked-examples.md. Run: python -m examples.provider_outage
"""

from langchain.agents import create_agent
from langchain.agents.middleware import (
    AgentMiddleware,
    ModelCallLimitMiddleware,
    ModelFallbackMiddleware,
    ModelRetryMiddleware,
)
from langchain.agents.middleware.model_call_limit import ModelCallLimitExceededError
from langchain_core.messages import AIMessage

from labs.common import ScriptedModel, banner, call

SORRY = "Our assistant is unavailable. Your message is saved and a person will reply."
FOR_A_PERSON: list[str] = []  # a durable queue in production


class ProviderDown(Exception):
    """Stands in for a provider's 503 or timeout."""


class CallLog(AgentMiddleware):
    """Placed last, so it sits closest to the model and sees every attempt, retries included."""

    def __init__(self):
        super().__init__()
        self.calls: list[str] = []

    def wrap_model_call(self, request, handler):
        try:
            response = handler(request)
        except ProviderDown:
            self.calls.append(f"{request.model.name}: failed")
            raise
        self.calls.append(f"{request.model.name}: ok")
        return response


def fake_provider(name: str, failures: int) -> ScriptedModel:
    """A model that fails a given number of times, then recovers."""
    left = [failures]

    def policy(messages, tools):
        if left[0] > 0:
            left[0] -= 1
            raise ProviderDown(name)
        return AIMessage(f"Your order ships tomorrow. (from {name})")

    return ScriptedModel(policy=policy, name=name)


def confused_model() -> ScriptedModel:
    """A model that looks up the same order for ever."""
    return ScriptedModel(policy=lambda messages, tools: call("track_order", order_id="A-1"), name="confused")


def track_order(order_id: str) -> str:
    """Look up one order."""
    return f"{order_id}: packed"


def reply(question: str, primary: ScriptedModel, backup: ScriptedModel) -> tuple[str, list[str]]:
    log = CallLog()
    agent = create_agent(
        primary,
        [track_order],
        middleware=[
            # Counts turns of the agent loop, not attempts: retries and the backup are extra.
            # The default, exit_behavior="end", would show customers a technical message.
            ModelCallLimitMiddleware(run_limit=5, exit_behavior="error"),
            # Order matters: the first is outermost. Each model gets its own retries,
            # and we change model only when those are used up.
            ModelFallbackMiddleware(backup),
            ModelRetryMiddleware(max_retries=2, retry_on=(ProviderDown,), on_failure="error",
                                 initial_delay=0.01, jitter=False),
            log,
        ],
    )
    try:
        result = agent.invoke({"messages": [("user", question)]})
    except (ProviderDown, ModelCallLimitExceededError):
        # Save first, then promise. The apology must be true.
        FOR_A_PERSON.append(question)
        return SORRY, log.calls
    return result["messages"][-1].text, log.calls


def main():
    banner("Example 5: provider outage")
    scenarios = [
        ("Brief glitch", fake_provider("primary", 1), fake_provider("backup", 0)),
        ("Primary down", fake_provider("primary", 99), fake_provider("backup", 0)),
        ("Everything down", fake_provider("primary", 99), fake_provider("backup", 99)),
        ("Stuck in a loop", confused_model(), fake_provider("backup", 0)),
    ]
    for title, primary, backup in scenarios:
        text, calls = reply("Where is my order?", primary, backup)
        print(f"\n{title}\n   calls: {calls}\n   customer sees: {text}")
    print("\nWaiting for a person:", FOR_A_PERSON)


if __name__ == "__main__":
    main()
