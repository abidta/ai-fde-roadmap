"""Example 3 - Staff search that respects who may read what.

Access is applied before ranking, using the signed-in user, not anything the model says.
Walkthrough: docs/13-worked-examples.md. Run: python -m examples.permission_search
"""

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.tools import ToolRuntime
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool

from labs.common import banner, call, get_model
from labs.lab04_rag import BM25

DOCS = [
    {"id": "holiday", "groups": {"staff"}, "text": "Every employee has 28 days of paid holiday each year."},
    {"id": "expenses", "groups": {"staff"}, "text": "Claim travel expenses within 60 days using the finance form."},
    {"id": "restructure", "groups": {"hr"}, "text": "Planned restructure: the Leeds office closes in October."},
    {"id": "ward-rota", "groups": {"clinical"}, "text": "Ward 7 night rota: two nurses and one on-call doctor."},
]
AUDIT: list[dict] = []


@dataclass(frozen=True)
class User:
    """Comes from single sign-on, never from the conversation."""

    name: str
    groups: frozenset[str]


def search_as(user: User, query: str, k: int = 3) -> list[dict]:
    visible = [d for d in DOCS if d["groups"] & user.groups]  # filter FIRST
    hits = []
    if visible:
        index = BM25([d["text"] for d in visible])
        scored = [(index.score(query, i), d) for i, d in enumerate(visible)]
        hits = [d for score, d in sorted(scored, key=lambda x: -x[0]) if score > 0][:k]
    # Record every search, above all the empty ones: they show who is missing access.
    AUDIT.append({"user": user.name, "query": query, "returned": [d["id"] for d in hits]})
    return hits


@tool
def search_documents(query: str, runtime: ToolRuntime[User]) -> str:
    """Search the internal documents this person is allowed to read."""
    hits = search_as(runtime.context, query)
    if not hits:
        # Do not say "you lack access": that would confirm a secret document exists.
        return "No documents found."
    return "\n".join(f"[{d['id']}] {d['text']}" for d in hits)


def policy(messages, tools):
    last = messages[-1]
    if not isinstance(last, ToolMessage):
        return call("search_documents", query=last.text)
    if last.text == "No documents found.":
        return AIMessage("I could not find anything about that. The staff service desk may be able to help.")
    return AIMessage(last.text.splitlines()[0])


def ask(user: User, question: str) -> str:
    agent = create_agent(
        get_model(policy),
        [search_documents],
        context_schema=User,
        system_prompt="Answer only from search results and cite [ids]. If nothing is found, say so.",
    )
    return agent.invoke({"messages": [("user", question)]}, context=user)["messages"][-1].text


def main():
    banner("Example 3: permission-aware search")
    nurse = User("nia", frozenset({"staff", "clinical"}))
    hr = User("omar", frozenset({"staff", "hr"}))
    for user, question in ((nurse, "How much paid holiday?"), (nurse, "Is an office restructure planned?"),
                           (hr, "Is an office restructure planned?")):
        print(f"{user.name}: {question}\n   {ask(user, question)}")
    print("\nAudit log:", *AUDIT, sep="\n   ")


if __name__ == "__main__":
    main()
