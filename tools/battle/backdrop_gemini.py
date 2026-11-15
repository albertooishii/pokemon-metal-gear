#!/usr/bin/env python3
"""Fondos de combate generados con Gemini (estilo Pokemon Blanco/Negro) -> formato de Essentials, a la escala de
pixel del juego (arte a la mitad, ampliado x2): <zona>_bg 512x288, <zona>_base1 256x128 (rival) y
<zona>_base0 512x64 (jugador). La franja de mensajes la tapa la interfaz de combate y no se toca.
Uso: python3 tools/battle/backdrop_gemini.py zona fondo.png base.png [carpeta_salida]"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, "tools/gemini")
from extract_figures import mask_of, pixelate

def art(img, w, h):
    """Reduce a w x h pixeles de arte (color mayoritario por bloque) y amplia x2"""
    p = pixelate(img.convert("RGBA"), w / img.width).resize((w, h), Image.NEAREST)
    return p.resize((w * 2, h * 2), Image.NEAREST)

def base(src, w, h):
    im = Image.open(src).convert("RGBA"); a = np.asarray(im).copy(); a[..., 3] = np.where(mask_of(im), 255, 0)
    r, g, b = [a[..., c].astype(int) for c in range(3)]
    a[(r - g > 20) & (b - g > 20) & (abs(r - b) < 40), 3] = 0                  # borde mezclado con el magenta
    f = Image.fromarray(a); f = f.crop(f.getbbox())
    return art(f, w // 2, h // 2)

def build(zone, bg_src, base_src, out="game/Graphics/Battlebacks"):
    os.makedirs(out, exist_ok=True)
    art(Image.open(bg_src), 256, 144).save(f"{out}/{zone}_bg.png")
    b1 = Image.new("RGBA", (256, 128), (0, 0, 0, 0)); o = base(base_src, 212, 48); b1.alpha_composite(o, ((256 - o.width) // 2, 64 - o.height // 2))
    b1.save(f"{out}/{zone}_base1.png")
    b0 = Image.new("RGBA", (512, 64), (0, 0, 0, 0)); o = base(base_src, 392, 56); b0.alpha_composite(o, ((512 - o.width) // 2, 32 - o.height // 2))
    b0.save(f"{out}/{zone}_base0.png")
    import shutil                                                                # (y su franja de mensajes: la misma en todas las zonas, la del Helipuerto)
    shutil.copy("game/Graphics/Battlebacks/heliport_message.png", f"{out}/{zone}_message.png")

if __name__ == "__main__":
    build(*sys.argv[1:4], *(sys.argv[4:5] or []))
