"""3D uygulama ikonu: yükselen grafik çizgisi + ok + mum çubukları.

Çıktılar:
- app/src/main/res/mipmap-*/ic_launcher_foreground.png  (uyarlanabilir ikon ön yüzü, şeffaf, 108dp)
- app/src/main/ic_launcher-playstore.png                 (512px, arka planlı, Play Store)
Tek renkli (themed) ikon için vektör `drawable/ic_launcher_foreground.xml` korunur.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

DENSITIES = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
MASTER = 864


def build_icon() -> None:
    white = c.material("Beyaz", c.WHITE, roughness=0.25, coat=0.6)
    mint = c.material("Nane", "#B9F3EA", roughness=0.3, coat=0.4)
    gold = c.material("Altin", c.GOLD, metallic=0.9, roughness=0.25)

    # Vektör ikondaki çizgi (108 tuval) → 3D; merkez (54,54), y yukarı.
    def p(x, y, z=0.0):
        return ((x - 54) / 10, z, (54 - y) / 10)

    pts = [p(32, 70), p(46, 55), p(57, 64), p(74, 46)]
    c.tube("Cizgi", pts, 0.32, white)
    for i, xyz in enumerate(pts[:-1]):
        c.sphere(f"Dugum{i}", xyz, 0.42, gold if i == 2 else white)
    c.arrow_head("Ok", p(78.5, 41.5), (1, 0, 1), 1.5, white)

    # Arkada yükselen mumlar (derinlik verir)
    for i, (x, h) in enumerate([(36, 1.2), (47, 1.9), (58, 2.6), (69, 3.4)]):
        base_z = (54 - 76) / 10
        c.box(f"Mum{i}", ((x - 54) / 10, 0.9, base_z + h / 2), (0.62, 0.62, h), mint, bevel_w=0.08)


def main() -> None:
    out_dir = os.path.join(c.REPO, "app", "src", "main", "res")
    tmp = os.path.join(c.REPO, "build", "blender")

    # 1) Şeffaf ön yüz: ikonun 66dp güvenli alanında kalması için ortografik kamera 10.8 birim = 108dp.
    c.reset(MASTER, MASTER, samples=96, transparent=True)
    build_icon()
    c.camera((0, -30, 0), (0, 0, 0), ortho_scale=10.8)
    c.studio_lights((0, 0, 0), scale=2.0)
    master = c.render(os.path.join(tmp, "ikon-on-yuz.png"))
    for d, px in DENSITIES.items():
        c.resize_png(master, os.path.join(out_dir, f"mipmap-{d}", "ic_launcher_foreground.png"), px)

    # 2) Play Store: aynı sahne, teal arka plan levhası ile 512px opak.
    c.reset(MASTER, MASTER, samples=96, transparent=False)
    build_icon()
    bg = c.material("Zemin", c.TEAL_DARK, roughness=0.6)
    c.box("Zemin", (0, 3, 0), (14, 0.2, 14), bg)
    c.camera((0.2, -30, -0.3), (0.2, 0, -0.3), ortho_scale=8.2)  # mağaza ikonu: çizim daha büyük
    c.studio_lights((0, 0, 0), scale=2.0)
    store = c.render(os.path.join(tmp, "ikon-store.png"))
    c.resize_png(store, os.path.join(c.REPO, "app", "src", "main", "ic_launcher-playstore.png"), 512)


if __name__ == "__main__":
    main()
