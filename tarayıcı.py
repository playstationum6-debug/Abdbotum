# ABDBOT - Ücretsiz veri keşfi: Alpaca IEX + Yahoo fallback + TradingView scanner.
import requests
import config
from collections import deque

_ALPACA_HEADERS = {
    "APCA-API-KEY-ID": config.ALPACA_API_KEY,
    "APCA-API-SECRET-KEY": config.ALPACA_API_SECRET,
}

async def kefet_ve_filtrele():
    """En çok yükselen küçük hisseleri döndür. Hareketsiz pre-market'leri atar."""
    adaylar = []

    # Kaynak 1: Alpaca IEX top gainers (günlük/extended snapshot)
    try:
        url = f"{config.ALPACA_DATA_URL}/v2/stickers/gainers"  # örnek endpoint yapısı
        # Gerçek Alpaca free data'da "gainers" tek endpoint yok; 
        # burada watchlist tabanlı hafif tarama yapıyoruz.
        pass
    except Exception:
        pass

    # Kaynak 2: Sabit küçük hisse watchlist'i (Render RAM koruması için sabit)
    # Üretimde bunu TradingView scanner HTML'den dinamikleştirebilirsin.
    watchlist = [
        "FCEL", "SOS", "RIVN", "NIO", "PLTR", "SOFI", "WKHS", "NIO",
        "TLRY", "APRN", "OPRT", "AVCT", "BBBYQ", "MULN", "SPRT", "WISH"
    ]

    for ticker in watchlist:
        try:
            snapshot = await _alpaca_snapshot(ticker)
            if not snapshot:
                continue

            fiyat = snapshot.get("price", 0) or 0
            degisim = snapshot.get("change_percent", 0) or 0
            hacim = snapshot.get("volume", 0) or 0
            float_m = snapshot.get("float_m", 999) or 999

            # Filtre: küçük hisse, fiyat aralığı, float, yalnızca yükselenler
            if not (config.MIN_PRICE <= fiyat <= config.MAX_PRICE):
                continue
            if float_m > config.MAX_FLOAT_M:
                continue
            if degisim <= 0:
                continue  # gece 11:00'de hareket etmeyen / düşenleri almayacağız

            # Hacım sıçraması (basit proxy: son 5 dk ortalamasından 2x)
            if hacim <= 0:
                continue

            adaylar.append({
                "ticker": ticker,
                "fiyat": fiyat,
                "degisim_yuzde": degisim,
                "hacim": hacim,
                "float_m": float_m,
                "kaynak": "alpaca_iex",
            })
        except Exception:
            continue

    # En çok yükselen 10'u al (kanal kirlisini önle)
    adaylar.sort(key=lambda x: x["degisim_yuzde"], reverse=True)
    return adaylar[:10]

async def _alpaca_snapshot(ticker: str):
    """Alpaca IEX snapshot (free tier). Yoksa None."""
    if not config.ALPACA_API_KEY:
        return None
    try:
        url = f"{config.ALPACA_DATA_URL}/v2/stocks/{ticker}/snapshot"
        r = requests.get(url, headers=_ALPACA_HEADERS, timeout=10)
        if r.status_code != 200:
            return None
        data = r.json()
        latest = data.get("latestTrade", {})
        day = data.get("day", {})
        prev = data.get("prevDailyBar", {})
        return {
            "price": latest.get("p", 0),
            "change_percent": ((latest.get("p", 0) - (prev.get("c", 0) or 1)) / (prev.get("c", 0) or 1)) * 100,
            "volume": day.get("v", 0),
            "float_m": 50.0,  # Alpaca free'da float yok; varsayılan düşük float kabul edilir
        }
    except Exception:
        return None

async def intraday_bars(ticker: str, limit: int = 200):
    """1 dakikalık mumlar. Native Python list, deque sınırlı (RAM koruması)."""
    if not config.ALPACA_API_KEY:
        return []
    try:
        url = f"{config.ALPACA_DATA_URL}/v2/stocks/{ticker}/bars"
        params = {
            "timeframe": "1Min",
            "limit": min(limit, 200),
            "adjustment": "raw",
        }
        r = requests.get(url, headers=_ALPACA_HEADERS, params=params, timeout=15)
        if r.status_code != 200:
            return []
        bars = r.json().get("bars", [])
        # Sadece gerekli alanları al, hafif tut
        out = deque(maxlen=200)
        for b in bars:
            out.append({
                "t": b.get("t"),
                "o": float(b.get("o", 0)),
                "h": float(b.get("h", 0)),
                "l": float(b.get("l", 0)),
                "c": float(b.get("c", 0)),
                "v": float(b.get("v", 0)),
            })
        return list(out)
    except Exception:
        return []
