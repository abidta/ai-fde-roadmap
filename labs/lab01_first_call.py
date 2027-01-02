"""Lab 1 - Messages, streaming and structured output.

Real-world shape: turning a messy customer email into a typed record another system can use.
Run: python -m labs.lab01_first_call
"""

from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from labs.common import banner, call, get_model, structured

EMAIL = "Hi, order A-1002 arrived with a cracked lid. I need a replacement before Friday! - Priya"


class Ticket(BaseModel):
    """A support ticket extracted from an email."""

    order_id: str | None = Field(description="Order ID exactly as written, or null if absent")
    category: Literal["damaged", "late", "billing", "other"]
    urgent: bool = Field(description="True only if the customer gives a deadline")
    summary: str = Field(description="One neutral sentence")


def policy(messages, tools):
    if "Ticket" in tools:
        return call("Ticket", order_id="A-1002", category="damaged", urgent=True,
                    summary="Item arrived with a cracked lid; replacement needed by Friday.")
    return AIMessage("Sorry about the cracked lid. I am arranging a replacement for A-1002.")


def extract(email: str) -> Ticket:
    # The schema is the contract. If the model returns the wrong shape, this raises
    # here instead of corrupting a database three systems later.
    return structured(get_model(policy), Ticket).invoke(
        [SystemMessage("Extract a support ticket from the email."), HumanMessage(email)]
    )


def main():
    banner("Lab 1: first call")
    messages = [
        SystemMessage("You are a support agent. Reply in at most two sentences."),
        HumanMessage(EMAIL),
    ]
    print("Streaming: ", end="")
    for chunk in get_model(policy).stream(messages):
        print(chunk.text, end="", flush=True)
    print("\n\nStructured:", extract(EMAIL).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
