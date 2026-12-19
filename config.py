# ABDBOT - Render Environment'tan okunur. Koda asla anahtar yazılmaz.
import os

def _env(name, default=None, required=False):
    val = os.getenv(name, default)
    if required and not val:
        raise RuntimeError(f"Gerekli ortam değişkeni eksik: {name}")
    return val

# Alpaca (paper / IEX ücretsiz veri)
ALPACA_API_KEY = _env("ALPACA_API_KEY", "")
ALPACA_API_SECRET = _env("ALPACA_API_SECRET", "")
ALPACA_BASE_URL = _env("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")
ALPACA_DATA_URL = _env("ALPACA_DATA_URL", "https://data.alpaca.markets")

# Telegram
TELEGRAM_BOT_TOKEN = _env("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHANNEL_ID = _env("TELEGRAM_CHANNEL_ID", "")
WEBHOOK_URL = _env("WEBHOOK_URL", "")

# Bot modu: 0 = sadece bildirim / paper, 1 = emir (bu projede kapalı kalır)
BOT_ENABLED = _env("BOT_ENABLED", "0") == "1"

# Tarama aralığı (saniye)
SCAN_INTERVAL_SEC = int(_env("SCAN_INTERVAL_SEC", "60"))

# Çalışma penceresi: TR saati (UTC+3) yaklaşık 11:00–03:00
MARKET_START_HOUR = int(_env("MARKET_START_HOUR", "11"))
MARKET_END_HOUR = int(_env("MARKET_END_HOUR", "3"))

# Küçük hisse filtreleri
MIN_PRICE = float(_env("MIN_PRICE", "1.0"))
MAX_PRICE = float(_env("MAX_PRICE", "10.0"))
MAX_FLOAT_M = float(_env("MAX_FLOAT_M", "100.0"))
VOLUME_MULTIPLIER = float(_env("VOLUME_MULTIPLIER", "2.0"))

# Risk / hedef
STOP_PCT = float(_env("STOP_PCT", "0.10"))   # %10 stop
TP1_PCT = float(_env("TP1_PCT", "0.15"))     # %15 hedef 1
TP2_PCT = float(_env("TP2_PCT", "0.20"))     # %20 hedef 2
RESISTANCE_LOOKBACK = int(_env("RESISTANCE_LOOKBACK", "20"))

# Veri klasörü (abdbot-veri)
DATA_DIR = _env("DATA_DIR", "abdbot-veri")
LOG_FILE = _env("LOG_FILE", "signals.jsonl")
