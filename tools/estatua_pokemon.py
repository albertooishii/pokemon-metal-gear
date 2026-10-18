#!/usr/bin/env python3
"""Estatuas de Pokemon (Sala del Comandante): el fotograma de frente de su sprite de mapa (Graphics/Characters/Followers, estilo HGSS),
pasado a piedra: su luz y sus sombras en la rampa de un material (marmol crema o piedra gris), con el contorno en el tono mas oscuro del
propio material (nada negro). Salida: work/estatuas/<POKEMON>_<material>.png (pixeles de arte).
Uso: python3 tools/estatua_pokemon.py MEWTWO ALAKAZAM ...   (o importar stone())"""
import os, sys
from PIL import Image

RAMPS = {"marmol": ["#5e5446", "#8a7c66", "#b5a78c", "#d6cbb2", "#ece4d0"],
         "piedra": ["#3d4246", "#5f666b", "#858c90", "#aab0b2", "#cdd1d1"]}

def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def front(pk):
    im = Image.open(f"game/Graphics/Characters/Followers/{pk}.png").convert("RGBA")
    f = im.crop((0, 0, im.width // 4, im.height // 4)); f = f.resize((f.width // 2, f.height // 2), Image.NEAREST)   # (a pixeles de arte)
    return f.crop(f.getbbox())

def stone(pk, material="marmol"):
    f = front(pk); ramp = [hexc(c) for c in RAMPS[material]]; px = f.load()
    lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    vals = sorted(lum(px[x, y]) for x in range(f.width) for y in range(f.height) if px[x, y][3])
    cut = [vals[int(len(vals) * q)] for q in (0.12, 0.35, 0.6, 0.85)]               # (por su propio reparto de luces: se ve el volumen)
    for y in range(f.height):
        for x in range(f.width):
            c = px[x, y]
            if c[3]: px[x, y] = ramp[sum(lum(c) > t for t in cut)] + (255,)
    return f

if __name__ == "__main__":
    os.makedirs("work/estatuas", exist_ok=True)
    for pk in sys.argv[1:]:
        for m in RAMPS: stone(pk, m).save(f"work/estatuas/{pk}_{m}.png")
    print("estatuas listas")
