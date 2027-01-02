"""Shared model loader for every lab.

By default the labs run OFFLINE with a scripted stand-in: a plain Python function that
plays the part of the model. That makes them free, fast and repeatable, and it lets you
learn the plumbing (messages, tools, state, interrupts) separately from model behaviour.

A scripted model has no intelligence. To see real model behaviour, set MODEL in .env:

    MODEL=anthropic:claude-sonnet-5-6     (needs ANTHROPIC_API_KEY)
    MODEL=openai:<model-id>               (needs OPENAI_API_KEY)
"""

from __future__ import annotations

import os
import uuid
from collections.abc import Callable, Iterator, Sequence
from typing import Any

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult
from langchain_core.runnables import Runnable
from langchain_core.utils.function_calling import convert_to_openai_tool

load_dotenv()

# A policy receives the conversation and the names of the tools on offer,
# and returns what "the model" says next.
Policy = Callable[[list[BaseMessage], Sequence[str]], AIMessage]


class ScriptedModel(BaseChatModel):
    """A chat model whose replies come from a Python function."""

    policy: Policy
    tool_names: tuple[str, ...] = ()

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> ScriptedModel:
        names = tuple(convert_to_openai_tool(t)["function"]["name"] for t in tools)
        return self.model_copy(update={"tool_names": names})

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        reply = self.policy(messages, self.tool_names)
        return ChatResult(generations=[ChatGeneration(message=reply)])

    def _stream(self, messages, stop=None, run_manager=None, **kwargs) -> Iterator[ChatGenerationChunk]:
        reply = self.policy(messages, self.tool_names)
        if reply.tool_calls:
            yield ChatGenerationChunk(
                message=AIMessageChunk(content=reply.content, tool_calls=reply.tool_calls)
            )
            return
        for word in str(reply.content).split(" "):
            yield ChatGenerationChunk(message=AIMessageChunk(content=word + " "))


def call(name: str, **args: Any) -> AIMessage:
    """Build the message a model sends when it wants to use a tool."""
    return AIMessage(
        content="", tool_calls=[{"name": name, "args": args, "id": f"call_{uuid.uuid4().hex[:8]}"}]
    )


def is_live() -> bool:
    return bool(os.getenv("MODEL"))


def get_model(policy: Policy) -> BaseChatModel:
    """Return the real model if MODEL is set, otherwise the scripted stand-in."""
    if is_live():
        return init_chat_model(os.environ["MODEL"])
    return ScriptedModel(policy=policy)


def structured(model: BaseChatModel, schema: type) -> Runnable:
    """Ask for output that matches a schema.

    json_schema is the provider's own structured-output feature. The alternative, forcing
    a tool call, is not supported by some newer models, which can then reply with text.
    """
    if isinstance(model, ScriptedModel):
        return model.with_structured_output(schema)
    return model.with_structured_output(schema, method="json_schema")


def banner(title: str) -> None:
    mode = f"LIVE ({os.environ['MODEL']})" if is_live() else "OFFLINE (scripted model)"
    print(f"\n=== {title} | {mode} ===")
