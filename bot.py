import os
import threading

import telebot
from dotenv import load_dotenv

from request import generate_video_with_progress

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set in .env")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)
user_tasks: dict[int, dict] = {}


def _progress_bar(progress: int, length: int = 20) -> str:
    filled = int(progress / 100 * length)
    return "█" * filled + "░" * (length - filled)


def _run_generation(prompt: str, user_id: int, chat_id: int, message_id: int) -> None:
    user_tasks[user_id] = {"status": "queued", "progress": 0, "video_id": None}

    def on_progress(status: str, progress: int) -> None:
        user_tasks[user_id]["status"] = status
        user_tasks[user_id]["progress"] = progress
        bar = _progress_bar(progress)
        text = f"Генерирую видео...\n[{bar}] {progress}%\nСтатус: {status}"
        try:
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id)
        except Exception:
            pass

    try:
        result = generate_video_with_progress(prompt, seconds=4, on_progress=on_progress)
        user_tasks[user_id]["video_id"] = result["video_id"]
        user_tasks[user_id]["status"] = result["status"]
        user_tasks[user_id]["progress"] = result["progress"]

        if result["status"] == "completed" and result["file_path"]:
            with open(result["file_path"], "rb") as video_file:
                bot.send_video(chat_id, video_file, caption="Готово! Видео сгенерировано.")
        else:
            bot.send_message(chat_id, f"Ошибка генерации: {result['error']}")
    except Exception as exc:
        user_tasks[user_id]["status"] = "failed"
        bot.send_message(chat_id, f"Ошибка: {exc}")


@bot.message_handler(commands=["start"])
def start_handler(message) -> None:
    bot.reply_to(
        message,
        "Привет! Отправь текстовое описание, и я сгенерирую видео (4 сек, sora-2).",
    )


@bot.message_handler(func=lambda message: True)
def prompt_handler(message) -> None:
    user_id = message.from_user.id
    chat_id = message.chat.id
    prompt = message.text.strip()

    if not prompt:
        bot.reply_to(message, "Промпт пустой. Отправь описание видео.")
        return

    progress_msg = bot.reply_to(message, "Запускаю генерацию...")
    worker = threading.Thread(
        target=_run_generation,
        args=(prompt, user_id, chat_id, progress_msg.message_id),
        daemon=True,
    )
    worker.start()


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling(timeout=60, long_polling_timeout=30)
