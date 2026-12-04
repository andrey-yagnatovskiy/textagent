# Textagent

Консольный чат на Python с двумя моделями через ProxyAPI. По умолчанию запускается Claude Sonnet 4.6 с рассуждениями. В меню также доступна GPT-4.1 mini.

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

## Запуск

```powershell
.\.venv\Scripts\python.exe .\chat-demo.py
```

- **Enter** или **1** выбирает Claude Sonnet 4.6. Если модель вернёт сводку рассуждений, чат выведет её перед ответом.
- **2** выбирает GPT-4.1 mini.
- **`/exit`** завершает чат. История диалога хранится в памяти до выхода.
