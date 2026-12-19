# ABDBOT - Geçmiş sinyal sonuçlarını kaydet ve skorla. JSONL, hafif.
import os
import json
import config
from collections import defaultdict

os.makedirs(config.DATA_DIR, exist_ok=True)
SIGNAL_LOG = os.path.join(config.DATA_DIR, "signals.jsonl")

def sinyali_kaydet(kayit: dict):
    """Tek bir satır JSONL olarak ekler (append)."""
    with open(SIGNAL_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")

def sonuclari_skorla() -> dict:
    """
    Geçmiş kayıtları okuyarak:
    - hangi saat diliminde daha çok TP'e ulaştı
    - hangi hacim aralığında başarılı
    - hangi fiyat aralığında başarılı
    Skor: TP1/TP2 = +1, Stop = -1
    """
    if not os.path.exists(SIGNAL_LOG):
        return {"kayit_sayisi": 0, "skorlar": {}}

    skorlar = defaultdict(lambda: {"tp": 0, "sl": 0, "toplam": 0})
    with open(SIGNAL_LOG, "r", encoding="utf-8") as f:
        for satir in f:
            satir = satir.strip()
            if not satir:
                continue
            try:
                k = json.loads(satir)
            except json.JSONDecodeError:
                continue

            anahtar = f"{k.get('saat','?')}|{k.get('fiyat_araligi','?')}|{k.get('hacim_araligi','?')}"
            sonuc = k.get("sonuc", "beklemede")
            skorlar[anahtar]["toplam"] += 1
            if sonuc in ("tp1", "tp2"):
                skorlar[anahtar]["tp"] += 1
            elif sonuc == "stop":
                skorlar[anahtar]["sl"] += 1

    # Net skor hesapla
    sonuc = {"kayit_sayisi": 0, "skorlar": {}}
    for anahtar, deger in skorlar.items():
        net = deger["tp"] - deger["sl"]
        sonuc["skorlar"][anahtar] = {
            "tp": deger["tp"],
            "sl": deger["sl"],
            "net_skor": net,
            "basari_orani": round(deger["tp"] / max(1, deger["toplam"]), 2),
        }
        sonuc["kayit_sayisi"] += deger["toplam"]

    return sonuc
