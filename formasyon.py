# ABDBOT - Destek/direnç ve formasyon modülü (ayrı).
from typing import List, Dict, Any

def destek_direnc_tespit_et(mumlar: List[Dict[str, Any]], lookback: int = 30):
    """Son N mumdaki swing high/low'ları döndürür."""
    if len(mumlar) < lookback:
        return None
    pencere = mumlar[-lookback:]
    direnç = max(m["h"] for m in pencere)
    destek = min(m["l"] for m in pencere)
    return {"direnç": round(direnç, 2), "destek": round(destek, 2)}

def formasyon_analizi(mumlar: List[Dict[str, Any]]) -> str:
    """
    Basit formasyon okuma:
    - 'breakout': son mum direncin üstünde
    - 'pullback': fiyat direne geriye döndü ve toplanıyor
    - 'consolidation': dar aralık
    """
    if len(mumlar) < 10:
        return "bilgisiz"
    son = mumlar[-1]
    onceki = mumlar[-2]
    aralik = max(m["h"] for m in mumlar[-10:]) - min(m["l"] for m in mumlar[-10:])
    ort_fiyat = sum(m["c"] for m in mumlar[-10:]) / 10
    daralik_orani = aralik / ort_fiyat if ort_fiyat else 1

    if daralik_orani < 0.02:
        return "consolidation"
    if son["c"] > onceki["h"]:
        return "breakout"
    if son["l"] < onceki["l"] and son["c"] > son["o"]:
        return "pullback"
    return "trend"

def geriye_donuk_kontrol(mumlar: List[Dict[str, Any]], giris: float, direnc: float) -> bool:
    """
    Kırılım sonrası fiyat direne geriye dönüp toplayıp toplayamadığını kontrol eder.
    True = sağlıklı geriye dönüş var (güvenli giriş)
    """
    if len(mumlar) < 3:
        return True
    for m in mumlar[-3:]:
        if direnc * 0.99 <= m["l"] <= direnc * 1.01 and m["c"] > direnc:
            return True
    return False
