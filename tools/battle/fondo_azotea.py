#!/usr/bin/env python3
"""Fondo de combate de la azotea de la Torre B (el Hind D), a pantalla completa como los demas: de noche, con nevada, la barandilla y el
cielo abierto donde vuela el Hind; a lo lejos, la Torre A sin su antena (ya la ha derribado), con su soporte retorcido humeando. Hecho con
Gemini (work/fondo_azotea/h2.png, la variante 2 aprobada). Las plataformas, las del helipuerto con el borde de hormigon en vez de la pintura
amarilla de la pista.
Uso: python3 tools/battle/fondo_azotea.py   -> game/Graphics/Battlebacks/azotea_bg, _base0, _base1 y _message (la del helipuerto)"""
import shutil, sys
sys.path.insert(0, "tools/battle"); sys.path.insert(0, "tools/gemini"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from backdrop_gemini import art
BB = "game/Graphics/Battlebacks"

def concrete_rim(src, dst):
    """la plataforma del helipuerto, sin el amarillo: su borde, en el gris del hormigon (con la misma luz)"""
    a = np.array(Image.open(src).convert("RGBA")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    yel = (a[..., 3] > 0) & (r > g) & (g > b + 30)
    l = (0.3 * r + 0.59 * g + 0.11 * b)[yel] * 0.78
    a[yel, 0], a[yel, 1], a[yel, 2] = l * 0.86, l * 0.92, l * 1.04
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)

art(Image.open("work/fondo_azotea/h2.png"), 256, 192).convert("RGB").save(f"{BB}/azotea_bg.png")
for k in (0, 1): concrete_rim(f"{BB}/heliport_base{k}.png", f"{BB}/azotea_base{k}.png")
shutil.copy(f"{BB}/heliport_message.png", f"{BB}/azotea_message.png"); print("azotea listo")
