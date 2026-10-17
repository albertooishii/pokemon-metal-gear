#!/usr/bin/env python3
"""Las escenas de Blanco/Negro del kit Essentials-BW (KleinStudio: evolucion, eclosion del huevo y Salon de la Fama) en el verde apagado del
codec: sus graficos recoloreados por la luz (como la ficha, el halo de los objetos clave y el fondo de las MO).
Salida: Graphics/UI/BW/ (las usa escenas_bw.rb).
Uso: python3 tools/bw_escenas.py"""
import os
from PIL import Image
K = "referencias/essentials_bw/repo/Graphics/Pictures/"
OUT = "game/Graphics/UI/BW/"
def codec(im, k=1.0):
    im = im.convert("RGBA"); l = im.convert("L"); a = im.getchannel("A")
    return Image.merge("RGBA", (l.point(lambda v: int(min(255, v * 0.50 * k))), l.point(lambda v: int(min(255, v * 0.80 * k))), l.point(lambda v: int(min(255, v * 0.74 * k))), a))
def band(name):                                                         # (la franja animada: oscura arriba y clara abajo; lo blanco, igual)
    im = Image.open(K + name).convert("RGBA"); l = im.convert("L")
    out = codec(im, 1.25); px, lp = out.load(), l.load()
    for y in range(im.height):
        for x in range(im.width):
            if lp[x, y] > 236: px[x, y] = (238, 246, 244, 255)
    return out
files = {"evo_band": band("Evolution.png"), "hatch_band": band("EggHatch/hatchbg.png")}
for n in ("light", "hallbars", "BG"):
    files["fame_" + n] = codec(Image.open(K + "HallOfFame/" + n + ".png"))
for t in ("BUG", "DARK", "DRAGON", "ELECTRIC", "FIGHTING", "FIRE", "FLYING", "GHOST", "GRASS", "GROUND", "ICE", "NORMAL", "POISON",
          "PSYCHIC", "ROCK", "STEEL", "WATER"):                         # (el simbolo de su tipo, detras: con su color, apagado)
    im = Image.open(K + f"HallOfFame/{t}.png").convert("RGBA"); g = im.convert("L").convert("RGBA")
    m = Image.blend(im, g, 0.5); m.putalpha(im.getchannel("A")); files["fame_type_" + t] = m
files["fame_bars"] = codec(Image.open("game/Graphics/UI/Hall of Fame/bars.png"))   # (las barras del Salon en el PC, de v21.1)
os.makedirs(OUT, exist_ok=True)
for n, im in files.items(): im.save(OUT + n + ".png")
print("escenas listas")
