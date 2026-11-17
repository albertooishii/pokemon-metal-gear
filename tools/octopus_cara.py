#!/usr/bin/env python3
"""El falso Jefe DARPA sin la mascara (el recuerdo de Raven al morir, b1_events.rb: raven_flash): el cuerpo tumbado de siempre
(Characters/anderson_down) con la cara de debajo, una propia nuestra (el autor: un hombre blanco con poco pelo): la piel, palida (tambien
la mano) y el pelo, casi todo calva. Variantes: A, con un cerco de pelo en la nuca; B, rapado. Se trabaja a pixel de arte (2x2).
Uso: PYTHONPATH=tools/pilfix python3 tools/octopus_cara.py [--install A|B] (vista previa en work/capturas/octopus_cara.png; con --install,
Graphics/Characters/octopus_down.png)"""
import sys
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = "game/Graphics/Characters/anderson_down.png", "game/Graphics/Characters/octopus_down.png"
FW, FH = 96, 64                                       # (un fotograma; los 16 son iguales)
HEAD_X = 23                                           # (la cabeza: a la izquierda de esta columna de arte)
SKIN = [(250, 214, 184), (232, 186, 154), (196, 142, 116), (150, 100, 84)]   # luz, media, sombra, oscura (palida, de B/N)
FRINGE = [(168, 140, 116), (132, 106, 88)]            # el poco pelo (castano claro, con su sombra)
STUBBLE = (190, 162, 138)

def art(im):                                          # (de 2x2 a pixel de arte)
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)

def skin_tier(c):
    r, g, b = c[:3]
    if r >= 145: return 0
    if r >= 120: return 1
    if r >= 95: return 2
    return 3

def is_skin(c):
    r, g, b, a = c
    return a > 0 and r > g > b and r - b > 25 and 70 <= r <= 210

def recolor(frame, variant):
    a = art(frame); px = a.load(); w, h = a.size
    edge = lambda x, y: any(not (0 <= x + dx < w and 0 <= y + dy < h) or px[x + dx, y + dy][3] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    hair = [(x, y) for y in range(h) for x in range(HEAD_X) if px[x, y][3] > 0 and max(px[x, y][:3]) < 50 and not edge(x, y)]
    hx0 = min((x for x, _ in hair), default=0)
    ys = [y for _, y in hair]; ytop = min(ys, default=0); ybot = max(ys, default=1)
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if is_skin(c): px[x, y] = SKIN[skin_tier(c)] + (255,)
    for x, y in hair:
        k = (y - ytop) / max(ybot - ytop, 1)                         # (de arriba, con luz, a abajo, en sombra)
        scalp = SKIN[0] if k < 0.35 else SKIN[1] if k < 0.75 else SKIN[2]
        if variant == "A" and x <= hx0 + 1:                          # (el cerco de la nuca)
            px[x, y] = FRINGE[0 if k < 0.5 else 1] + (255,)
        elif variant == "B" and (x + y) % 2 == 0:                    # (rapado: la sombra del pelo, salteada)
            px[x, y] = STUBBLE + (255,)
        else:
            px[x, y] = scalp + (255,)
    return a.resize((FW, FH), Image.NEAREST)

def sheet(variant):
    src = Image.open(SRC).convert("RGBA")
    f = recolor(src.crop((0, 0, FW, FH)), variant)
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    for r in range(src.height // FH):
        for c in range(src.width // FW): out.alpha_composite(f, (c * FW, r * FH))
    return out

if __name__ == "__main__":
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]
        sheet(v).save(OUT); print(f"instalado {OUT} ({v})")
    else:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        items = [("Original", Image.open(SRC).convert("RGBA").crop((0, 0, FW, FH)))] + [(f"{v}", sheet(v).crop((0, 0, FW, FH))) for v in "AB"]
        k = 5; out = Image.new("RGB", (len(items) * FW * k, FH * k + 40), (96, 100, 104)); d = ImageDraw.Draw(out)
        for i, (name, im) in enumerate(items):
            bg = Image.new("RGBA", im.size, (150, 140, 120, 255)); bg.alpha_composite(im)
            out.paste(bg.convert("RGB").resize((FW * k, FH * k), Image.NEAREST), (i * FW * k, 40))
            d.text((i * FW * k + 12, 8), name, fill=(245, 245, 245), font=font)
        out.save("work/capturas/octopus_cara.png"); print("work/capturas/octopus_cara.png")
