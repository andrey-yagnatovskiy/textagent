from __future__ import annotations

from collections.abc import Callable

from openai import OpenAIError

from textagent import ChatMessage, Model, Reply, load_api_key, open_model


def run_chat(generate_reply: Callable[[list[ChatMessage]], Reply]) -> None:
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
                if reply.summary:
                    print("Сводка рассуждений:", reply.summary, sep="\n")
                if not reply.text:
                    raise ValueError("API не вернул текст ответа.")
                history.extend([user_message, {"role": "assistant", "content": reply.text}])
                print("Ассистент:", reply.text)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        except (OpenAIError, ValueError) as error:
            print(f"Ошибка запроса: {error}")


def main() -> None:
    api_key = load_api_key()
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

    model: Model = "gpt" if choice == "2" else "claude"
    try:
        with open_model(model, api_key) as generate_reply:
            run_chat(generate_reply)
    except ModuleNotFoundError as error:
        if model != "claude" or error.name != "anthropic":
            raise
        raise SystemExit("Для Claude нужен пакет anthropic. Обычная модель доступна через пункт 2.") from error


if __name__ == "__main__":
    main()
