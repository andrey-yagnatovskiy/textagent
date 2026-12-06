from __future__ import annotations

import os
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypedDict, cast

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from openai.types.chat import ChatCompletionMessageParam

if TYPE_CHECKING:
    from anthropic import Anthropic
    from anthropic.types import MessageParam


class ChatMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str
    


def generate_openai_text(client: OpenAI, messages: list[ChatMessage]) -> str | None:
    completion = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=cast("list[ChatCompletionMessageParam]", messages),
        store=False,
    )
    return completion.choices[0].message.content


def generate_claude_text(client: Anthropic, messages: list[ChatMessage]) -> str:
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
    if summary:
        print("Сводка рассуждений:", summary, sep="\n")
    return "\n".join(block.text for block in message.content if block.type == "text")


def run_chat(generate_reply: Callable[[list[ChatMessage]], str | None]) -> None:
    history: list[ChatMessage] = []
    print("Чат запущен. /exit — выйти.")
    while True:
        try:
            prompt = input("Вы: ").strip()
            if prompt.lower() == "/exit":
                break
            if prompt:
                user_message: ChatMessage = {"role": "user", "content": prompt}
                reply = generate_reply([*history, user_message])
                if not reply:
                    raise ValueError("API не вернул текст ответа.")
                history.extend([user_message, {"role": "assistant", "content": reply}])
                print("Ассистент:", reply)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        except (OpenAIError, ValueError) as error:
            print(f"Ошибка запроса: {error}")


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8-sig")
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Укажите OPENAI_API_KEY в файле .env или переменной окружения.")

    print("1 — Claude Sonnet 4.6 с рассуждениями (по умолчанию)\n2 — GPT-4.1 mini")
    try:
        while True:
            choice = input("Выберите модель [1/2]: ").strip()
            if choice in {"", "1", "2"}:
                break
            if choice.lower() == "/exit":
                return
            print("Введите 1 или 2.")
    except (EOFError, KeyboardInterrupt):
        print()
        return

    if choice == "2":
        with OpenAI(api_key=api_key, base_url="https://api.proxyapi.ru/v1", timeout=30.0) as client:
            run_chat(partial(generate_openai_text, client))
    else:
        try:
            from anthropic import Anthropic
        except ModuleNotFoundError as error:
            if error.name != "anthropic":
                raise
            raise SystemExit("Для Claude нужен пакет anthropic. Обычная модель доступна через пункт 2.") from error

        with Anthropic(api_key=api_key, base_url="https://api.proxyapi.ru") as client:
            run_chat(partial(generate_claude_text, client))


if __name__ == "__main__":
    main()
