#!/usr/bin/env python3
"""La ladera del final (mapa 136; nuestro: el trineo de los Sawsbuck en lugar de la motonieve de MGS1; boceto aprobado
work/planos/ladera_plano.py): nieve que baja recta entre dos bosques de pinos nevados (los del campo nevado, tools/blocks/pino.py), con el
centro despejado para el trineo (sus surcos los deja el al pasar: MGSled) y alguna roca. Unida sin carga por abajo a la llanura de la salida (mapa 133,
bajo lo que se pisa de ella: tools/ladera.rb). Todo se repite cada LOOP filas (la nieve, los pinos y las rocas), para que el tramo
del bucle de los creditos (MGSled, trineo.rb) case sin costuras; las primeras filas, sin pinos, empalman con la llanura.
Salida en work/blocks/: ladera_blocks.json, ladera_points.json y la vista previa (work/capturas/ladera_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/ladera_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT, hexc
from paintlib import dither_levels, rng
from nieve import periodic, ramp
from pino import pine

W, H, LOOP, CLEAR = 33, 40, 12, 4                                               # (el ancho: lo que se pisa de la llanura y 3 mas, para que el
#                                                                                  camino quede centrado en el trineo; el tramo que se repite; filas sin pinos)
SH = 3                                                                          # (todo, 3 columnas a la derecha: el trineo baja por la 22, no por la
#                                                                                  19 de antes de los margenes de 8 columnas de la salida: el autor)
LOOP_ROWS = (16, 16 + LOOP)                                                     # (el tramo del bucle: de la fila 16 a la 27)
TRACK = (20, 24)                                                                # (la pista del trineo: sus columnas, alrededor de la 22,
#                                                                                  donde baja (el sitio del trineo en la llanura, MGSled); la camara
#                                                                                  ve de la columna 14 y media a la 30 y media, con el hueco centrado)
F = Floor(W, H)
# la nieve, con su textura en un periodo que divide el del bucle (LOOP filas = 192 px): la de nieve.SNOW, a 64 px
P = 64
SN = ramp("#b4c1d6", "#c2cee0", "#cfd9e8", "#dbe3ef")[dither_levels(0.2 + periodic(P, 2, ((7, 1.0), (2, 0.25))) * 0.6, 4, 0.35)].copy()
sp = rng(3).random((P, P)); SN[sp > 0.993] = hexc("#f2f6fb")[:3]; SN[sp < 0.006] = hexc("#a3b1c8")[:3]
F.G[:] = np.tile(SN, (F.AH // P + 1, F.AW // P + 1, 1))[:F.AH, :F.AW]
# (los surcos del trineo no van en el mapa: los va dejando el al pasar, MGSled.trail)
# los pinos, a los dos lados, sueltos y a distintas alturas (nada de filas iguales), en un patron que se repite cada LOOP filas: (columna, fila
# de su base dentro del tramo); el lado derecho, distinto del izquierdo
LEFT = [(x + SH, y) for x, y in [(5, 0), (8, 1), (11, 2), (6, 3), (9, 5), (5, 6), (12, 7), (7, 8), (10, 9), (5, 10), (8, 11), (13, 4)]]
RIGHT = [(x + SH, y) for x, y in [(28, 0), (26, 1), (27, 3), (25, 4), (28, 5), (26, 6), (24, 8), (27, 8), (25, 10), (27, 11)]]
pines = [(x, y) for y in range(CLEAR + 2, H + 2) for x, r in LEFT + RIGHT if y % LOOP == r]
for x, y in sorted(pines, key=lambda p: p[1]):                                  # (de arriba abajo: los de delante, encima)
    if y < H: pine(F, x, y)
# rocas sueltas en la nieve (pocas, al borde de la pista), tambien en el patron
ROCK_LAYER = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0))                    # (las rocas tambien aparte: el suelo del modo 7, sin pinos)
def snow_rock(cx, cy, r, seed):
    for d in (F.d, ImageDraw.Draw(ROCK_LAYER)): _rock(d, cx, cy, r, seed)
def _rock(d, cx, cy, r, seed):
    g = rng(seed).random(16)
    ang = np.linspace(0, 2 * np.pi, 9)[:-1] + g[:8] * 0.35; rad = r * (0.78 + 0.3 * g[8:16])
    pts = [(cx + np.cos(a) * rr, cy + np.sin(a) * rr * 0.75) for a, rr in zip(ang, rad)]
    d.ellipse((cx - r + 3, cy + r * 0.3, cx + r + 6, cy + r * 0.75 + 4), fill=(24, 34, 58, 70))
    d.polygon(pts, fill=F.C("#2c3548")); d.polygon([(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9 - 1) for x, y in pts], fill=F.C("#46536e"))
    top = [(cx + (x - cx) * 0.82, cy - r * 0.2 + (y - cy) * 0.5) for x, y in pts]
    d.polygon(top, fill=F.C("#eef3f9")); d.line(top[4:7], fill=F.C("#c3cddb"), width=1)
ROCKS = [(x + SH, y, r) for x, y, r in [(15, 6, 8), (23, 2, 7), (16, 10, 6)]]                                                 # (columna, fila en el tramo, radio)
for k, (x, yb, r) in enumerate(ROCKS):
    for y in range(yb, H, LOOP):
        if y >= CLEAR: snow_rock(x * A + 8, y * A + 8, r, 900 + k); F.blocked.add((x, y))
WALK = cells(0, 0, W - 1, H - 1) - F.blocked
assert all((x, y) in WALK for x in range(TRACK[0], TRACK[1] + 1) for y in range(H)), "la pista, libre"
n = F.save("ladera", "Shadow Moses Snow Slope", WALK)
json.dump({"loop": list(LOOP_ROWS), "track": list(TRACK), "w": W, "h": H, "pines": LEFT + RIGHT, "period": LOOP, "first_pine": CLEAR + 2},
          open(OUT + "ladera_points.json", "w"))
# el suelo sin los pinos (con sus sombras y las rocas), a la escala del juego: el del modo 7 de los creditos (tools/modo7.py, MGSled)
suelo = Image.fromarray(F.G).convert("RGBA"); suelo.alpha_composite(ROCK_LAYER)
suelo.convert("RGB").resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(OUT + "ladera_suelo.png")
Image.open(OUT + "ladera_preview.png").save("work/capturas/ladera_mapa.png")
# comprobacion del bucle: al saltar LOOP filas atras (de la fila LOOP_ROWS[1] a la LOOP_ROWS[0]), lo que se ve en pantalla alrededor del
# trineo (6 filas por encima y por debajo) es identico: sin costura
pv = np.asarray(Image.open(OUT + "ladera_preview.png").convert("RGB")); s = 2 * A
a_, b_ = pv[(LOOP_ROWS[0] - 6) * s:(LOOP_ROWS[0] + 7) * s], pv[(LOOP_ROWS[1] - 6) * s:(LOOP_ROWS[1] + 7) * s]
print(f"ladera: {n} baldosas; el tramo del bucle {'casa' if (a_ == b_).all() else 'NO casa'} con el de encima")
