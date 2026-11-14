#!/usr/bin/env python3
"""El Hind D de combate (el jefe de la azotea de la Torre B): su sprite de frente, animado como los de los Pokemon (Animated Pokemon
System: una tira de fotogramas cuadrados), con las palas del rotor girando y un vaiven suave. Parte del dibujo de Gemini sin las palas
(work/gemini/hind_combate/r3.png: la variante C aprobada, redibujada a su tamano de combate, que cabe entera con el rotor entre el borde de arriba y
las barras de tus tres Pokemon; con sus pixeles recuperados por grid_sample) y las palas, las del rotor
principal y las del de cola, se dibujan aqui en cada fotograma. Contornos sin negro: en un tono oscuro de lo que rodean.
Uso: python3 tools/hind_combate.py [--gif salida.gif] [--install]"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw

SRC = "work/gemini/hind_combate/r3_px.png"
OUT = "game/Graphics/Pokemon/Front/HINDD.png"
N = 12                                                          # fotogramas: el rotor avanza STEP grados en cada uno
STEP = 12                                                       # (5 palas: cada 72 grados se repite; 12 x 12 = dos pasadas)
HUB = (99, 80)                                                  # el centro del rotor (la base de las palas, bajo la tapa del buje)
CAP = (97, 77, 102, 79)                                         # la tapa del buje (x0, y0, x1, y1), encima de las palas
MAST = (98, 101)                                                # el mastil (columnas), que se queda
R, RY = 44, 7                                                    # el disco del rotor, en perspectiva (radios en x y en y)
TAIL, TR, TRY = (142, 87), 3, 12                                # el rotor de cola (de canto: casi vertical) y sus radios
TAIL_BOX = (139, 70, 165, 100)                                  # (donde estaban las palas de cola de Gemini)
BLADE = [(42, 47, 44), (86, 95, 88), (128, 138, 130)]           # las palas: contorno, cuerpo y su canto con luz
TIP = (150, 58, 52)                                             # (las puntas del de cola, rojas)
BOB = [0] * 6 + [1] * 6                                         # el vaiven (px de arte, hacia abajo)

def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

def clean(a):
    """los contornos casi negros, en un tono oscuro de lo que tienen al lado; fuera las palas de Gemini y lo que sobra del buje"""
    a = a.copy(); H, W = a.shape[:2]
    on = a[..., 3] > 0
    r, g, b = (a[..., i].astype(int) for i in range(3))
    tan = on & (r - b > 25) & (r > 90) & (g > 0.6 * r)                 # (el arena del fuselaje: no el rojo de las puntas de cola)
    # el rotor de cola de Gemini: lo que no es fuselaje (ni su contorno) en su caja
    bx0, by0, bx1, by1 = TAIL_BOX
    for y in range(by0, by1):
        for x in range(bx0, min(bx1, W)):
            if not on[y, x] or tan[y, x]: continue
            if not tan[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any(): a[y, x] = 0
    # el buje: sin las raices de las palas (lo que hay entre la tapa y el plato oscilante, salvo el mastil)
    for y in range(CAP[3] + 1, HUB[1] + 5):
        for x in range(HUB[0] - 16, HUB[0] + 17):
            if not MAST[0] <= x <= MAST[1]: a[y, x] = 0
    on = a[..., 3] > 0
    out = a.copy()
    for y, x in zip(*np.where(on)):
        c = a[y, x, :3].astype(int)
        if max(c) >= 45: continue
        nb = [a[j, i, :3].astype(int) for j in range(max(0, y - 2), min(H, y + 3)) for i in range(max(0, x - 2), min(W, x + 3))
              if a[j, i, 3] and max(a[j, i, :3]) >= 70]
        base = np.median(nb, axis=0) if nb else np.array([110, 85, 60])
        out[y, x, :3] = np.clip(base * 0.33, 0, 255).astype(np.uint8)
    return out

def blade(d, x0, y0, x1, y1, w=1):
    """una pala de (x0, y0) a (x1, y1): su contorno, el cuerpo y el canto de arriba con luz"""
    d.line((x0, y0, x1, y1), fill=BLADE[0] + (255,), width=w + 2)
    d.line((x0, y0, x1, y1), fill=BLADE[1] + (255,), width=w)
    d.line((x0, y0 - 1, x1, y1 - 1), fill=BLADE[2] + (255,), width=1) if abs(x1 - x0) > abs(y1 - y0) else None

def frame(body, cap, k):
    im = Image.new("RGBA", body.size, (0, 0, 0, 0)); im.alpha_composite(body)
    d = ImageDraw.Draw(im)
    hx, hy = HUB
    tips = [(hx + R * math.cos(math.radians(k * STEP + 72 * i)), hy + RY * math.sin(math.radians(k * STEP + 72 * i))) for i in range(5)]
    for tx, ty in sorted(tips, key=lambda t: t[1]):              # (de las de atras a las de delante)
        blade(d, round(hx), round(hy), round(tx), round(ty), 2 if ty > hy else 1)
    im.alpha_composite(cap)                                      # la tapa del buje, encima de las palas
    cx, cy = TAIL
    for i in range(3):                                           # el rotor de cola: tres palas, deprisa
        t = math.radians(k * 50 + 120 * i); ex, ey = round(cx + TR * math.cos(t)), round(cy + TRY * math.sin(t))
        d.line((cx, cy, ex, ey), fill=BLADE[0] + (255,), width=3); d.line((cx, cy, ex, ey), fill=BLADE[2] + (255,), width=1)
        mx, my = round(cx + (TR * 0.8) * math.cos(t)), round(cy + (TRY * 0.8) * math.sin(t))
        d.line((mx, my, ex, ey), fill=TIP + (255,), width=1)
    d.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=BLADE[0] + (255,)); d.point((cx, cy), fill=BLADE[2] + (255,))
    return im

def build():
    a = np.array(Image.open(SRC).convert("RGBA"))
    a = clean(a)
    body = Image.fromarray(a)
    x0_, y0_, x1_, y1_ = CAP; capm = np.zeros_like(a); capm[y0_:y1_ + 1, x0_:x1_ + 1] = a[y0_:y1_ + 1, x0_:x1_ + 1]; cap = Image.fromarray(capm)
    bb = body.getbbox(); x0, x1 = min(bb[0], HUB[0] - R) - 2, max(bb[2], HUB[0] + R) + 2; top = int(HUB[1] - RY) - 2; bot = bb[3] + 1   # (lo que ocupa: del rotor a las ruedas)
    S = max(x1 - x0, bot - top + 1)
    frames = []
    for k in range(N):
        f = frame(body, cap, k).crop((x0, top, x0 + S, top + S))
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g.alpha_composite(f, (0, S - (bot - top) - 1 + BOB[k] - 1)); frames.append(g)
    return frames

if __name__ == "__main__":
    fr = build(); S = fr[0].width
    strip = Image.new("RGBA", (S * len(fr), S), (0, 0, 0, 0))
    for i, f in enumerate(fr): strip.alpha_composite(f, (i * S, 0))
    if "--gif" in sys.argv:
        out = sys.argv[sys.argv.index("--gif") + 1]; z = 3
        gs = []
        for f in fr:
            g = Image.new("RGBA", (S * z, S * z), (58, 66, 84, 255)); g.alpha_composite(f.resize((S * z, S * z), Image.NEAREST)); gs.append(g.convert("RGB"))
        gs[0].save(out, save_all=True, append_images=gs[1:], duration=45, loop=0)
        print("gif:", out, S, "px")
    if "--install" in sys.argv:
        strip.save(OUT); print("instalado", OUT, strip.size)
