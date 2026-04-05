import requests

from config import settings


def send_telegram_message(chat_id, message):
    """Отправка сообщения в Телеграм."""
    params = {"chat_id": chat_id, "text": message}
    response = requests.get(
        f"{settings.TELEGRAM_URL}{settings.TELEGRAM_TOKEN}/sendMessage",
        params=params
    )

    if response.status_code != 200:
        raise Exception(f"Telegram API error: {response.text}")
