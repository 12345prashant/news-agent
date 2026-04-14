import requests
import os

def send_telegram_message(message: str):
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message,
        
    }

    response = requests.post(url, data=payload)

    if response.status_code == 200:
        print("✅ Message sent to Telegram")
    else:
        print("❌ Failed:", response.text)