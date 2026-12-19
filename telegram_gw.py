# ABDBOT - Telegram bildirim gateway'i. Sadece kısa ve net mesaj.
import requests
import config

async def gonder(s: dict):
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHANNEL_ID:
        print("Telegram ayarlı değil, konsola yazılıyor:")
        print(s)
        return

    msg = (
        f"🚀 ${s['ticker']} KIRILIM\n"
        f"Giriş: {s['fiyat']} | Stop: {s['stop']}\n"
        f"H1: {s['tp1']} | H2: {s['tp2']}\n"
        f"Hacım: {s['hacim_kat']}x | {s['degisim']:.1f}% ↑\n"
        f"{s['zaman']}\n"
        f"{s['not']}"
    )
    try:
        url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
        requests.post(url, json={
            "chat_id": config.TELEGRAM_CHANNEL_ID,
            "text": msg,
            "disable_web_page_preview": True
        }, timeout=10)
    except Exception as e:
        print(f"Telegram hata: {e}")
