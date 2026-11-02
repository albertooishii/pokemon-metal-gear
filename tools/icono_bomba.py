#!/usr/bin/env python3
"""Icono de la Bomba con temporizador (objeto clave: la que Ocelot esconde en el equipo de Snake, MGS1), sacado del del C4 (el mismo
bloque de explosivo, 24x24 de arte, x2), con un temporizador de pantalla oscura y cifras rojas. Tres versiones:
  A: el detonador de arriba cambiado por el temporizador (sin antena)
  B: el temporizador sujeto al frente del bloque (sin detonador ni antena)
  C: como B, pero conserva el detonador con su antena
Salida: work/capturas/icono_bomba.png (las tres) y work/iconos/bomba_<v>.png; --install <v>: Graphics/Items/TIMEBOMB.png
Uso: python3 tools/icono_bomba.py [--install A]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
C4 = Image.open("game/Graphics/Items/C4.png").convert("RGBA").resize((24, 24), Image.NEAREST)
O = (36, 39, 45)                                                    # contorno del aparato (el del detonador del C4)
P, PL = (58, 62, 70), (84, 90, 102)                                 # su pantalla, oscura (y el canto de arriba, con luz)
RED, RD = (240, 72, 56), (150, 40, 34)                              # las cifras (y su reflejo apagado)

def put(im, x, y, c): im.putpixel((x, y), c + (255,))

def no_detonator(im):
    """quita el detonador y la antena: lo de encima del bloque, vacio; donde se apoyaba, la tapa del bloque (copiada de su izquierda)"""
    for y in range(0, 7):
        for x in range(12, 24): im.putpixel((x, y), (0, 0, 0, 0))
    for x in range(13, 19): im.putpixel((x, 7), C4.getpixel((x - 5, 7)))
    for x in range(14, 18): im.putpixel((x, 8), C4.getpixel((x - 5, 8)))
    im.putpixel((21, 7), (0, 0, 0, 0))                              # (el pie de la antena)

EIGHT = ["###", "#.#", "###", "#.#", "###"]                         # cifras de LED de 3x5: lo que no esta encendido, apagado (como un 8 tenue)
DIGITS = {"3": ["###", "..#", ".##", "..#", "###"], "0": ["###", "#.#", "#.#", "#.#", "###"]}

def display(im, x0, y0, text="30"):
    """el temporizador: caja con contorno, canto de luz arriba y pantalla oscura con las cifras rojas"""
    w, h = 4 * len(text) + 3, 8
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + h):
            edge = x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1)
            put(im, x, y, O if edge else PL if y == y0 + 1 else P)
    for k, ch in enumerate(text):
        for dy in range(5):
            for dx in range(3):
                c = RED if DIGITS[ch][dy][dx] == "#" else RD if EIGHT[dy][dx] == "#" else None
                if c: put(im, x0 + 2 + (4 * k) + dx, y0 + 2 + dy, c)
    return w

def version(v):
    im = C4.copy()
    if v in "AB": no_detonator(im)
    if v == "A":
        w = display(im, 11, 1)                                      # encima del bloque, donde iba el detonador, con su sombra en la tapa
        for x in range(12, 11 + w):
            r, g, b_, a = im.getpixel((x, 9))
            if a: im.putpixel((x, 9), (int(r * 0.72), int(g * 0.72), int(b_ * 0.72), a))
    else:
        display(im, 5, 11)                                          # al frente, sobre las cinchas
    return im

os.makedirs("work/iconos", exist_ok=True)
vs = {v: version(v) for v in "ABC"}
for v, im in vs.items(): im.resize((48, 48), Image.NEAREST).save(f"work/iconos/bomba_{v}.png")
if "--install" in sys.argv:
    v = sys.argv[sys.argv.index("--install") + 1]
    vs[v].resize((48, 48), Image.NEAREST).save("game/Graphics/Items/TIMEBOMB.png"); print(f"instalado: TIMEBOMB.png ({v})")
# para el autor: las tres a x6 junto al C4, sobre el gris de la mochila
f = ImageFont.truetype("game/Fonts/power clear.ttf", 26)
out = Image.new("RGB", (4 * 170, 200), (200, 204, 210)); d = ImageDraw.Draw(out)
for k, (lab, im) in enumerate([("C4 (el de ahora)", C4)] + [(v, im) for v, im in vs.items()]):
    out.paste(im.resize((144, 144), Image.NEAREST), (k * 170 + 13, 44), im.resize((144, 144), Image.NEAREST))
    d.text((k * 170 + 13, 8), lab, font=f, fill=(40, 40, 48))
out.save("work/capturas/icono_bomba.png"); print("icono_bomba listo")
