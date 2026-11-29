"""Ana ekran üst görseli: altın coin + yükselen/düşen 3D mum çubukları, şeffaf zemin.

Çıktı: app/src/main/res/drawable-nodpi/hero_3d.png (açık ve koyu temada çalışır).
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

import bpy  # noqa: E402

# (gövde alt, gövde üst, fitil alt, fitil üst) — kırılım + retest + devam düzeni
CANDLES = [
    (0.6, 1.0, 0.4, 1.2), (1.0, 0.8, 0.6, 1.1), (0.8, 1.3, 0.7, 1.4), (1.3, 1.9, 1.2, 2.1),
    (1.9, 1.6, 1.4, 2.0), (1.6, 2.4, 1.5, 2.6), (2.4, 3.0, 2.3, 3.2),
]


def coin(gold, dark_gold, white) -> None:
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.35, depth=0.28, location=(0, 0, 0))
    disc = bpy.context.active_object
    disc.name = "Coin"
    c.bevel(disc, 0.05, segments=5)
    c.smooth(disc)
    c.assign(disc, gold)
    # Kenar tırtıkları
    bpy.ops.mesh.primitive_torus_add(major_radius=1.36, minor_radius=0.05, major_segments=96, location=(0, 0, 0))
    rim = bpy.context.active_object
    c.smooth(rim)
    c.assign(rim, dark_gold)
    # Yüzdeki iç halka ve kabartma ok
    bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.035, major_segments=96, location=(0, 0, 0.15))
    c.smooth(bpy.context.active_object)
    c.assign(bpy.context.active_object, dark_gold)
    pts = [(-0.65, -0.35, 0.17), (-0.2, 0.1, 0.17), (0.15, -0.15, 0.17), (0.55, 0.3, 0.17)]
    c.tube("CoinCizgi", pts, 0.07, white)
    c.arrow_head("CoinOk", (0.72, 0.47, 0.17), (1, 1, 0), 0.34, white).scale = (1, 1, 0.35)
    for o in [obj for obj in bpy.data.objects if obj.type in {"MESH", "CURVE"}]:
        o.select_set(False)


def main() -> None:
    c.reset(1000, 380, samples=96, transparent=True)
    gold = c.material("Altin", c.GOLD, metallic=1.0, roughness=0.22)
    dark_gold = c.material("KoyuAltin", "#B9832A", metallic=1.0, roughness=0.3)
    white = c.material("Beyaz", c.WHITE, roughness=0.2, coat=0.6)
    up = c.material("Yukselis", c.TEAL, roughness=0.25, coat=0.5)
    down = c.material("Dusus", c.RED, roughness=0.25, coat=0.5)

    # Coin sol tarafta, kameraya doğru eğik ve hafif dönmüş
    coin(gold, dark_gold, white)
    group = [o for o in bpy.data.objects]
    pivot = bpy.data.objects.new("CoinPivot", None)
    bpy.context.collection.objects.link(pivot)
    for o in group:
        o.parent = pivot
    pivot.location = (-3.0, 0, 1.6)
    pivot.rotation_euler = (math.radians(72), math.radians(-14), math.radians(-28))

    # Mumlar sağda; ilk direnç seviyesi ince çizgi
    for i, (o, cl, lo, hi) in enumerate(CANDLES):
        x = -0.6 + i * 0.72
        mat = up if cl >= o else down
        body_lo, body_hi = min(o, cl), max(o, cl)
        c.box(f"Govde{i}", (x, 0, (body_lo + body_hi) / 2), (0.42, 0.42, max(body_hi - body_lo, 0.08)), mat, bevel_w=0.05)
        c.box(f"Fitil{i}", (x, 0, (lo + hi) / 2), (0.07, 0.07, hi - lo), mat)
    level = c.material("Seviye", c.GOLD, roughness=0.4, emission=1.5)
    c.box("Direnc", (1.55, 0, 1.6), (5.4, 0.03, 0.03), level)

    c.camera((0.0, -17, 3.0), (0.0, 0, 1.6), lens=60)
    c.studio_lights((0, 0, 1.5), scale=1.6)
    c.render(os.path.join(c.REPO, "app", "src", "main", "res", "drawable-nodpi", "hero_3d.png"))


if __name__ == "__main__":
    main()
