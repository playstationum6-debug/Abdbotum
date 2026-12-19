# ABDBOT - FastAPI giriş noktası. Render'da çalışır, UptimeRobot /saglik'i pingler.
import os
from fastapi import FastAPI

import config
import bot

app = FastAPI(title="ABD·BOT", version="1.0.0")

@app.get("/saglik")
def saglik():
    """UptimeRobot için canlılık kontrolü."""
    return {
        "ok": True,
        "servis": "ABD·BOT",
        "mod": "paper" if not config.BOT_ENABLED else "live",
        "pencere": f"{config.MARKET_START_HOUR}:00-{config.MARKET_END_HOUR}:00 TR",
    }

@app.get("/scan")
async def scan():
    """El ile tetiklenen tam tarama."""
    return await bot.tarama_calistir()

@app.get("/durum")
def durum():
    return {
        "bot_enabled": config.BOT_ENABLED,
        "scan_interval_sec": config.SCAN_INTERVAL_SEC,
        "min_price": config.MIN_PRICE,
        "max_price": config.MAX_PRICE,
        "max_float_m": config.MAX_FLOAT_M,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
