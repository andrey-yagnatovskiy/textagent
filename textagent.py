from __future__ import annotations

import os
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypedDict, cast

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

if TYPE_CHECKING:
    from anthropic import Anthropic
    from anthropic.types import MessageParam


Model = Literal["claude", "gpt"]


class ChatMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str


@dataclass(frozen=True)
class Reply:
    text: str | None
    summary: str = ""


def load_api_key() -> str:
    load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8-sig")
    return os.environ.get("OPENAI_API_KEY", "").strip()


def generate_openai_text(client: OpenAI, messages: list[ChatMessage]) -> Reply:
    completion = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=cast("list[ChatCompletionMessageParam]", messages),
        store=False,
    )
    return Reply(completion.choices[0].message.content)


def generate_claude_text(client: Anthropic, messages: list[ChatMessage]) -> Reply:
    from anthropic import APIError

    try:
        message = client.messages.create(
            model="anthropic/claude-sonnet-4-6",
            thinking={"type": "adaptive", "display": "summarized"},
            max_tokens=2000,
            messages=cast("list[MessageParam]", messages),
        )
    except APIError as error:
        raise ValueError(error.message) from error

    summary = "\n".join(
        block.thinking for block in message.content if block.type == "thinking" and block.thinking
    )
    answer = "\n".join(block.text for block in message.content if block.type == "text")
    return Reply(answer, summary)


@contextmanager
def open_model(
    model: Model, api_key: str, *, request_timeout: float | None = None
) -> Iterator[Callable[[list[ChatMessage]], Reply]]:
    options = {} if request_timeout is None else {"timeout": request_timeout, "max_retries": 0}
    if model == "gpt":
        with OpenAI(
            api_key=api_key, base_url="https://api.proxyapi.ru/v1", **({"timeout": 30.0} | options)
        ) as client:
            yield partial(generate_openai_text, client)
    else:
        from anthropic import Anthropic

        with Anthropic(api_key=api_key, base_url="https://api.proxyapi.ru", **options) as client:
            yield partial(generate_claude_text, client)
