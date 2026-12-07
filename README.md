# Textagent

Чат на Python с двумя моделями через ProxyAPI. Доступен в терминале и в браузере. По умолчанию используется Claude Sonnet 4.6. Также доступна GPT-4.1 mini.

## Установка в Windows

Нужны Python 3.11 или новее и API-ключ ProxyAPI. В PowerShell из папки проекта выполни:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Создай файл `.env` в папке проекта и укажи в нём свой ключ ProxyAPI вместо `your_proxyapi_key`:

```dotenv
OPENAI_API_KEY=your_proxyapi_key
```

## Запуск в терминале

```powershell
.\.venv\Scripts\python.exe .\chat-demo.py
```

- **Enter** или **1** выбирает Claude Sonnet 4.6. Если модель вернёт сводку рассуждений, чат выведет её перед ответом.
- **2** выбирает GPT-4.1 mini.
- **`/exit`** завершает чат. История диалога хранится в памяти до выхода.

## Запуск в браузере на Windows

Добавь в локальный `.env` переменную `TEXTAGENT_PASSWORD` с отдельным длинным случайным паролем из латинских букв и цифр. Затем запусти сервер в PowerShell:

```powershell
.\.venv\Scripts\python.exe -m uvicorn web_app:app --host 127.0.0.1 --port 3000
```

Открой `http://127.0.0.1:3000`. Имя пользователя — `textagent`, пароль — из `TEXTAGENT_PASSWORD`. Для каждой модели история хранится отдельно в памяти страницы и очищается при её перезагрузке. В запрос к модели передаются до 12 последних пар сообщений и текущий вопрос.

## Развёртывание в Coolify

1. Создай приложение из существующего GitHub-репозитория Textagent, выбери ветку `main` и способ сборки **Dockerfile**. Если Coolify подключается к приватному репозиторию по Deploy Key, для чтения кода достаточно доступа на чтение.
2. Укажи **Base Directory** `/`, **Dockerfile Location** `/Dockerfile` и **Ports Exposes** `3000`. При доступе через прокси Coolify оставь **Port Mappings** пустым.
3. Привяжи HTTPS-домен. Авторизация в чате уже встроена, поэтому переключатель **HTTP Basic Authentication** в Coolify можно оставить выключенным.
4. Добавь `OPENAI_API_KEY` и `TEXTAGENT_PASSWORD` в **Environment Variables** как переменные времени запуска. Храни `.env` локально, а значения для VPS задавай в Coolify.
5. Запусти **Deploy**. По адресу `https://<домен>/health` проверь ответ `{"status":"ok"}`. Открой чат по HTTPS, войди и отправь тестовое сообщение. Это отдельно проверит авторизацию и подключение к ProxyAPI.
6. Для автодеплоя подключи webhook из настроек приложения Coolify к событиям `push` в GitHub, следуя настройкам выбранного источника. Проверь его тестовым обновлением в `main`: в Coolify должен появиться новый деплой с хешем этого коммита.

### Восстановление

При неудачном обновлении открой историю развёртываний Coolify и верни последний рабочий образ через **Rollback**, если он доступен. Если предыдущий образ недоступен, отмени проблемный коммит отдельным коммитом в `main` и повтори деплой. После восстановления проверь `/health`, вход и ответ модели.

[Сборка из Dockerfile](https://coolify.io/docs/applications/builds/dockerfile) · [Маршрутизация и порты](https://coolify.io/docs/core/networking-in-coolify)

ок