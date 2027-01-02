"""Example 6 - Remember customers between conversations, and forget them on request.

Checkpoints remember one conversation. A store remembers facts across conversations.
Walkthrough: docs/13-worked-examples.md. Run: python -m examples.customer_memory
"""

import hashlib
import re
from dataclasses import dataclass
from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from pydantic import BaseModel

from labs.common import banner, call, get_model, structured


@dataclass(frozen=True)
class Login:
    customer_id: str  # from the session, so one customer can never open another's memory


class Facts(BaseModel):
    """Lasting preferences the customer stated about themselves. Use null if not stated."""

    # A fixed list of harmless fields. Free-text memory ends up holding health details,
    # card numbers and injected instructions.
    shoe_size: int | None = None
    contact_by: Literal["email", "phone"] | None = None


def policy(messages, tools):
    text = messages[-1].text
    if "Facts" in tools:
        size = re.search(r"size (\d+)", text)
        contact = re.search(r"by (email|phone)", text)
        return call("Facts", shoe_size=int(size.group(1)) if size else None,
                    contact_by=contact.group(1) if contact else None)
    return AIMessage(f"Happy to help. What I know about you: {messages[0].text.split('Known: ')[1]}")


def namespace(customer_id: str) -> tuple[str, str]:
    """Where one customer's facts live. Hashed, because names may not contain a full stop,
    and because an email address should not be spread through your storage keys."""
    return hashlib.sha256(customer_id.encode()).hexdigest(), "facts"


def remember(state: MessagesState, runtime: Runtime[Login]) -> dict:
    facts = structured(get_model(policy), Facts).invoke([
        SystemMessage("Extract preferences."), HumanMessage(state["messages"][-1].text)])
    for key, value in facts.model_dump(exclude_none=True).items():
        runtime.store.put(namespace(runtime.context.customer_id), key, {"value": value})
    return {}


def known_facts(store: BaseStore, customer_id: str) -> dict:
    return {item.key: item.value["value"] for item in store.search(namespace(customer_id), limit=100)}


def respond(state: MessagesState, runtime: Runtime[Login]) -> dict:
    known = known_facts(runtime.store, runtime.context.customer_id)
    reply = get_model(policy).invoke([SystemMessage(f"You work in a shoe shop. Known: {known}"), *state["messages"]])
    return {"messages": [reply]}


def forget(store: BaseStore, customer_id: str) -> int:
    """Handle a deletion request. Traces, checkpoints and backups need the same treatment."""
    keys = list(known_facts(store, customer_id))
    for key in keys:
        store.delete(namespace(customer_id), key)
    return len(keys)


def build(store: BaseStore):
    g = StateGraph(MessagesState, context_schema=Login)
    g.add_node("remember", remember)
    g.add_node("respond", respond)
    g.add_edge(START, "remember")
    g.add_edge("remember", "respond")
    g.add_edge("respond", END)
    return g.compile(store=store)


def say(app, customer_id: str, text: str) -> str:
    return app.invoke({"messages": [("user", text)]}, context=Login(customer_id))["messages"][-1].text


def main():
    banner("Example 6: customer memory")
    store = InMemoryStore()  # use a database-backed store in production
    app = build(store)
    print("Mon, ana:", say(app, "ana", "I take size 39 and prefer contact by email"))
    print("Fri, ana:", say(app, "ana", "Any new boots?"))
    print("Fri, bo: ", say(app, "bo", "Any new boots?"))
    print("Deleted for ana:", forget(store, "ana"))
    print("Sat, ana:", say(app, "ana", "Any new boots?"))


if __name__ == "__main__":
    main()
