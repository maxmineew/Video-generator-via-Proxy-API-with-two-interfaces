# Video Generator via Proxy API (Telegram + Flask)

Генератор видео через [Proxy API](https://proxyapi.ru/) (SORA) с двумя интерфейсами:
- **Telegram-бот** — промпт в чат, прогресс, отправка MP4
- **Flask-сайт** — веб-форма, статус задачи, скачивание MP4

## Структура проекта

| Файл | Назначение |
|------|------------|
| `request.py` | Backend: генерация, прогресс, скачивание |
| `bot.py` | Telegram-интерфейс |
| `app.py` | Flask-интерфейс |
| `templates/index.html` | UI сайта |
| `generate_video_proxy.py` | CLI-скрипт для локального теста |
| `test.py` | Проверка статуса по `video_id` |

## Быстрый старт (локально)

1. Скопируйте `.env.example` в `.env` и заполните ключи.
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
3. Запуск сайта:
   ```bash
   python app.py
   ```
4. Запуск бота:
   ```bash
   python bot.py
   ```

## Деплой на VPS

Подробная инструкция: [README_DEPLOY.md](README_DEPLOY.md)

## Переменные окружения

- `PROXY_API_KEY` — ключ Proxy API
- `BOT_TOKEN` — токен Telegram-бота от [@BotFather](https://t.me/BotFather)
- `PORT` — порт Flask (по умолчанию `5000`)
