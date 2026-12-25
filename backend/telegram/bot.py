import os

import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}"


class TelegramBot:
    def __init__(self) -> None:
        self.url = BASE_URL

    def send_message(self, _type: str, msg: str) -> None:
        url = self.url + f"&text={msg}"
        requests.get(url)


_telegram_bot = TelegramBot()
send_telegram_message = _telegram_bot.send_message
