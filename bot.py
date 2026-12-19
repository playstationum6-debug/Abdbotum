# ABDBOT - Ana tarama ve sinyal koordine edicisi.
import asyncio
from datetime import datetime, time
from zoneinfo import ZoneInfo
import config
import tarayici
import sinyal
import telegram_gw

TR_TZ = ZoneInfo("Europe/Istanbul")

def _calisma_penceresi_ici() -> bool:
    """TR saati 11:00–03:00 arasında mı? (gece yarısını geçer)"""
    simdi = datetime.now(TR_TZ).time()
    baslangic = time(config.MARKET_START_HOUR, 0)
    bitis = time(config.MARKET_END_HOUR, 0)
    if baslangic < bitis:
        return baslangic <= simdi <= bitis
    # Gece yarısını geçen pörse penceresi (11:00 -> 03:00)
    return simdi >= baslangic or simdi <= bitis

async def tarama_calistir():
    """Tek tarama döngüsü: keşif -> filtre -> kırılım kontrolu -> bildirim."""
    rapor = {
        "zaman": datetime.now(TR_TZ).isoformat(),
        "calisma_penceresi_ici": _calisma_penceresi_ici(),
        "bulunan_sinyal_sayisi": 0,
        "sinyaller": [],
    }

    if not _calisma_penceresi_ici():
        rapor["mesaj"] = "Dışarıda: çalışma penceresi dışında (11:00–03:00 TR)."
        return rapor

    # 1. Keşif: yükselen küçük hisseler (pre/regular/after)
    adaylar = await tarayici.kefet_ve_filtrele()
    rapor["aday_sayisi"] = len(adaylar)

    for aday in adaylar:
        ticker = aday["ticker"]
        try:
            # 1 dakikalık son mumları çek (hafif, deque sınırlı)
            mumlar = await tarayici.intraday_bars(ticker, limit=200)
            if not mumlar or len(mumlar) < 30:
                continue

            # 2. Kırılım motoru (1 dk onayı)
            sinyal_sonuc = sinyal.degerlendir(ticker, mumlar, aday)
            if not sinyal_sonuc:
                continue

            # 3. Kanal'a sadece net onaylı kırılım gider
            await telegram_gw.gonder(sinyal_sonuc)

            rapor["bulunan_sinyal_sayisi"] += 1
            rapor["sinyaller"].append({
                "ticker": ticker,
                "zaman": sinyal_sonuc["zaman"],
                "fiyat": sinyal_sonuc["fiyat"],
                "stop": sinyal_sonuc["stop"],
                "tp1": sinyal_sonuc["tp1"],
                "tp2": sinyal_sonuc["tp2"],
            })

        except Exception as e:
            # Tek hisse hatasını boşalma sebebi yapma
            rapor.setdefault("hatalar", []).append(f"{ticker}: {str(e)}")

    return rapor
