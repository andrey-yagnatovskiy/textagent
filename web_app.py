import os
from pathlib import Path
from secrets import compare_digest
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from openai import OpenAIError
from pydantic import BaseModel, Field, StringConstraints

from textagent import ChatMessage, Model, load_api_key, open_model

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
basic_auth = HTTPBasic(auto_error=False, realm="Textagent")
chat_page = Path(__file__).with_name("templates") / "chat.html"
MessageText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=12000)]


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: MessageText


class ChatRequest(BaseModel):
    model: Model
    messages: list[Message] = Field(min_length=1, max_length=25)


def require_login(credentials: Annotated[HTTPBasicCredentials | None, Depends(basic_auth)]) -> str:
    api_key = load_api_key()
    password = os.environ.get("TEXTAGENT_PASSWORD", "")
    if not password or not password.isascii():
        raise HTTPException(503, "Доступ к чату ещё не настроен.")

    if credentials:
        username_matches = compare_digest(credentials.username.encode(), b"textagent")
        password_matches = compare_digest(credentials.password.encode(), password.encode())
        if username_matches and password_matches:
            return api_key

    raise HTTPException(401, "Войдите в чат.", headers={"WWW-Authenticate": 'Basic realm="Textagent"'})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", dependencies=[Depends(require_login)])
def home() -> FileResponse:
    return FileResponse(chat_page, media_type="text/html", headers={"Cache-Control": "no-store"})


@app.post("/api/chat")
def chat(
    payload: ChatRequest, request: Request, api_key: Annotated[str, Depends(require_login)]
) -> dict[str, str]:
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        raise HTTPException(415, "Ожидается запрос в формате JSON.")

    if not api_key:
        raise HTTPException(503, "Ключ ProxyAPI ещё не настроен.")

    if len(payload.messages) % 2 == 0 or any(
        message.role != ("user" if index % 2 == 0 else "assistant")
        for index, message in enumerate(payload.messages)
    ):
        raise HTTPException(422, "Проверьте порядок сообщений.")

    messages: list[ChatMessage] = [
        {"role": message.role, "content": message.content} for message in payload.messages
    ]
    try:
        with open_model(payload.model, api_key, request_timeout=60.0) as generate_reply:
            reply = generate_reply(messages)
    except (OpenAIError, ValueError):
        raise HTTPException(502, "Не удалось получить ответ от модели. Попробуйте ещё раз.") from None

    if not reply.text or not reply.text.strip():
        raise HTTPException(502, "Модель вернула пустой ответ. Попробуйте ещё раз.")
    return {"reply": reply.text, "summary": reply.summary}
