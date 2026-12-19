# ABDBOT - Webull tarzı siyah ekran, küçük hafif PNG grafik (matplotlib, Agg backend).
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

def grafik_olustur(ticker, mumlar, sinyal):
    """
    mumlar: list of dict {t, o, h, l, c, v}
    sinyal: dict {fiyat, stop, tp1, tp2, zaman}
    Döner: PNG bytes (Telegram'a foto olarak gönderilebilir)
    """
    if not mumlar:
        return None

    # Hafif: sadece son 80 mum çizilsin (RAM koruması)
    veri = mumlar[-80:]
    zamanlar = [datetime.fromisoformat(m["t"].replace("Z", "+00:00")) if isinstance(m["t"], str) else m["t"] for m in veri]
    kapanis = [m["c"] for m in veri]

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=100)
    fig.patch.set_facecolor("#0b0f14")
    ax.set_facecolor("#0b0f14")

    ax.plot(zamanlar, kapanis, color="#00ff88", linewidth=1.4, label="Close")
    ax.axhline(sinyal["fiyat"], color="#00ff88", linestyle="--", linewidth=1, alpha=0.8, label=f"Giriş {sinyal['fiyat']}")
    ax.axhline(sinyal["stop"], color="#ff3333", linestyle="--", linewidth=1, alpha=0.8, label=f"Stop {sinyal['stop']}")
    ax.axhline(sinyal["tp1"], color="#33ccff", linestyle=":", linewidth=1, alpha=0.8, label=f"H1 {sinyal['tp1']}")
    ax.axhline(sinyal["tp2"], color="#33ccff", linestyle=":", linewidth=1, alpha=0.8, label=f"H2 {sinyal['tp2']}")

    ax.set_title(f"${ticker} · 1m · {sinyal['zaman']}", color="#00ff88", fontsize=10, pad=8)
    ax.tick_params(colors="#888888", labelsize=7)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.legend(fontsize=7, loc="upper left", frameon=False)
    ax.grid(color="#1f2937", linewidth=0.4, alpha=0.6)

    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()
