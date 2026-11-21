#!/usr/bin/env python3
"""El hangar de REX (MGS1, cap. 24-25; boceto aprobado work/planos/hangar_rex_plano.py, del mapa de VGCartography 10 Underground Base): la nave
grande a la que sube REX en su plataforma desde la base. De arriba abajo:
  - el muro del fondo (8 filas): tres naves con su persiana de lamas y sus vigas en X, separadas por pilares con su fluorescente;
  - la plataforma de REX (el ascensor, octogonal, con su franja de aviso) y el circulo pintado alrededor; REX no va en las baldosas: lo pone
    su evento como grafico aparte (para sus escenas, su version destrozada y el diseno definitivo, sin rehacer el mapa);
  - el suelo de planchas con sus dos franjas claras y la transversal, y una rejilla verde a lo largo de cada muro (las del original);
  - las seis parejas de bidones de PELIGRO, las dos cajas apiladas y, en el muro izquierdo, el saliente de Gray Fox;
  - abajo a la derecha, la salida a la ruta de escape (Floor.side_exit; su corredera, door_side, la pone su evento).
Salida en work/blocks/: tileset, hangar_rex_blocks.json, hangar_rex_points.json y la vista previa (work/capturas/hangar_rex_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/hangar_rex_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sotano import Floor, A, cells, OUT, lerp, hexc, SLAB
from hangar_rooms import Room
from nieve import drum
import horno as hn
import montacargas as mc

W, H = 32, 32
F = Floor(W, H); R, C = F.R, F.C
FLOOR_C = cells(2, 8, 29, 30)
PLAT = (8, 9, 23, 17)                                                           # la plataforma (casillas x0, y0, x1, y1), octogonal
LANES = cells(8, 19, 8, 30) | cells(23, 19, 23, 30) | cells(2, 19, 29, 19)       # las franjas claras del suelo
GRATES = cells(2, 8, 2, 30) | cells(29, 8, 29, 30)                              # las rejillas verdes de los lados
DRUMS = [(3, 21), (5, 25), (6, 28), (15, 28), (26, 24), (27, 28)]               # cada pareja de bidones: la casilla de la base del de la izquierda
CRATES = (27, 20)                                                               # las dos cajas apiladas (2x2 casillas)
LEDGE = (2, 12)                                                                 # el saliente de Gray Fox (muro izquierdo)
EXIT = (30, 25)                                                                 # la salida (el hueco, en el muro de la derecha: 2x2)
ITEMS = {"ration": (3, 10), "ammo1": (3, 12), "stun": (4, 16), "ammo2": (27, 9), "ammo3": (28, 14), "chaff": (28, 18)}
ARRIVE = (16, 18)                                                               # (donde queda Snake al subir con REX: delante de la plataforma)

# ---------- el suelo ----------
plate = np.clip(SLAB.astype(int) * 1.06 + np.array([0, 4, 9]), 0, 255).astype(np.uint8)     # planchas de acero, azuladas
lane = np.clip(SLAB.astype(int) * 1.28 + np.array([10, 13, 16]), 0, 255).astype(np.uint8)   # (las franjas, mas claras)
grate = np.clip(hn.blue(hn.GRATE).astype(int) * np.array([0.82, 1.04, 0.92]), 0, 255).astype(np.uint8)   # (las rejillas, verdosas)
F.paint(FLOOR_C, plate); F.paint(LANES, lane); F.paint(GRATES, grate)
for x, y in GRATES:                                                             # (la rejilla, hundida: su canto en sombra hacia dentro)
    X = x * A; F.G[y * A:(y + 1) * A, X + (A - 2 if x == 2 else 0):X + (A if x == 2 else 2)] = hexc("#2a3436")
# el circulo pintado alrededor de la plataforma (en el suelo: no tapa a nadie)
g = Image.fromarray(F.G); gd = ImageDraw.Draw(g)
gd.ellipse((5 * A, 8 * A + 6, 27 * A, 20 * A - 2), outline=hexc("#aeb9bd"), width=2)
# la plataforma: octogono algo mas claro, la placa de en medio mas oscura con sus juntas y la franja de aviso del borde
X0, Y0, X1, Y1 = PLAT[0] * A, PLAT[1] * A, (PLAT[2] + 1) * A, (PLAT[3] + 1) * A; c_ = 2 * A
octo = [(X0 + c_, Y0), (X1 - c_, Y0), (X1, Y0 + c_), (X1, Y1 - c_), (X1 - c_, Y1), (X0 + c_, Y1), (X0, Y1 - c_), (X0, Y0 + c_)]
gd.polygon(octo, fill=hexc("#5a666d"))
for k in range(4):                                                              # la franja de aviso: amarillo apagado y gris, en diagonal
    inset = [((px - (X0 + X1) / 2) * (1 - k / 70) + (X0 + X1) / 2, (py - (Y0 + Y1) / 2) * (1 - k / 40) + (Y0 + Y1) / 2) for px, py in octo]
    gd.polygon(inset, outline=hexc("#2a3034"))
F.G = np.array(g)
mask = Image.new("L", (F.AW, F.AH), 0); ImageDraw.Draw(mask).polygon(octo, fill=255)
inner = Image.new("L", (F.AW, F.AH), 0)
ImageDraw.Draw(inner).polygon([((px - (X0 + X1) / 2) * 0.9 + (X0 + X1) / 2, (py - (Y0 + Y1) / 2) * 0.84 + (Y0 + Y1) / 2) for px, py in octo], fill=255)
ring = (np.array(mask) > 0) & ~(np.array(inner) > 0)
yy_, xx_ = np.mgrid[0:F.AH, 0:F.AW]
stripe = ((xx_ + yy_) // 5) % 2 == 0
F.G[ring & stripe] = hexc("#b9a24c"); F.G[ring & ~stripe] = hexc("#33393c")
F.G[(np.array(inner) > 0)] = np.clip(F.G[(np.array(inner) > 0)].astype(int) + 8, 0, 255)
IX0, IY0, IX1, IY1 = 12 * A, 11 * A, 20 * A, 16 * A                            # la placa de en medio (donde apoya REX), con sus juntas
F.G[IY0:IY1, IX0:IX1] = np.array(lerp("#47535a", "#3c474d", 0.5))
for xx in range(IX0, IX1, 2 * A): F.G[IY0:IY1, xx] = hexc("#2c3438"); F.G[IY0:IY1, xx + 1] = hexc("#5c6a71")
for yy in range(IY0, IY1, 2 * A): F.G[yy, IX0:IX1] = hexc("#2c3438"); F.G[yy + 1, IX0:IX1] = hexc("#5c6a71")
F.G[IY0, IX0:IX1] = hexc("#6c7a81"); F.G[IY1 - 1, IX0:IX1] = hexc("#283034")
F.G[IY0:IY1, IX0] = hexc("#6c7a81"); F.G[IY0:IY1, IX1 - 1] = hexc("#283034")
# la junta de la plataforma con el suelo (el ascensor: una ranura oscura alrededor)
F.G[(np.array(mask.filter(ImageFilter.MaxFilter(3))) > 0) & ~(np.array(mask) > 0)] = hexc("#1f262a")
F.blocked |= cells(PLAT[0], PLAT[1], PLAT[2], PLAT[3])

# ---------- el muro del fondo: tres naves (persiana de lamas, vigas en X) y pilares con su fluorescente ----------
F.face(0, W - 1, 7, "steel", top=False, rows=8)
BAYS = [(2, 9), (11, 20), (22, 29)]
for bx0, bx1 in BAYS:
    BX0, BX1 = bx0 * A + 2, (bx1 + 1) * A - 2
    R(BX0, 8, BX1, 7 * A - 4, "#2b3338")                                       # el hueco de la nave, en sombra
    n_ = max(1, round((BX1 - BX0) / (3 * A))); seg = (BX1 - BX0) / n_           # las vigas en X de arriba, en tramos iguales (de canto: luz arriba)
    for i_ in range(n_):
        xx, xe = BX0 + round(i_ * seg), BX0 + round((i_ + 1) * seg)
        F.d.line((xx + 2, 12, xe - 3, 3 * A - 2), fill=C("#6e7a82"), width=3); F.d.line((xe - 3, 12, xx + 2, 3 * A - 2), fill=C("#5a656c"), width=3)
        R(xx, 10, xx + 4, 3 * A + 2, "#7c8890"); R(xx, 10, xx + 1, 3 * A + 2, "#a2adb4")
    R(BX0, 3 * A + 2, BX1, 3 * A + 7, "#7c8890"); R(BX0, 3 * A + 2, BX1, 3 * A + 3, "#a8b3ba")   # el travesano
    for k, yy in enumerate(range(3 * A + 7, 7 * A - 4)):                       # la persiana: lamas, mas oscuras abajo
        col = lerp("#66727a", "#3e484e", k / (4 * A - 12))
        R(BX0 + 3, yy, BX1 - 3, yy + 1, col if (yy - 3 * A) % 4 else lerp("#4a555b", "#2c3439", k / (4 * A - 12)))
    R(BX0 + 3, 7 * A - 8, BX1 - 3, 7 * A - 4, "#2d3539")                         # (su pie, en el suelo)
    for xx in range(BX0 + 3, BX1 - 3):                                           # franja de aviso abajo, apagada
        for k in range(3): F.d.point((xx, 7 * A - 11 + k), fill=C("#9c8a46" if ((xx + k) // 4) % 2 == 0 else "#30363a"))
for px in (10, 21):                                                             # los pilares, por delante de las naves
    PX0, PX1 = px * A, (px + 1) * A
    R(PX0, 0, PX1, 8 * A, "#5c6870"); R(PX0, 0, PX0 + 2, 8 * A, "#89959c"); R(PX1 - 3, 0, PX1, 8 * A, "#3a4449")
    for yy in range(A, 8 * A, 2 * A): R(PX0 + 3, yy, PX1 - 3, yy + 2, "#46525a")
mc.wall_lamps(F, [10 * A + 4, 21 * A + 4], 2 * A)
F.shadow(2 * A, 8 * A, 30 * A, 8)                                               # (la sombra del muro en el suelo)
# los muros de los lados, vistos por arriba (su tapa, hasta lo alto del muro del fondo); abajo, el borde (da a lo oscuro de la base)
F.caps([(0, 1, 0, H - 1), (30, 31, 0, H - 1)])
R(2 * A, 31 * A, 30 * A, 31 * A + 6, "#3e4950"); R(2 * A, 31 * A, 30 * A, 31 * A + 2, "#5a6770")
for k, yy in enumerate(range(31 * A + 6, 32 * A)): R(2 * A, yy, 30 * A, yy + 1, lerp("#2a3236", "#0b0e12", k / (A - 7)))
F.blocked |= cells(2, 31, 29, 31)

# ---------- el saliente de Gray Fox: una repisa de acero que sale del muro izquierdo, en alto ----------
LX0, LX1, LY0 = 2 * A, 3 * A + 8, LEDGE[1] * A - 6
R(LX0, LY0, LX1, LY0 + 14, "#7c8890"); R(LX0, LY0, LX1, LY0 + 2, "#a8b3ba")   # su tapa
for k, yy in enumerate(range(LY0 + 14, LY0 + 26)): R(LX0, yy, LX1, yy + 1, lerp("#4e5a61", "#323b40", k / 11))   # su frente
F.d.line((LX0 + 2, LY0 + 2 * A + 4, LX1 - 4, LY0 + 26), fill=C("#7f8d95"), width=3)                         # (su tornapunta, al muro)
F.d.line((LX0 + 3, LY0 + 2 * A + 5, LX1 - 3, LY0 + 27), fill=C("#3a454c"), width=1)
R(LX0 + A, LY0 + 26, LX1, LY0 + 31, (8, 12, 22, 90))                                                        # (su sombra, en el suelo de debajo)
F.blocked |= {LEDGE, (LEDGE[0], LEDGE[1] + 1)}

# ---------- los bidones de PELIGRO (el bidon del Muelle, en gris, con su franja de aviso) y las cajas ----------
def hazard_drum(x, y):
    tmp = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0))
    X0_, X1_, T_, B_ = x * A + 1, (x + 1) * A - 2, (y - 1) * A + 3, (y + 1) * A - 3
    drum(ImageDraw.Draw(tmp), Floor.C, X0_, X1_, T_, B_)
    a = np.array(tmp).astype(int); al = a[..., 3] > 0
    lum = a[..., :3].mean(axis=2)
    a[..., 0] = np.clip(lum * 1.18 + 8, 0, 255); a[..., 1] = np.clip(lum * 1.2 + 10, 0, 255); a[..., 2] = np.clip(lum * 1.22 + 14, 0, 255)
    ys = range(T_ + (B_ - T_) // 2 - 1, T_ + (B_ - T_) // 2 + 4)               # la franja de aviso, a media altura
    for yy in ys:
        for xx in range(X0_ + 1, X1_):
            if al[yy, xx]: a[yy, xx, :3] = hexc("#b19a48") if ((xx + yy) // 3) % 2 == 0 else hexc("#3a3f42")
    F.obj.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
sh = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0))
for x, y in DRUMS: ImageDraw.Draw(sh).ellipse((x * A + 2, (y + 1) * A - 6, (x + 2) * A, (y + 1) * A + 3), fill=(8, 12, 22, 100))
F.obj.alpha_composite(sh)
for x, y in DRUMS:
    for i in (0, 1): hazard_drum(x + i, y)
    F.blocked |= {(x, y), (x + 1, y)}; F.high |= {(x, y - 1), (x + 1, y - 1)}
F.d = ImageDraw.Draw(F.obj)
Room.wood_crates(F, CRATES[0], CRATES[1], 1, 2, stack=2, cs=28)

# ---------- la salida a la ruta de escape (abajo a la derecha) ----------
F.side_exit(EXIT[0], EXIT[1], plate, left=False, rows=3, w=2, to=plate)   # (a otra sala de dentro: sin felpudo)

WALK = (FLOOR_C - F.blocked) | cells(EXIT[0], EXIT[1], EXIT[0] + 1, EXIT[1] + 1)
def flood(start):
    seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in WALK: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen
seen = flood(ARRIVE)
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
for k, c in ITEMS.items(): assert c in WALK, f"no se llega a {k} {c}"
n = F.save("hangar_rex", "Shadow Moses REX Hangar", WALK)
json.dump({"arrive": list(ARRIVE), "items": {k: list(v) for k, v in ITEMS.items()}, "exit": [[EXIT[0], EXIT[1]], [EXIT[0], EXIT[1] + 1]],
           "door": [EXIT[0] + 1, EXIT[1] + 1], "ledge": list(LEDGE), "drums": [list(d) for d in DRUMS]},
          open(OUT + "hangar_rex_points.json", "w"))
im = Image.fromarray(F.G).convert("RGBA")
for layer in (F.obj, F.up, F.air, F.front): im.alpha_composite(layer)
im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("work/capturas/hangar_rex_mapa.png")
print(f"hangar de REX: {n} baldosas, {len(WALK)} casillas transitables")
