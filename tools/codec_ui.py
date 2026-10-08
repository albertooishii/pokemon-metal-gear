#!/usr/bin/env python3
"""Pasa pantallas de interfaz de Essentials al estilo codec (verde monocromo con barrido), conservando la luminosidad
(el texto oscuro sobre fondo claro sigue siendo legible). Parte siempre de tools/orig/UI/.
Uso: codec_ui.py Bag Party ...    (sin argumentos: todas las carpetas de la lista por defecto)"""
import sys, glob, os
import numpy as np
from PIL import Image
RAMP = np.array([(4, 14, 8), (10, 32, 18), (22, 64, 38), (40, 110, 66), (72, 168, 104), (120, 220, 150), (190, 255, 205)], float)
DEFAULT = ["Bag", "Party", "Summary", "Pokedex", "Trainer Card", "Storage", "Load", "Naming", "Mart", "Move Reminder"]
SKIP = ("icon_", "types", "statuses", "cursor_", "shiny", "overlay_hp", "overlay_exp")          # iconos que conservan su color

DARK_FOLDERS = ("Bag", "Party")   # pantallas cuyo texto es claro o lo recoloreamos -> fondos oscuros
INVERT = ("bg", "overlay", "panel", "slider", "scroll", "frame", "box", "window", "sel")   # fondos -> oscuros

def codec(path_in, path_out, invert=False):
    im = Image.open(path_in).convert("RGBA"); a = np.asarray(im).astype(float)
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11) / 255
    if invert: lum = (1 - lum) * 0.7
    t = np.clip(lum, 0, 1) * (len(RAMP) - 1); i0 = np.floor(t).astype(int); i1 = np.minimum(i0 + 1, len(RAMP) - 1); f = (t - i0)[..., None]
    rgb = RAMP[i0] * (1 - f) + RAMP[i1] * f
    if im.height > 64: rgb[1::2] *= 0.9                                   # barrido solo en fondos grandes
    out = np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out).save(path_out)

for d in (sys.argv[1:] or DEFAULT):
    src = f"tools/orig/UI/{d}"
    for f in glob.glob(f"{src}/**/*.[pP][nN][gG]", recursive=True):
        rel = os.path.relpath(f, src)
        if os.path.basename(rel).lower().startswith(SKIP): continue
        dst = f"game/Graphics/UI/{d}/{rel}"; os.makedirs(os.path.dirname(dst), exist_ok=True)
        codec(f, dst, d in DARK_FOLDERS and os.path.basename(rel).lower().startswith(INVERT))
    print("codec:", d)
