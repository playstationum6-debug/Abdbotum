# ABDBOT - Geriye dönük test (resumable, hızlı, native Python).
import os
import json
import config

os.makedirs(config.DATA_DIR, exist_ok=True)
CHECKPOINT = os.path.join(config.DATA_DIR, "backtest_checkpoint.json")

def _yukle_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"son_islenen_index": 0, "sonuclar": []}

def _kaydet_checkpoint(data):
    with open(CHECKPOINT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

def calistir(gecmis_mumlar: list, giris_kurali):
    """
    gecmis_mumlar: zaman sıralı mum listesi
    giris_kurali: fonksiyon(mumlar_slice) -> bool (kırılım onayı)
    Döner: [{"giris": fiyat, "sonuc": "tp1/tp2/stop"}, ...]
    """
    cp = _yukle_checkpoint()
    baslangic = cp["son_islenen_index"]
    sonuclar = cp["sonuclar"]

    i = baslangic
    while i < len(gecmis_mumlar) - 2:
        pencere = gecmis_mumlar[max(0, i - 20):i + 1]
        if giris_kurali(pencere):
            giris = pencere[-1]["c"]
            stop = giris * 0.90
            tp1 = giris * 1.15
            tp2 = giris * 1.20

            sonuc = "beklemede"
            # İlerleyen mumları kontrol et (maksimum 20 mum ileri)
            for j in range(i + 1, min(i + 21, len(gecmis_mumlar))):
                fiyat = gecmis_mumlar[j]["c"]
                if fiyat >= tp2:
                    sonuc = "tp2"
                    break
                if fiyat >= tp1:
                    sonuc = "tp1"
                    break
                if fiyat <= stop:
                    sonuc = "stop"
                    break

            sonuclar.append({
                "giris_index": i,
                "giris": round(giris, 2),
                "stop": round(stop, 2),
                "tp1": round(tp1, 2),
                "tp2": round(tp2, 2),
                "sonuc": sonuc,
            })

            # Resumable: her kırılımdan sonra kaydet
            cp["son_islenen_index"] = i + 1
            cp["sonuclar"] = sonuclar
            _kaydet_checkpoint(cp)

        i += 1

    cp["son_islenen_index"] = len(gecmis_mumlar) - 1
    cp["sonuclar"] = sonuclar
    _kaydet_checkpoint(cp)
    return sonuclar
