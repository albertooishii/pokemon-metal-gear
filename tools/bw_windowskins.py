#!/usr/bin/env python3
"""Marcos de texto de Blanco/Negro a partir del kit Essentials-BW (referencias/essentials_bw/kit/Graphics/Windowskins):
bwtextskin (80x80, formato antiguo) -> "speech bw" (96x48, formato de dialogo de v21) por 9-slice;
choices (48x48) -> "choice bw". Uso: python3 tools/bw_windowskins.py"""
from PIL import Image
K = "referencias/essentials_bw/kit/Graphics/Windowskins/"
OUT = "game/Graphics/Windowskins/"

def nine(src, w, h, c):
    """Reescala por 9 partes: esquinas cxc intactas, bordes y centro estirados (vecino mas cercano)"""
    sw, sh = src.size; out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [(0, c, 0, c), (c, sw - c, c, w - c), (sw - c, sw, w - c, w)]
    ys = [(0, c, 0, c), (c, sh - c, c, h - c), (sh - c, sh, h - c, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out

speech = Image.open(K + "bwtextskin.png").convert("RGBA")
speech = speech.crop(speech.getbbox())                       # la caja redondeada (60x60)
nine(speech, 96, 48, 12).save(OUT + "speech bw.png")
Image.open(K + "choices.png").convert("RGBA").save(OUT + "choice bw.png")
print("speech bw / choice bw listos")
