"""Lab 5 - LangGraph: state, nodes, edges, a loop, and memory.

Workflow: draft a product description, check it with code, revise until it passes or the
attempt limit is reached. This is the "evaluator-optimizer" pattern.
Run: python -m labs.lab05_langgraph_basics
"""

import operator
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from labs.common import banner, get_model

MAX_WORDS, MAX_ATTEMPTS = 12, 3


class State(TypedDict):
    product: str
    draft: str
    problems: list[str]
    attempts: Annotated[int, operator.add]        # reducer: updates are ADDED
    history: Annotated[list[str], operator.add]   # reducer: updates are APPENDED


def policy(messages, tools):
    if "Fix these problems" in messages[-1].text:
        return AIMessage("The KX-200 kettle boils one litre in two minutes.")
    return AIMessage("Our amazing KX-200 kettle is the best kettle ever made and boils one litre in only two minutes flat!")


def write(state: State) -> dict:
    prompt = f"Describe this product in at most {MAX_WORDS} words, no superlatives: {state['product']}"
    if state.get("problems"):
        prompt += f"\nPrevious draft: {state['draft']}\nFix these problems: {state['problems']}"
    draft = get_model(policy).invoke([HumanMessage(prompt)]).text
    return {"draft": draft, "attempts": 1, "history": [draft]}  # return only what changed


def check(state: State) -> dict:
    problems = []
    if len(state["draft"].split()) > MAX_WORDS:
        problems.append(f"longer than {MAX_WORDS} words")
    if any(w in state["draft"].lower() for w in ("best", "amazing")):
        problems.append("contains a superlative")
    return {"problems": problems}


def route(state: State) -> Literal["write", "__end__"]:
    if not state["problems"] or state["attempts"] >= MAX_ATTEMPTS:
        return END
    return "write"


def build(checkpointer=None):
    g = StateGraph(State)
    g.add_node("write", write)
    g.add_node("check", check)
    g.add_edge(START, "write")
    g.add_edge("write", "check")
    g.add_conditional_edges("check", route)
    return g.compile(checkpointer=checkpointer)


def main():
    banner("Lab 5: LangGraph basics")
    graph = build(InMemorySaver())
    print(graph.get_graph().draw_mermaid())
    config = {"configurable": {"thread_id": "demo"}}  # one thread = one saved conversation
    start = {"product": "KX-200 kettle, 1 litre in 2 minutes", "attempts": 0, "history": []}
    for update in graph.stream(start, config, stream_mode="updates"):
        print(update)
    print("\nCheckpoints saved:", len(list(graph.get_state_history(config))))


if __name__ == "__main__":
    main()
