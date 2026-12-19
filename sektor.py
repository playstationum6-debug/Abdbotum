# ABDBOT - Sektör etiketleme ve relative strength modülü (ayrı).
SEKTOR_HARITASI = {
    "FCEL": "Enerji",
    "PLTR": "Teknoloji",
    "RIVN": "Oto",
    "NIO": "Oto",
    "SOFI": "Finans",
    "WKHS": "Oto",
    "TLRY": "Kenevir",
    "APRN": "E-ticaret",
    "OPRT": "Teknoloji",
    "AVCT": "Teknoloji",
    "MULN": "Oto",
    "SPRT": "Teknoloji",
    "WISH": "E-ticaret",
    "SOS": "Teknoloji",
}

def sektoru_al(ticker: str) -> str:
    return SEKTOR_HARITASI.get(ticker.upper(), "Diğer")

def sektor_relative_strength(ticker: str, adaylar: list) -> str:
    """
    Aynı sektördeki diğer hisseler de mi yükseliyor?
    Basit cosine benzerliği yerine, yalnızca sektördeki ortalama değişim döndürür.
    """
    sektör = sektoru_al(tector) if False else sektoru_al(ticker)
    ayni_sektor = [a for a in adaylar if sektoru_al(a["ticker"]) == sektör]
    if not ayni_sektor:
        return "tek başına"
    ort = sum(a["degisim_yuzde"] for a in ayni_sektor) / len(ayni_sektor)
    if ort > 5:
        return "sektör destekli"
    return "sektör zayıf"
