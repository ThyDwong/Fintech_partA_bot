import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ENABLE_TELEGRAM, ENABLE_SOUND

def notify(text: str, enable_sound: bool = False):
    """Hàm thông báo ra màn hình terminal (Quan trọng để hết lỗi)"""
    print(text)
    if enable_sound or ENABLE_SOUND:
        print("\a") # Phát tiếng bíp

def send_telegram_message(text: str):
    """Gửi tin nhắn Telegram với định dạng Markdown"""
    if not ENABLE_TELEGRAM:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        r.raise_for_status()
    except Exception as e:
        # Nếu lỗi định dạng Markdown, gửi tin nhắn văn bản thuần túy
        payload.pop("parse_mode", None)
        requests.post(url, json=payload, timeout=10)