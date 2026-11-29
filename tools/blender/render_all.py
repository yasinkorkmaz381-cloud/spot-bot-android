"""Tüm Blender çıktılarını yeniden üretir: ikon, ana ekran görseli, 3D backtest grafiği.

    pip install bpy==5.3.0   # Python 3.13; ya da Blender 5.x kurulu ise: blender -b -P tools/blender/render_all.py
    python3 tools/blender/render_all.py [icon|hero|backtest ...]
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import backtest3d  # noqa: E402
import hero  # noqa: E402
import icon  # noqa: E402

JOBS = {"icon": icon.main, "hero": hero.main, "backtest": backtest3d.main}


def main(argv: list[str]) -> None:
    # `blender -b -P betik.py -- icon` biçiminde argümanlar "--" sonrasındadır.
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    names = [a for a in argv if a in JOBS] or list(JOBS)
    for name in names:
        print(f"[blender] {name}")
        JOBS[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
