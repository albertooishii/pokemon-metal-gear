#!/usr/bin/env python3
"""El foso de metal fundido del alto horno: un autotile animado (4 fotogramas, formato RMXP 96x128 por fotograma) a partir de la lava de
Pokemon Anil (su textura animada y su borde): la lava, recoloreada a metal fundido amarillo (MGS1), con poco contraste (un liquido con
costras); su borde de roca, pasado a acero oxidado (la variante 2, aprobada por el autor el 15-nov-2026; el borde de acero en perspectiva,
descartado: "mejor los originales").
Uso: python3 tools/foso_metal.py -> work/capturas/foso.png y foso.gif (una L sobre un suelo de prueba, para verlo)
     python3 tools/foso_metal.py --install -> work/blocks/Molten metal.png (el builder lo copia a Graphics/Autotiles)"""
import sys
import numpy as np
from PIL import Image

SRC = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/Lava.png"
T = 16                                                                  # casilla, en pixeles de arte (el autotile va a x2)
lava = np.array(Image.open(SRC).convert("RGBA"))[::2, ::2]              # (sus pixeles son dobles: a 1x)
FR = [lava[:, k * 48:(k + 1) * 48] for k in range(4)]                   # 4 fotogramas de 48x64 (3x4 casillas)

def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
REDS = sorted({tuple(p[:3]) for f in FR for p in f.reshape(-1, 4) if p[3] and p[0] > 150 and p[0] > p[1] + 60}, key=lum)
MOLTEN = [(0, (222, 142, 46)), (0.45, (242, 180, 62)), (0.8, (252, 214, 104)), (1, (255, 236, 160))]   # (de la costra al brillo)

def ramp(t):
    for (a, ca), (b, cb) in zip(MOLTEN, MOLTEN[1:]):
        if t <= b: k = (t - a) / max(1e-6, b - a); return tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3))
    return MOLTEN[-1][1]
def steel(c):                                                           # la roca del borde, a acero oxidado: su luz, en gris acero calido
    l = lum(c) / 90.0
    return tuple(int(v) for v in (60 + 70 * l, 54 + 62 * l, 52 + 56 * l))

def frame(f):
    out = f.copy(); ls = [lum(c) for c in REDS]; lo, hi = min(ls), max(ls)
    m = {c: ramp((lum(c) - lo) / max(1, hi - lo)) for c in REDS}
    for y, x in zip(*np.nonzero(f[..., 3])):
        c = tuple(f[y, x, :3]); out[y, x, :3] = m[c] if c in m else steel(c)
    return out
FRAMES = [frame(f) for f in FR]

# --- para verlo: un foso compuesto como en el juego (las cuartas partes de cada casilla, segun sus vecinos: el autotile de RMXP) ---
QUART = {(0, 0): {"c": (16, 32), "i": (32, 0), "v": (0, 32), "h": (16, 16), "o": (0, 16)},
         (1, 0): {"c": (24, 32), "i": (40, 0), "v": (40, 32), "h": (24, 16), "o": (40, 16)},
         (0, 1): {"c": (16, 40), "i": (32, 8), "v": (0, 40), "h": (16, 56), "o": (0, 56)},
         (1, 1): {"c": (24, 40), "i": (40, 8), "v": (40, 40), "h": (24, 56), "o": (40, 56)}}
def compose(cells, fr, W, H):
    img = np.zeros((H * T, W * T, 4), np.uint8)
    for (x, y) in cells:
        for (qx, qy), src in QUART.items():
            dx, dy = (1 if qx else -1), (1 if qy else -1)
            hv, vv, dd = (x + dx, y) in cells, (x, y + dy) in cells, (x + dx, y + dy) in cells
            sx, sy = src["c" if hv and vv and dd else "i" if hv and vv else "v" if vv else "h" if hv else "o"]
            img[y * T + qy * 8:y * T + qy * 8 + 8, x * T + qx * 8:x * T + qx * 8 + 8] = fr[sy:sy + 8, sx:sx + 8]
    return img
def test_floor(W, H):                                                   # (chapa oxidada de prueba, solo para verlo)
    a = np.zeros((H * T, W * T, 4), np.uint8); a[...] = (104, 88, 78, 255)
    a[::T, :] = (82, 68, 60, 255); a[:, ::T] = (82, 68, 60, 255)
    a[3::T, 3::T] = (126, 110, 98, 255); a[3::T, 12::T] = (126, 110, 98, 255)
    return a

if __name__ == "__main__":
    if "--install" in sys.argv:
        sheet = np.concatenate(FRAMES, axis=1)
        Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save("work/blocks/Molten metal.png")
        print("work/blocks/Molten metal.png"); sys.exit()
    W, H = 10, 7
    cells = {(x, y) for x in range(1, 7) for y in range(1, 5)} | {(x, y) for x in range(4, 9) for y in range(4, 6)}   # (una L)
    gif = []
    for fr in FRAMES:
        im = Image.fromarray(test_floor(W, H)); im.alpha_composite(Image.fromarray(compose(cells, fr, W, H)))
        gif.append(im.resize((im.width * 4, im.height * 4), Image.NEAREST).convert("RGB"))
    gif[0].save("work/capturas/foso.png")
    gif[0].save("work/capturas/foso.gif", save_all=True, append_images=gif[1:], duration=250, loop=0)
    print("work/capturas/foso.png y .gif")
