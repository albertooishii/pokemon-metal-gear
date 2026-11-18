#!/usr/bin/env python3
"""REX de combate (el jefe de la base subterranea): su sprite de frente, el andador nuestro (docs/diseno_pendiente.md: gris camuflado, el
canon a la izquierda y el radar redondo a la derecha), de la variante 6 aprobada a tamano de combate (work/gemini/andador_combate/6.png,
con sus pixeles recuperados por grid_sample y sin el fondo: 6_limpio.png). Aqui: a una paleta corta de pixel art (sin tramado: el ruido de
Gemini fuera) y los contornos casi negros, en un acero muy oscuro (nada negro). Su altura en el combate se ajusta con el fondo definitivo
(el autor), con sus metricas, no encogiendolo.
Uso: PYTHONPATH=tools/pilfix python3 tools/rex_combate.py [--install] -> work/capturas/rex_combate.png (y Graphics/Pokemon/Front/REX.png)"""
import sys
import numpy as np
from PIL import Image

SRC = "work/gemini/andador_combate/6_limpio.png"
OUT = "game/Graphics/Pokemon/Front/REX.png"
COLORS = 28                                                     # (la paleta: de sobra para el gris, el acero, el radar y sus luces)
DARK = (34, 38, 44)                                             # (los contornos: acero muy oscuro, nunca negro)

im = Image.open(SRC).convert("RGBA"); a = np.array(im)
on = a[..., 3] > 0
q = Image.fromarray(a[..., :3]).quantize(COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
rgb = np.array(q)
L = rgb @ np.array([0.3, 0.59, 0.11])
rgb[(L < 34) & on] = DARK
out = np.dstack([rgb, np.where(on, 255, 0).astype(np.uint8)])
sprite = Image.fromarray(out.astype(np.uint8), "RGBA")
side = max(sprite.size)                                         # (un solo fotograma cuadrado, con los pies abajo: el Animated Pokemon
sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))              #   System parte la tira en cuadros de su alto)
sq.alpha_composite(sprite, ((side - sprite.width) // 2, side - sprite.height)); sprite = sq
print(f"REX de combate: {sprite.size}, {len(np.unique(out[on][:, :3], axis=0))} colores")
prev = Image.new("RGBA", (sprite.width * 3 + 20, sprite.height * 3 + 20), (70, 80, 90, 255))
prev.alpha_composite(sprite.resize((sprite.width * 3, sprite.height * 3), Image.NEAREST), (10, 10))
prev.save("work/capturas/rex_combate.png")
if "--install" in sys.argv:
    sprite.save(OUT); print("->", OUT)
