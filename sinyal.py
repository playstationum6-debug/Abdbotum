# ABDBOT - Kırılım onayı motoru (1 dk). Sadece AL / İZLE üretmez, sadece net kırılım.
from datetime import datetime
from zoneinfo import ZoneInfo
import config

TR_TZ = ZoneInfo("Europe/Istanbul")

def degerlendir(ticker: str, mumlar: list, aday: dict):
    """
    Kırılım kuralı:
    - Son RESISTANCE_LOOKBACK mumun yüksekliği = direnç
    - Son iki mum: önceki mum direncin altında/üzerinde, son yeşil mum direncin üstünde kapanır
    - Bir sonraki mum (mevcut an) hacimle onay verir
    - Stop: giriş fiyatının %10 altında
    - Hedef 1: %15, Hedef 2: %20
    """
    if len(mumlar) < config.RESISTANCE_LOOKBACK + 2:
        return None

    son = mumlar[-1]      # mevcut / kapanan mum
    onceki = mumlar[-2]   # önceki mum

    # Direnç: son N mumun en yüksek noktası
    direnc = max(m["h"] for m in mumlar[-(config.RESISTANCE_LOOKBACK + 1):-1])

    # 1. Önceki mum direncin altında (fazla uzamamış olsun)
    if onceki["c"] >= direnc:
        return None

    # 2. Son mum yeşil olmalı ve direncin üstünde kapanmalı
    if son["c"] <= son["o"]:
        return None
    if son["c"] <= direnc:
        return None

    # 3. Hacım onayı: son mum hacmi > N mum ortalamasının X katı
    ort_hacim = sum(m["v"] for m in mumlar[-(config.RESISTANCE_LOOKBACK + 1):-1]) / config.RESISTANCE_LOOKBACK
    if ort_hacim <= 0:
        return None
    if son["v"] < ort_hacim * config.VOLUME_MULTIPLIER:
        return None

    giris = son["c"]
    stop = round(giris * (1 - config.STOP_PCT), 2)
    tp1 = round(giris * (1 + config.TP1_PCT), 2)
    tp2 = round(giris * (1 + config.TP2_PCT), 2)

    return {
        "ticker": ticker,
        "zaman": datetime.now(TR_TZ).strftime("%Y-%m-%d %H:%M:%S TR"),
        "timeframe": "1m",
        "fiyat": round(giris, 2),
        "direnç": round(direnc, 2),
        "stop": stop,
        "tp1": tp1,
        "tp2": tp2,
        "hacim_kat": round(son["v"] / ort_hacim, 2),
        "degisim": aday.get("degisim_yuzde", 0),
        "float_m": aday.get("float_m", 0),
        "kaynak": aday.get("kaynak", ""),
        "not": "Kırılım onaylandı: direncin üstünde yeşil kapanış + hacim sıçraması.",
    }
