#!/usr/bin/env python3
"""Ruta de escape de Shadow Moses (MGS1, cap. 26-27; fiel al mapa de VGCartography 11 Escape Route.png):
  1. escape_tunel (mapa 132, 24x72 vertical Norte -> Sur): pasillo desde 130 (oeste) -> aparcamiento subterraneo con los Jeeps ->
     tunel recto hacia el Sur con 2 controles (garita central, franjas STOP y bidones), tramo estrecho de roca derrumbada,
     tramo dividido con mediana de hormigon y boca de salida al amanecer.
  2. escape_salida (mapa 133, 30x36): fachada B-03 y carretera exterior al amanecer arriba -> cornisa nevada del choque ->
     acantilado rocoso con sendero nevado en zigzag a la izquierda -> planicie helada abajo con la motonieve.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/escape_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT, lerp, hexc, SLAB
from subterraneo import cap_union
from paintlib import dither_levels, rng
from nieve import SNOW, drum, periodic, ramp
import montacargas as mc

# ==================== 1. TUNEL DE ESCAPE (132, NORTE -> SUR, CON BUCLE INFINITO SIN COSTURAS) ====================
W, H = 24, 96
F = Floor(W, H); R, d, C = F.R, F.d, F.C

# Pasillo de llegada desde REX Hangar (izq, y=7..9) -> Aparcamiento (x=8..21, y=4..10) -> Tunel vertical (x=11..18, y=11..95)
CORR = cells(0, 7, 7, 9)
GARAGE = cells(8, 4, 21, 10)
ROAD = cells(11, 11, 18, 95)
WIDE = cells(10, 20, 19, 24) | cells(10, 34, 19, 38)   # ensanches de los 2 controles (MGS1)

F.paint(CORR | GARAGE, SLAB)
asphalt = np.clip(SLAB.astype(int) * 0.72 + np.array([-4, -2, 2]), 0, 255).astype(np.uint8)
F.paint(ROAD | WIDE, asphalt)

# muros del fondo del pasillo (y=4..6) y del aparcamiento (y=0..3)
F.face(0, 7, 6, "steel", top=False, rows=3)
F.face(8, 21, 3, "steel", top=False, rows=4)
mc.wall_lamps(F, [10 * A + 4, 14 * A + 4, 18 * A + 4], 14)

# ---------- los muros del tunel: dos casillas de hormigon junto a la calzada (con sus costillas cada tramo, sus tubos y sus lamparas) y, detras,
# la roca en la que esta excavado; el muro del pasillo y del aparcamiento, de una pieza (cap_union) ----------
WALLS = (cells(0, 0, 7, 3) | cells(0, 10, 10, 95) | cells(22, 0, 23, 95) | cells(19, 11, 21, 95)) - CORR - GARAGE - ROAD - WIDE
cap_union(F, WALLS)
STONE = ramp("#22272a", "#2a2f33", "#333a3e", "#3d4448")[dither_levels(
    np.tile(periodic(64, 77, ((3, 1.0), (1, 0.4))), (H * A // 64 + 1, W * A // 64 + 1))[:H * A, :W * A], 4, 0.6)]
open_ = ROAD | WIDE | CORR | GARAGE
def near_road(x, y, k): return any((x + dx, y) in ROAD | WIDE for dx in range(-k, k + 1))
for x, y in WALLS:
    if y < 11 or near_road(x, y, 2): continue                                  # lejos de la calzada: la roca (en sombra)
    F.R(x * A, y * A, (x + 1) * A, (y + 1) * A, (0, 0, 0, 0)); F.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = STONE[y * A:(y + 1) * A, x * A:(x + 1) * A]
F.d = ImageDraw.Draw(F.obj)
for y in range(11, 96):
    for side in (-1, 1):                                                       # (el canto del hormigon contra la roca, a 2 casillas de la calzada)
        lx = (10 if (10, y) in WIDE else 11) if side < 0 else (19 if (19, y) in WIDE else 18)
        X = (lx - 2) * A if side < 0 else (lx + 3) * A
        R(X - 2, y * A, X + 2, (y + 1) * A, "#3c464d")
    if y % 6 == 3:                                                             # las costillas del tunel: una banda de hormigon de lado a lado
        for lx0, lx1 in (((10 if (10, y) in WIDE else 11) - 2, (10 if (10, y) in WIDE else 11)),
                         ((19 if (19, y) in WIDE else 18) + 1, (19 if (19, y) in WIDE else 18) + 3)):
            R(lx0 * A, y * A + 2, lx1 * A, y * A + 9, "#3d464c"); R(lx0 * A, y * A + 2, lx1 * A, y * A + 3, "#5b666d")
            R(lx0 * A, y * A + 9, lx1 * A, y * A + 11, (8, 12, 22, 90))
# los tubos de la pared izquierda (racimo de grosores distintos, con sus abrazaderas) y la bandeja de cables de la derecha
for y in range(11, 96):
    lx = 10 if (10, y) in WIDE else 11
    PX = lx * A - 13
    for off, w, base, lite in ((0, 5, "#55606a", "#8a96a0"), (6, 3, "#6a5a44", "#a08a64"), (10, 2, "#4c565e", "#7c8890")):
        R(PX + off, y * A, PX + off + w, (y + 1) * A, base); R(PX + off, y * A, PX + off + 1, (y + 1) * A, lite)
    if y % 6 == 0: R(PX - 1, y * A + 6, PX + 13, y * A + 9, "#2e353b"); R(PX - 1, y * A + 6, PX + 13, y * A + 7, "#6c7880")
    rx = 19 if (19, y) in WIDE else 18
    BX = (rx + 1) * A + 3
    if 57 <= y <= 63: continue                                                 # (en el derrumbe, el muro reventado: sin bandeja)
    R(BX, y * A, BX + 8, (y + 1) * A, "#2a3035"); R(BX + 1, y * A, BX + 7, (y + 1) * A, "#3a4248")
    for k, col in ((2, "#7a3a2c"), (4, "#3c5a3c"), (6, "#4a4f8a")): R(BX + k, y * A, BX + k + 1, (y + 1) * A, col)   # (los cables)
# el ensanche de los controles (WIDE, una casilla mas a cada lado): sus esquinas. Arriba, el muro que sobresale enseña su cara (mira hacia
# abajo: en sombra) y debajo su sombra; abajo, su canto con luz. Los tubos, la bandeja y el canto del hormigon doblan la esquina
for cy in (22, 36):
    t, b = (cy - 2) * A, (cy + 3) * A                                          # (filas cy-2..cy+2: el ensanche)
    for side in (-1, 1):
        X0, X1 = (10 * A, 11 * A) if side < 0 else (19 * A, 20 * A)            # el escalon del muro
        for k, yy in enumerate(range(t, t + 10)): R(X0, yy, X1, yy + 1, lerp("#4a545b", "#2b3237", k / 9))   # su cara
        R(X0, t, X1, t + 2, "#5a666e"); R(X0, t + 10, X1, t + 14, (8, 12, 22, 80))                          # (su canto y su sombra)
        R(X0, b - 3, X1, b, "#3c464d"); R(X0, b - 3, X1, b - 2, "#5a666e")                                  # abajo: el canto con luz
        if side < 0:                                                           # los tubos: bajan, doblan hacia fuera y vuelven
            for off, w, base, lite in ((0, 5, "#55606a", "#8a96a0"), (6, 3, "#6a5a44", "#a08a64"), (10, 2, "#4c565e", "#7c8890")):
                for yb in (t, b):
                    R(10 * A - 13 + off, yb - 1 - w // 2, 11 * A - 13 + off + w, yb + w - w // 2, base); R(10 * A - 13 + off, yb - 1 - w // 2, 11 * A - 13 + off + w, yb - w // 2, lite)
        else:                                                                  # la bandeja de cables, igual
            for yb in (t, b): R(19 * A + 3, yb - 4, 20 * A + 11, yb + 4, "#2a3035"); R(19 * A + 4, yb - 3, 20 * A + 10, yb + 3, "#3a4248")
        XC0, XC1 = (8 * A - 2, 9 * A + 2) if side < 0 else (21 * A - 2, 22 * A + 2)   # el canto del hormigon contra la roca
        for yb in (t, b): R(XC0, yb - 2, XC1, yb + 2, "#3c464d")
# las lamparas (cada 6 filas, a los dos lados) con su charco de luz en el asfalto
yy_, xx_ = np.mgrid[0:F.AH, 0:F.AW]
light = np.zeros((F.AH, F.AW))
for y in range(12, 91, 6):
    for side in ((-1,) if 57 <= y <= 63 else (-1, 1)):
        lx = 10 if (10, y) in WIDE else 11; rx = 19 if (19, y) in WIDE else 18
        X = lx * A - 2 if side < 0 else (rx + 1) * A - 2
        R(X - 1, y * A + 2, X + 5, y * A + 14, "#2a3136"); R(X, y * A + 3, X + 4, y * A + 13, "#9fd8f0"); R(X + 1, y * A + 4, X + 3, y * A + 12, "#e6fbff")
        light += np.clip(1 - np.hypot((xx_ - X) / 56, (yy_ - (y * A + 8)) / 30), 0, 1) ** 1.6
road_m = np.zeros((F.AH, F.AW), bool)
for x, y in ROAD | WIDE: road_m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
L = np.clip(light, 0, 1)[..., None] * road_m[..., None]
F.G[:] = np.clip(F.G.astype(float) + L * np.array([26, 32, 36]), 0, 255).astype(np.uint8)
F.d = ImageDraw.Draw(F.obj)

# ---------- la calzada: bordillos, lineas de borde, la de en medio, el desgaste de las ruedas, juntas y alguna mancha ----------
for y in range(11, 96):
    lx = 10 if (10, y) in WIDE else 11
    rx = 19 if (19, y) in WIDE else 18
    broken = 57 <= y <= 63                                                     # (el derrumbe se lleva el bordillo y la linea de la derecha)
    for X0_, X1_ in ((lx * A, lx * A + 6),) + (() if broken else (((rx + 1) * A - 6, (rx + 1) * A),)):   # el bordillo: tapa clara, cara en sombra
        R(X0_, y * A, X1_, (y + 1) * A, "#5d686f")
    R(lx * A + 1, y * A, lx * A + 3, (y + 1) * A, "#7c8890"); R(lx * A + 6, y * A, lx * A + 8, (y + 1) * A, (8, 12, 22, 70))
    if not broken: R((rx + 1) * A - 6, y * A, (rx + 1) * A - 4, (y + 1) * A, "#7c8890"); R((rx + 1) * A - 12, y * A, (rx + 1) * A - 10, (y + 1) * A, "#b9c0c4")
    R(lx * A + 10, y * A, lx * A + 12, (y + 1) * A, "#b9c0c4")                 # lineas de borde
    for cx in (12.5, 17.0):                                                    # el desgaste de las ruedas, por carril
        R(int(cx * A) - 6, y * A, int(cx * A) - 2, (y + 1) * A, (6, 10, 14, 26)); R(int(cx * A) + 6, y * A, int(cx * A) + 10, (y + 1) * A, (6, 10, 14, 26))
    if y % 12 == 7 and 11 < y < 90: R(11 * A + 12, y * A, 19 * A - 12, y * A + 1, (8, 12, 22, 60))   # juntas de la losa
    if y % 2 == 0 and 13 < y < 91 and not (57 <= y <= 63) and not any(m0 <= y <= m1 for m0, m1 in ((65, 70), (77, 82))) \
            and not any(cy - 2 <= y <= cy + 1 for cy in (22, 36)):
        R(15 * A - 1, y * A + 3, 15 * A + 2, (y + 1) * A - 3, "#c8cfd4")            # la linea discontinua del centro
for x, y, rx_, ry_ in ((13, 29, 9, 5), (16, 47, 7, 4), (13, 73, 8, 4), (17, 85, 6, 3)):    # manchas de aceite (en su sitio del tramo: el bucle
    F.d.ellipse((x * A - rx_, y * A + 8 - ry_, x * A + rx_, y * A + 8 + ry_), fill=(10, 12, 16, 70))   #   repite cada 12 filas igual)
F.d = ImageDraw.Draw(F.obj)

# ---------- el aparcamiento: plazas pintadas, pilares con su sombra, el rotulo y la flecha del tunel ----------
for bx in (10, 13, 16, 19, 22):
    X_ = bx * A if bx < 22 else 22 * A - 4                                     # (la ultima, la de cierre, contra el muro de la derecha)
    R(X_, 4 * A + 4, X_ + 2, 7 * A, "#b9a24c")                                 # las lineas de las plazas (arriba, contra el muro)
R(10 * A, 4 * A + 4, 22 * A - 2, 4 * A + 6, "#b9a24c")
from hangar_rooms import Room
F.GLYPHS = Room.GLYPHS                                                         # (los rotulos de plantilla de las salas)
Room.sign(F, 12 * A + 6, 1 * A + 10, "B-03")
Room.sign(F, 4 * A, 4 * A + 14, "B-03")
R(15 * A - 2, 12 * A + 2, 15 * A + 2, 13 * A + 6, "#c8cfd4")                   # la flecha pintada al empezar el tunel (hacia abajo)
for k in range(8): R(15 * A - 8 + k, 13 * A + 6 + k, 15 * A + 8 - k, 13 * A + 7 + k, "#c8cfd4")

# dos controles de seguridad (y=22 y y=36): franjas STOP, isleta y garita central + bidones
for cy in (22, 36):
    R(11 * A + 12, (cy - 2) * A + 6, 19 * A - 12, (cy - 2) * A + 10, "#c8cfd4")   # la linea de STOP, de lado a lado
    for x in (11, 12, 17, 18):
        R(x * A + 2, (cy - 1) * A + 2, (x + 1) * A - 2, (cy - 1) * A + 5, "#b8c0c4")
    IX0, IY0, IX1, IY1 = 14 * A, (cy - 1) * A, 16 * A, (cy + 1) * A
    R(IX0 - 2, IY0 - 2, IX1 + 2, IY1 + 2, "#2a2e2c")
    R(IX0, IY0, IX1, IY1, "#707a80")
    for yy in range(IY0, IY1):
        col = "#c9a94a" if (yy // 4) % 2 == 0 else "#2a2e2c"
        R(IX0, yy, IX0 + 3, yy + 1, col); R(IX1 - 3, yy, IX1, yy + 1, col)
    R(IX0 + 5, IY0 - 16, IX1 - 5, IY0 - 10, "#8a969e"); R(IX0 + 5, IY0 - 16, IX1 - 5, IY0 - 15, "#b0bcc4")   # la garita: su techo con luz,
    R(IX0 + 6, IY0 - 10, IX1 - 6, IY1 - 4, "#3a434a")                                                     #   su frente y su ventana
    R(IX0 + 8, IY0 - 7, IX1 - 8, IY0 + 3, "#6da8b8"); R(IX0 + 9, IY0 - 6, IX0 + 12, IY0 - 2, "#b8dde8")
    F.shadow(IX0 + 6, IY1 - 4, IX1 - 6, 4)
    for lx in (IX0 + 2, IX1 - 5):
        R(lx, IY0 + 6, lx + 3, IY0 + 13, "#d97a2b"); R(lx + 1, IY0 + 7, lx + 2, IY0 + 9, "#ffd27a")
    F.blocked |= cells(14, cy - 1, 15, cy)
    F.high |= cells(14, cy - 2, 15, cy - 2)
    for dx in (11, 18):
        drum(F.d, C, dx * A + 2, (dx + 1) * A - 2, (cy + 1) * A - 6, (cy + 2) * A - 1)
        F.shadow(dx * A + 2, (cy + 2) * A - 1, (dx + 1) * A - 2); F.blocked.add((dx, cy + 1))

# ---------- el derrumbe (y=57..63, a la derecha): el muro reventado y rocas de distintos tamanos en 3/4 sobre la calzada ----------
ROCK_C = ("#3b3633", "#4f4844", "#655c56", "#7c726a", "#958a80")
PINCH = cells(15, 57, 18, 63)
F.blocked |= PINCH
R(19 * A, 57 * A, 22 * A, 64 * A, (0, 0, 0, 0))
F.G[57 * A:64 * A, 19 * A:22 * A] = STONE[57 * A:64 * A, 19 * A:22 * A]          # (el muro, reventado: la roca de detras)
for yy in range(57 * A, 64 * A):                                                 #   sus bordes rotos
    t_ = (yy - 57 * A) / (7 * A)
    if t_ < 0.08 or t_ > 0.92: continue
    e = int(3 * np.sin(yy * 0.9) + 2 * np.cos(yy * 0.37))
    R(19 * A + e, yy, 19 * A + e + 3, yy + 1, "#4a555c")
rocks = [(18.2, 58.2, 26), (16.9, 59.6, 19), (18.4, 60.8, 23), (16.2, 61.4, 14), (17.6, 62.6, 18), (15.6, 59.0, 10), (15.9, 62.9, 9),
         (18.7, 63.3, 12), (16.7, 57.7, 11)]
ROCK_C = ("#3a3734", "#4e4a46", "#64605a", "#7d7870", "#9a948a")              # (gris pardo apagado, como la roca del Canon)
sh = Image.new("L", F.obj.size, 0); sd = ImageDraw.Draw(sh)
for cx_, cy_, r_ in rocks: sd.ellipse((cx_ * A - r_ + 3, cy_ * A + r_ * 0.3, cx_ * A + r_ + 6, cy_ * A + r_ * 0.7 + 5), fill=255)
F.obj.alpha_composite(Image.merge("RGBA", (*[Image.new("L", sh.size, v) for v in (8, 12, 22)], sh.point(lambda v: v * 90 // 255))))
F.d = ImageDraw.Draw(F.obj)
def boulder(cx, cy, r, seed):
    """una roca en 3/4 de caras planas: el contorno irregular (contorno oscuro de la propia roca), la cara de delante en sombra, la de un lado a
    media luz y la tapa con luz; alguna grieta"""
    g = rng(seed).random(16)
    ang = np.linspace(0, 2 * np.pi, 9)[:-1] + g[:8] * 0.35
    rad = r * (0.78 + 0.3 * g[8:16])
    pts = [(cx + np.cos(a) * rr, cy + np.sin(a) * rr * 0.78) for a, rr in zip(ang, rad)]
    F.d.polygon(pts, fill=C(ROCK_C[0]))
    inner = [(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9 - 1) for x, y in pts]
    F.d.polygon(inner, fill=C(ROCK_C[1]))                                       # la cara de delante (en sombra)
    top = [(cx + (x - cx) * 0.82, cy - r * 0.18 + (y - cy) * 0.55) for x, y in pts]
    F.d.polygon(top, fill=C(ROCK_C[3]))                                         # la tapa (con luz)
    side = [top[3], top[2], inner[2], inner[3]]                                 # un lado, a media luz
    F.d.polygon(side, fill=C(ROCK_C[2]))
    F.d.line([top[6], top[7], top[0]], fill=C(ROCK_C[4]), width=1)              # (el canto de arriba, con mas luz)
    F.d.line((cx - r * 0.1, cy, cx + r * 0.25, cy + r * 0.4), fill=C(ROCK_C[0]), width=1)
for k, (cx_, cy_, r_) in enumerate(sorted(rocks, key=lambda r: r[1])): boulder(cx_ * A, cy_ * A, r_, 900 + k)
for k in range(26):                                                              # piedrecitas sueltas por la calzada
    r_ = rng(500 + k).random(3)
    X_, Y_ = int(14.6 * A + r_[0] * 4.4 * A), int(56.6 * A + r_[1] * 7.6 * A)
    R(X_, Y_, X_ + 2 + int(r_[2] * 2), Y_ + 2, ROCK_C[2]); R(X_, Y_ + 2, X_ + 2 + int(r_[2] * 2), Y_ + 3, ROCK_C[0])

# ---------- la mediana (65..70 y 77..82): barrera de hormigon en 3/4 (tapa con luz, cara en sombra) con chevrones en sus extremos ----------
for m0, m1 in ((65, 70), (77, 82)):
    MX0, MX1 = 14 * A + 6, 15 * A + 10
    R(MX0 + 2, m0 * A + 4, MX1 + 3, (m1 + 1) * A + 4, (8, 12, 22, 80))                # (su sombra, abajo a la derecha)
    R(MX0, m0 * A, MX1, (m1 + 1) * A, "#4b555c")
    R(MX0 + 2, m0 * A, MX1 - 2, (m1 + 1) * A - 6, "#7c8890"); R(MX0 + 3, m0 * A, MX0 + 5, (m1 + 1) * A - 6, "#a3afb7")   # su tapa
    for k, yy in enumerate(range((m1 + 1) * A - 6, (m1 + 1) * A)): R(MX0, yy, MX1, yy + 1, lerp("#5d686f", "#363e44", k / 5))   # su frente
    for yy in range(m0 * A + 12, (m1 + 1) * A - 8, 2 * A): R(MX0 + 2, yy, MX1 - 2, yy + 1, "#5d686f")   # (juntas)
    for yb in (m0 * A + 2, (m1 + 1) * A - 14):                                                         # chevrones de aviso
        for k in range(8):
            for xx in range(MX0 + 2, MX1 - 2):
                if ((xx - MX0 + k) // 3) % 2 == 0: R(xx, yb + k, xx + 1, yb + k + 1, "#b9a24c")
    F.blocked |= cells(14, m0, 15, m1)

# ---------- la boca del sur: la claridad del amanecer, que entra desde bastante antes y va a mas (sin corte), y algo de nieve fundida en ella ----------
yy, xx = np.mgrid[0:F.AH, 0:F.AW]
glow_t = np.clip((yy - 80 * A) / (15 * A), 0, 1) ** 1.8                         # (de la fila 80 a la boca, cada vez mas: despues del bucle B)
in_tunnel = np.clip(1 - np.maximum(0, np.abs(xx - 15 * A) - 4.5 * A) / (2.5 * A), 0, 1) * 0.75 + 0.25
dawn = np.zeros((F.AH, F.AW, 4), np.uint8)
dawn[..., :3] = (236, 228, 212); dawn[..., 3] = (glow_t * in_tunnel * 205).astype(np.uint8)
F.obj.alpha_composite(Image.fromarray(dawn, "RGBA"))
SN_T = np.tile(SNOW, (F.AH // 128 + 1, F.AW // 128 + 1, 1))[:F.AH, :F.AW].astype(float)
side_ = np.minimum(xx - 11 * A, 19 * A - xx) / A
snow_a = np.clip((yy - (91.5 * A - 26 * np.exp(-np.clip(side_, 0, None) * 1.3))) / (2.2 * A), 0, 1) * ((xx >= 11 * A) & (xx < 19 * A))   # (mas junto a las paredes)
F.G[:] = (F.G * (1 - snow_a[..., None] * 0.85) + SN_T * snow_a[..., None] * 0.85).astype(np.uint8)
F.d = ImageDraw.Draw(F.obj)

WALK = ((CORR | GARAGE | ROAD | WIDE) - F.blocked)
n1 = F.save("escape_tunel", "Shadow Moses Escape Tunnel", WALK)
Image.open(OUT + "escape_tunel_preview.png").save("work/capturas/escape_tunel_mapa.png")

# ==================== 2. SALIDA EXTERIOR AL AMANECER (133) ====================
# De arriba abajo: el cielo del amanecer; el edificio B-03 (techo nevado, nieve.snow_building) con la boca del tunel; la carretera con sus
# montones de nieve y el guardarrail, roto por donde se salieron los jeeps; la cornisa nevada del choque, con sus rodadas; el acantilado de
# roca como los de B/N (acantilado.cliff_walls, la cara del kit Essentials-BW, la del Canon) con el sendero en zigzag tallado y sus escalones
# arriba; y la llanura nevada con rocas y la motonieve
from scipy import ndimage
from acantilado import cliff_walls
from nieve import snow_building
EW, EH = 30, 36
E = Floor(EW, EH); ER = E.R
GROUND = cells(0, 0, EW - 1, EH - 1)
SN_E = np.tile(SNOW, (E.AH // 128 + 1, E.AW // 128 + 1, 1))[:E.AH, :E.AW]
E.G[:] = SN_E
for y in range(0, A):                                                          # el cielo del amanecer, por encima del edificio
    ER(0, y, E.AW, y + 1, lerp("#bfb3c9", "#ead7cb", y / (A - 1)))
E.G[:A] = np.array(Image.fromarray(E.G[:A]).convert("RGB"))
for y in range(0, A): E.G[y, :] = lerp("#bfb3c9", "#ead7cb", y / (A - 1))
E.obj.paste((0, 0, 0, 0), (0, 0, E.AW, A)); E.d = ImageDraw.Draw(E.obj)
# el edificio B-03: techo nevado (filas 1-2) y su frente (filas 3-4), con la boca del tunel (columnas 11-16) y su rotulo
snow_building(E, 0, 1, EW - 1, 4, wall=2)
MX0, MX1 = 11 * A, 17 * A
E.obj.paste((0, 0, 0, 0), (MX0, 2 * A + 6, MX1, 5 * A))
for k, yy in enumerate(range(2 * A + 6, 5 * A)): E.G[yy, MX0:MX1] = lerp("#0d1013", "#2a3238", k / (3 * A - 7))   # la boca: oscuro, con algo de
ER(MX0 - 4, 2 * A + 2, MX1 + 4, 2 * A + 8, "#7c8890"); ER(MX0 - 4, 2 * A + 2, MX1 + 4, 2 * A + 3, "#b4bfc6")        #   luz abajo; su dintel
ER(MX0 - 4, 2 * A + 8, MX0, 5 * A, "#5d686f"); ER(MX1, 2 * A + 8, MX1 + 4, 5 * A, "#46515a")                       #   y sus jambas
for xx in range(MX0, MX1):                                                      # (la franja de aviso del dintel)
    for k in range(3): E.d.point((xx, 2 * A + 9 + k), fill=E.C("#b9a24c" if ((xx + k) // 4) % 2 == 0 else "#33393c"))
E.GLYPHS = Room.GLYPHS; Room.sign(E, 7 * A + 4, 3 * A + 4, "B-03")
mc.wall_lamps(E, [10 * A + 2, 17 * A + 6], 3 * A)
E.blocked |= cells(0, 0, EW - 1, 4)
# la carretera (filas 5-7): asfalto con su linea, montones de nieve en los bordes y el guardarrail del sur, roto (9-12) por el choque
E.paint(cells(0, 5, EW - 1, 7), asphalt)
for x in range(0, EW, 2): ER(x * A + 3, 6 * A + 7, (x + 1) * A - 3, 6 * A + 9, "#c4ccd0")
bank = np.zeros((E.AH, E.AW), bool); xs_ = np.arange(E.AW)
for yb, sgn, amp in ((5 * A, 1, 6), (8 * A, -1, 7)):                           # (de la nieve hacia la calzada, en curva)
    h = (amp + 3 * np.sin(xs_ * 0.05) + 2 * np.sin(xs_ * 0.17)).astype(int)
    for x in range(E.AW):
        a_, b_ = (yb, yb + h[x]) if sgn > 0 else (yb - h[x], yb)
        bank[a_:b_, x] = True
E.G[bank] = SN_E[bank]
GR_GAP = (9 * A, 13 * A)
for x in range(0, E.AW):                                                        # el guardarrail: postes cada casilla y la viga con luz arriba
    if GR_GAP[0] <= x < GR_GAP[1]: continue
    if x % A == 4: ER(x, 7 * A + 6, x + 3, 8 * A + 4, "#4c565e"); ER(x, 7 * A + 6, x + 1, 8 * A + 4, "#8a96a0")
ER(0, 7 * A + 6, GR_GAP[0], 7 * A + 11, "#7c8890"); ER(GR_GAP[1], 7 * A + 6, E.AW, 7 * A + 11, "#7c8890")
ER(0, 7 * A + 6, GR_GAP[0], 7 * A + 7, "#c3cdd3"); ER(GR_GAP[1], 7 * A + 6, E.AW, 7 * A + 7, "#c3cdd3")
ER(0, 7 * A + 11, GR_GAP[0], 7 * A + 13, (8, 12, 22, 70)); ER(GR_GAP[1], 7 * A + 11, E.AW, 7 * A + 13, (8, 12, 22, 70))
E.d.line((GR_GAP[0], 7 * A + 8, GR_GAP[0] + 10, 8 * A + 6), fill=E.C("#7c8890"), width=3)       # (los cabos rotos, doblados hacia fuera)
E.d.line((GR_GAP[1] - 1, 7 * A + 8, GR_GAP[1] - 12, 8 * A + 8), fill=E.C("#7c8890"), width=3)
# el acantilado, en tres escalones como los de B/N (de la cornisa a la llanura): cada uno, su cara de roca (cliff_walls, la del kit) sobre la
# cornisa de debajo; entre ellos, cornisas de nieve; y las escaleras talladas en cada cara, una a cada lado: el sendero en zigzag
yy_e, xx_e = np.mgrid[0:E.AH, 0:E.AW]
KIT = Image.open("referencias/essentials_bw/Outdoor_winter.png").convert("RGBA")
bw = np.asarray(KIT).astype(float)[5520 + 112:5520 + 198:2, 96:128:2, :3]      # (la cara de roca del kit: la del Canon, canon_blocks.py; casa sola cada 16 px)
lum = (0.3 * bw[..., 0] + 0.59 * bw[..., 1] + 0.11 * bw[..., 2] - 58) / 70
STOPS = [hexc(h) for h in ("#232c3e", "#3c4862", "#5c6a84", "#8290a8", "#aab6c8")]
lv = np.clip(lum, 0, 1) * (len(STOPS) - 1); iv = np.minimum(lv.astype(int), len(STOPS) - 2); fv = (lv - iv)[..., None]
FACE_TILE = np.array(STOPS)[iv] * (1 - fv) + np.array(STOPS)[iv + 1] * fv
TIERS = [16, 21, 26]                                                            # (la fila donde empieza lo de debajo de cada cara)
STAIRS_E = [(9, 11), (4, 6), (10, 12)]                                          # (las columnas de su escalera)
def wide_face(seed):
    """la cara de roca del kit, a lo ancho del mapa (casa sola: sin costuras), sin que se note que se repite: la luz cambia poco a poco a lo
    largo de la pared (ruido suave, sin cortes), grietas verticales sueltas en el tono oscuro de la roca, neveros que cuelgan del borde de
    arriba, y cada escalon desplazado (seed)"""
    r = rng(seed); FH_, W_ = FACE_TILE.shape[0], E.AW
    t = np.tile(FACE_TILE, (1, W_ // 16 + 2, 1))[:, :W_].astype(float)
    t = np.roll(t, int(r.integers(0, 16)), 1)
    light = ndimage.gaussian_filter1d(r.random(W_), 14, mode="wrap"); light = (light - light.mean()) / (light.std() + 1e-9)
    t *= (1 + 0.07 * light)[None, :, None]
    for _ in range(W_ // 70):                                                 # grietas
        cx = int(r.integers(2, W_ - 3)); y0 = int(r.integers(8, 20))
        for yy in range(y0, min(FH_ - 6, y0 + int(r.integers(8, 16)))): t[yy, cx + (yy // 4) % 2] = hexc("#232c3e")
    for _ in range(W_ // 90):                                                 # neveros colgando del borde de arriba
        cx = int(r.integers(4, W_ - 12)); w_ = int(r.integers(6, 14)); h_ = int(r.integers(3, 8))
        for xx in range(cx, cx + w_):
            hh = int(h_ * np.sin(np.pi * (xx - cx) / w_))
            t[0:hh, xx] = hexc("#e6edf5"); t[hh:hh + 1, xx] = hexc("#aab6c8")
    return np.clip(t, 0, 255)
faces = np.zeros((E.AH, E.AW), bool)
for k, ty in enumerate(TIERS):
    low = yy_e >= ty * A                                                       # (recto, como las paredes de la Cueva: la roca casa sin costuras)
    f_, _ = cliff_walls(E.G, low, wide_face(300 + k)); faces |= f_
    x0, x1 = STAIRS_E[k]                                                       # la escalera: huellas con nieve y tabicas en sombra, sobre la cara
    ys_ = np.nonzero(f_[:, x0 * A + 8])[0]; SY0, SY1 = ys_.min() - 2, ys_.max() + 3
    SX0, SX1 = x0 * A + 4, (x1 + 1) * A - 4
    ER(SX0 - 3, SY0, SX0, SY1, "#3c4862"); ER(SX1, SY0, SX1 + 3, SY1, "#232c3e")
    for yy in range(SY0, SY1, 6): ER(SX0, yy, SX1, yy + 3, "#e6edf5"); ER(SX0, yy + 3, SX1, min(yy + 6, SY1), "#5c6a84")
    for x in range(x0, x1 + 1):
        for y in range(SY0 // A, (SY1 - 1) // A + 1): E.stairs.add((x, y))
# rocas nevadas en la llanura (las de la cornisa y el acantilado no: lo pisable, libre)
def snow_rock(cx, cy, r, seed):
    g = rng(seed).random(16)
    ang = np.linspace(0, 2 * np.pi, 9)[:-1] + g[:8] * 0.35; rad = r * (0.78 + 0.3 * g[8:16])
    pts = [(cx + np.cos(a) * rr, cy + np.sin(a) * rr * 0.75) for a, rr in zip(ang, rad)]
    E.d.ellipse((cx - r + 3, cy + r * 0.3, cx + r + 6, cy + r * 0.75 + 4), fill=(24, 34, 58, 70))
    E.d.polygon(pts, fill=E.C("#2c3548")); E.d.polygon([(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9 - 1) for x, y in pts], fill=E.C("#46536e"))
    top = [(cx + (x - cx) * 0.82, cy - r * 0.2 + (y - cy) * 0.5) for x, y in pts]
    E.d.polygon(top, fill=E.C("#eef3f9")); E.d.line(top[4:7], fill=E.C("#c3cddb"), width=1)   # (nieve encima, su borde en sombra)
for k, (x, y, r) in enumerate(((2, 29, 14), (25, 28, 18), (27, 32, 12), (4, 34, 16), (15, 34, 11), (23, 34, 9))):
    snow_rock(x * A + 8, y * A + 8, r, 700 + k); E.blocked.add((x, y))
# las rodadas de los jeeps en la cornisa: del hueco del guardarrail hasta el choque
for k_off in (-7, 7):
    pts = [(11 * A + k_off, 8 * A), (11 * A + k_off + 4, 8 * A + 10), (12 * A + k_off, 9 * A + 4)]
    E.d.line(pts, fill=E.C("#9aa8bc"), width=3)
E.d = ImageDraw.Draw(E.obj)
# lo que se pisa: todo menos las caras de roca (salvo sus escaleras: E.stairs, de las que no se sale por los lados)
for x, y in cells(0, 12, EW - 1, EH - 1):
    if (x, y) in E.stairs: continue
    if faces[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35: E.blocked.add((x, y))

# motonieve detallada estilo B/N aparcada en la planicie (x=18..20, y=26..27)
SX, SY = 18 * A + 2, 29 * A + 2
E.shadow(SX + 1, SY + 27, SX + 43, h=4)
ER(SX + 2, SY + 22, SX + 14, SY + 26, "#262c32")    # esqui delantero izquierdo
ER(SX + 3, SY + 23, SX + 13, SY + 24, "#505a64")
ER(SX + 20, SY + 20, SX + 42, SY + 26, "#24292e")   # oruga trasera
ER(SX + 22, SY + 22, SX + 40, SY + 24, "#3b434b")
ER(SX + 8, SY + 12, SX + 42, SY + 21, "#2a3138")    # contorno chasis
ER(SX + 9, SY + 13, SX + 41, SY + 20, "#505d68")    # carroceria gris acero
ER(SX + 10, SY + 13, SX + 25, SY + 16, "#758592")   # morro iluminado
ER(SX + 16, SY + 6, SX + 25, SY + 13, "#7ea3bc")    # parabrisas azulado
ER(SX + 17, SY + 7, SX + 23, SY + 10, "#b8d4e6")
ER(SX + 25, SY + 11, SX + 38, SY + 16, "#2e353b")   # asiento oscuro
ER(SX + 14, SY + 14, SX + 17, SY + 16, "#d9c87a")   # faro delantero
E.blocked |= cells(18, 29, 20, 30)

E.blocked |= cells(5, 11, 7, 12) | cells(16, 11, 18, 12)                     # (los dos jeeps volcados del choque, en la cornisa: su sitio)
EWALK = GROUND - E.blocked
seen, todo = set(), [(13, 10)]                                                  # (de la cornisa del choque se baja andando a la llanura)
while todo:
    c = todo.pop()
    if c in seen or c not in EWALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for c in ((13, 28), (19, 28), (2, 31)): assert c in seen, f"no se llega a {c} desde la cornisa"
n2 = E.save("escape_salida", "Shadow Moses Escape Exit", EWALK)
Image.open(OUT + "escape_salida_preview.png").save("work/capturas/escape_salida_mapa.png")

json.dump({
    "tunel": {
        "arrive": [1, 8], "jeep_parked": [14, 7], "jeep_chase": [13, 14],
        "cp1": 22, "cp2": 36, "loop_a": [42, 54], "loop_b": [65, 77], "exit": [13, 94]
    },
    "salida": {"arrive": [13, 10], "jeep_player": [6, 12], "jeep_liquid": [17, 12], "liquid": [15, 11],
               "plain": [13, 28], "snowmobile": [19, 30]}
}, open(OUT + "escape_points.json", "w"))
print(f"escape_tunel: {n1} baldosas; escape_salida: {n2} baldosas")
