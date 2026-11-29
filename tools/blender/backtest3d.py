"""KR backtest günlük sonuçlarının 3D kümülatif net K/Z grafiği.

Girdi: docs/research/kr/kr-{arastirma,dogrulama,son-degerlendirme}-gunluk.csv (tsi_gunu,islem,net_usdt)
Çıktı: docs/research/kr/kr-3d-kumulatif.png

Her dönem bir sıra; her gün bir çubuk, yüksekliği o güne kadarki kümülatif net USDT. Sıfırın altı kırmızı.
Veri raporlardakiyle aynıdır; grafik yalnız görselleştirmedir, yeni bir sonuç üretmez.
"""
from __future__ import annotations

import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

PERIODS = [
    ("kr-arastirma-gunluk.csv", "Araştırma"),
    ("kr-dogrulama-gunluk.csv", "Doğrulama"),
    ("kr-son-degerlendirme-gunluk.csv", "Son değerlendirme"),
]


def load(path: str) -> list[float]:
    total, out = 0.0, []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            total += float(row["net_usdt"])
            out.append(total)
    return out


def main() -> None:
    src = os.path.join(c.REPO, "docs", "research", "kr")
    series = [(label, load(os.path.join(src, name))) for name, label in PERIODS]
    longest = max(len(s) for _, s in series)
    peak = max(abs(v) for _, s in series for v in s) or 1.0

    c.reset(1600, 900, samples=64, transparent=False)
    import bpy
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = c.srgb(c.BG)

    up = c.material("Kar", c.TEAL, roughness=0.3)
    down = c.material("Zarar", c.RED, roughness=0.3)
    zero = c.material("Sifir", c.MUTED, emission=0.8)
    label = c.material("Yazi", c.TEXT, emission=0.6)
    muted = c.material("Soluk", c.MUTED, emission=0.4)

    width, height = 16.0, 4.0
    step = width / longest
    for row, (name, values) in enumerate(series):
        y = (row - 1) * 4.0
        c.box(f"Sifir{row}", (0, y - 0.46, 0), (width, 0.03, 0.03), zero)  # sıfır çizgisi
        for i, v in enumerate(values):
            h = max(abs(v) / peak * height, 0.02)
            x = -width / 2 + (i + 0.5) * step
            c.box(f"{name}{i}", (x, y, (h / 2) if v >= 0 else (-h / 2)), (step * 0.8, 0.9, h), up if v >= 0 else down)
        c.text(f"Etiket{row}", f"{name}\n{values[-1]:+.2f} USDT · {len(values)} gün", (-width / 2 - 0.4, y - 0.5, -0.6),
               0.42, label, align="RIGHT")
    c.text("Baslik", "Kırılım–Retest backtest: kümülatif net K/Z", (-1.0, 4.0, 2.4), 0.7, label)
    c.text("Olcek", f"Günlük çubuklar; en uzun çubuk {peak:.1f} USDT. Sıfırın altı kırmızı.", (-1.0, 4.0, 1.6), 0.4, muted)

    c.camera((2, -27, 12), (-1.2, 0, -2.0), lens=40)
    c.studio_lights((0, 0, 0), scale=2.4)
    c.render(os.path.join(src, "kr-3d-kumulatif.png"))


if __name__ == "__main__":
    main()
