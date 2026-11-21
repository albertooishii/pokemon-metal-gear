#!/usr/bin/env python3
"""REX de combate (el jefe de la base subterranea): fiel al Metal Gear REX original de MGS1 en estilo Pokemon B/N (variante 3 aprobada de
work/gemini/rex_nuevo/3.png, con sus pixeles exactos recuperados por grid_sample a bloque 10 -> 99x99). Paleta corta de pixel art y
contornos en acero muy oscuro (nada negro). Su altura en el combate se ajusta con el fondo definitivo, con sus metricas.
Uso: PYTHONPATH=tools/pilfix python3 tools/rex_combate.py [--install] -> work/capturas/rex_combate.png (y Graphics/Pokemon/Front/REX.png)"""
import sys
sys.path.insert(0, "tools/gemini")
import numpy as np
from PIL import Image
import grid_sample

SRC = "work/gemini/rex_nuevo/3.png"
OUT = "game/Graphics/Pokemon/Front/REX.png"
COLORS = 28
DARK = (30, 34, 38)

if __name__ == "__main__":
    im, _ = grid_sample.sample(SRC, block=10.0)
    a = np.asarray(im).copy()
    r, g, b, al = [a[..., c].astype(int) for c in range(4)]
    mag = (al > 0) & (r - g > 15) & (b - g > 15) & (np.abs(r - b) < 55)
    a[mag & (np.maximum(r, b) < 120), :3] = DARK
    a[mag & (np.maximum(r, b) >= 120), 3] = 0
    on = a[..., 3] > 0
    mean_col = tuple(int(v) for v in a[on][:, :3].mean(axis=0))
    rgb_in = a[..., :3].copy()
    rgb_in[~on] = mean_col
    q = Image.fromarray(rgb_in).quantize(COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    rgb = np.array(q)
    L = rgb @ np.array([0.3, 0.59, 0.11])
    rgb[(L < 34) & on] = DARK
    out = np.dstack([rgb, np.where(on, 255, 0).astype(np.uint8)])
    sprite = Image.fromarray(out, "RGBA")
    ys, xs = np.nonzero(on)
    crop = sprite.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    side = max(crop.size) + 2
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.alpha_composite(crop, ((side - crop.width) // 2, side - crop.height))
    print(f"REX de combate: {sq.size}, {len(np.unique(out[on][:, :3], axis=0))} colores")
    prev = Image.new("RGBA", (sq.width * 3 + 20, sq.height * 3 + 20), (70, 80, 90, 255))
    prev.alpha_composite(sq.resize((sq.width * 3, sq.height * 3), Image.NEAREST), (10, 10))
    prev.save("work/capturas/rex_combate.png")
    if "--install" in sys.argv:
        sq.save(OUT); print("->", OUT)
