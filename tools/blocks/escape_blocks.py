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

# muros gruesos encajonando el pasillo, aparcamiento y tunel
WALLS = (cells(0, 0, 7, 3) | cells(0, 10, 10, 95) | cells(22, 0, 23, 95) | cells(19, 11, 21, 95)) - CORR - GARAGE - ROAD - WIDE
cap_union(F, WALLS)

# boca de entrada oeste (x=0, y=7..9) y bidones en el aparcamiento
R(0, 7 * A, 4, 10 * A, "#242a2e")
for dx, dy in ((9, 5), (20, 5), (9, 9), (20, 9)):
    drum(F.d, C, dx * A + 2, (dx + 1) * A - 2, dy * A - 6, (dy + 1) * A - 1)
    F.shadow(dx * A + 2, (dy + 1) * A - 1, (dx + 1) * A - 2); F.blocked.add((dx, dy))

# aceras laterales, luces cada 6 filas (multiplo de 12 para bucle exacto) y linea blanca discontinua vertical (y % 2)
for y in range(11, 96):
    lx = 10 if (10, y) in WIDE else 11
    rx = 19 if (19, y) in WIDE else 18
    R(lx * A, y * A, lx * A + 5, (y + 1) * A, "#58626a")
    R((rx + 1) * A - 5, y * A, (rx + 1) * A, (y + 1) * A, "#58626a")
    if y % 2 == 0 and y < 91 and not (57 <= y <= 63):
        R(15 * A - 1, y * A + 2, 15 * A + 1, (y + 1) * A - 2, "#c8cfd4")
    if y % 6 == 0 and 12 <= y <= 90:
        R(lx * A + 2, y * A + 4, lx * A + 4, y * A + 10, "#9fd8f0")
        R((rx + 1) * A - 4, y * A + 4, (rx + 1) * A - 2, y * A + 10, "#9fd8f0")

# dos controles de seguridad (y=22 y y=36): franjas STOP, isleta diagonal y garita central + bidones
for cy in (22, 36):
    for x in (11, 12, 17, 18):
        R(x * A + 2, (cy - 1) * A + 2, (x + 1) * A - 2, (cy - 1) * A + 5, "#b8c0c4")
    IX0, IY0, IX1, IY1 = 14 * A, (cy - 1) * A, 16 * A, (cy + 1) * A
    R(IX0 - 2, IY0 - 2, IX1 + 2, IY1 + 2, "#2a2e2c")
    R(IX0, IY0, IX1, IY1, "#707a80")
    for yy in range(IY0, IY1):
        col = "#c9a94a" if (yy // 4) % 2 == 0 else "#2a2e2c"
        R(IX0, yy, IX0 + 3, yy + 1, col); R(IX1 - 3, yy, IX1, yy + 1, col)
    R(IX0 + 6, IY0 - 14, IX1 - 6, IY1 - 4, "#323a40")
    R(IX0 + 7, IY0 - 13, IX1 - 7, IY0 + 4, "#5c676e")
    R(IX0 + 9, IY0 - 11, IX1 - 9, IY0 - 5, "#6da8b8")
    for lx in (IX0 + 2, IX1 - 5):
        R(lx, IY0 + 6, lx + 3, IY0 + 13, "#d97a2b"); R(lx + 1, IY0 + 7, lx + 2, IY0 + 9, "#ffd27a")
    F.blocked |= cells(14, cy - 1, 15, cy)
    F.high |= cells(14, cy - 2, 15, cy - 2)
    for dx in (11, 18):
        drum(F.d, C, dx * A + 2, (dx + 1) * A - 2, (cy + 1) * A - 6, (cy + 2) * A - 1)
        F.shadow(dx * A + 2, (cy + 2) * A - 1, (dx + 1) * A - 2); F.blocked.add((dx, cy + 1))

# tramo estrecho de derrumbe rocoso a la derecha (y=57..63), ahusado arriba y abajo contra el muro derecho (nada de bordes rectos)
ROCK_P = ramp("#2c2a29", "#3f3b38", "#544e4a", "#68605a")[dither_levels(
    np.tile(periodic(64, 41, ((2, 1.0),)), (H * A // 64 + 1, W * A // 64 + 1))[:H * A, :W * A], 4, 0.7)]
PINCH = cells(15, 57, 18, 63)
_rmask = np.zeros((H * A, W * A), bool)
for y in range(57 * A, 64 * A):
    t_ = (y - 57 * A) / (7 * A - 1)
    env = np.sin(t_ * np.pi) ** 0.7
    wobble = (4 * np.sin(t_ * 17) + 3 * np.cos(t_ * 29)) * env
    edge_x = int(np.clip(19 * A - env * (3.6 * A) + wobble, 14 * A + 10, 19 * A))
    _rmask[y, edge_x:19 * A] = True
F.blocked |= PINCH
for c_ in PINCH:
    X0, Y0 = c_[0] * A, c_[1] * A
    m_c = _rmask[Y0:Y0 + A, X0:X0 + A]
    F.G[Y0:Y0 + A, X0:X0 + A][m_c] = ROCK_P[Y0:Y0 + A, X0:X0 + A][m_c]
for y in range(57 * A, 64 * A):
    xs = np.where(_rmask[y])[0]
    if xs.size and xs[0] < 19 * A - 1:
        x_in = xs[0]
        F.G[y, max(14 * A, x_in - 3):x_in] = (F.G[y, max(14 * A, x_in - 3):x_in] * 0.58).astype(np.uint8)
        F.G[y, x_in:min(19 * A, x_in + 2)] = hexc("#221f1e")
        F.G[y, min(19 * A - 1, x_in + 2):min(19 * A, x_in + 4)] = hexc("#7a7068")

# Bucle B (y=64..87, periodo 12 filas): tramos con mediana central de hormigon (65..70 y 77..82) intercalados con tramos abiertos (71..76 y 83..87)
for m0, m1 in ((65, 70), (77, 82)):
    for y in range(m0, m1 + 1):
        MX0, MX1 = 14 * A + 7, 15 * A + 9
        R(MX0 - 2, y * A, MX0, (y + 1) * A, "#1e2428")
        R(MX1, y * A, MX1 + 2, (y + 1) * A, "#1e2428")
        R(MX0, y * A, MX1, (y + 1) * A, "#525c63")
        R(MX0 + 2, y * A, MX0 + 4, (y + 1) * A, "#7d8991")
        R(MX1 - 3, y * A, MX1, (y + 1) * A, "#373e44")
        if y == m0:
            R(MX0, y * A, MX1, y * A + 3, "#8f9ca4")
        elif y == m1:
            R(MX0, (y + 1) * A - 3, MX1, (y + 1) * A, "#2e353b")
    F.blocked |= cells(14, m0, 15, m1)

# luz del amanecer entrando solo por la boca sur del tunel (x=11..18, y=89..95)
yy, xx = np.mgrid[0:F.AH, 0:F.AW]
glow_t = np.clip((yy - 89 * A) / (6 * A), 0, 1) ** 1.4
in_tunnel = np.clip(1 - np.maximum(0, np.abs(xx - 15 * A) - 3.5 * A) / (1.2 * A), 0, 1)
dawn = np.zeros((F.AH, F.AW, 4), np.uint8)
dawn[..., :3] = (232, 224, 206); dawn[..., 3] = (glow_t * in_tunnel * 175).astype(np.uint8)
F.obj.alpha_composite(Image.fromarray(dawn, "RGBA"))

WALK = ((CORR | GARAGE | ROAD | WIDE) - F.blocked)
n1 = F.save("escape_tunel", "Shadow Moses Escape Tunnel", WALK)
Image.open(OUT + "escape_tunel_preview.png").save("work/capturas/escape_tunel_mapa.png")

# ==================== 2. SALIDA EXTERIOR AL AMANECER (133, ref_11_v2 y v3) ====================
EW, EH = 30, 36
E = Floor(EW, EH); ER = E.R
GROUND = cells(0, 0, EW - 1, EH - 1)
E.paint(GROUND, SNOW)

# cielo suave del amanecer arriba (filas 0..1) y fachada B-03 con la boca del tunel (filas 1..4)
for y in range(0, 2 * A):
    ER(0, y, E.AW, y + 1, lerp("#c4b6c8", "#ebd9ce", y / (2 * A - 1)))
E.face(0, 10, 4, "steel", top=False, rows=3)
E.face(17, EW - 1, 4, "steel", top=False, rows=3)
# boca del tunel (x=11..16, y=2..4)
ER(11 * A, 2 * A, 17 * A, 5 * A, "#14181c")
ER(11 * A - 3, 2 * A - 3, 17 * A + 3, 2 * A + 2, "#626d75")
# cartel B-03 a la izquierda de la boca (como en ref_11_v2)
ER(9 * A + 2, 2 * A + 6, 11 * A - 4, 3 * A + 4, "#cfd6d8")
ER(9 * A + 5, 2 * A + 10, 10 * A + 10, 3 * A, "#2e353b")
E.blocked |= cells(0, 0, EW - 1, 4)

# carretera exterior horizontal (filas 5..7) frente al muro B-03, con valla metalica a la derecha (como ref_11_v2)
E.paint(cells(0, 5, EW - 1, 7), asphalt)
for x in range(0, EW, 2):
    ER(x * A + 2, 6 * A + 7, (x + 1) * A - 2, 6 * A + 9, "#c4ccd0")
ER(0, 5 * A, E.AW, 5 * A + 2, "#7c8890"); ER(0, 8 * A - 2, E.AW, 8 * A, "#58626a")
for px in range(18 * A, EW * A, 10):
    ER(px, 7 * A + 4, px + 2, 8 * A - 1, "#3b444c")
ER(18 * A, 7 * A + 6, EW * A, 7 * A + 8, "#7e8a94")

# cornisa nevada del choque (filas 8..12) y acantilado rocoso (filas 13..23) con vetas de roca, nieve y sendero organico
LEDGE_Y0, CLIFF_Y0, CLIFF_Y1, PLAIN_Y0 = 8, 13, 23, 24
E.paint(cells(0, LEDGE_Y0, EW - 1, CLIFF_Y0 - 1), SNOW)
E.G[8 * A:13 * A, :] = np.clip(E.G[8 * A:13 * A, :].astype(int) + np.array([14, 8, 2]), 0, 255).astype(np.uint8)

CLIFF_TEX = ramp("#332922", "#47392e", "#5b4a3c", "#6f5c4c")[dither_levels(
    np.tile(periodic(64, 52, ((3, 0.8), (1.2, 0.4))), (E.AH // 64 + 1, E.AW // 64 + 1))[:E.AH, :E.AW], 4, 0.7)]
# vetas verticales de roca y manchas de nieve pegadas al acantilado
_vein = np.tile(periodic(64, 71, ((0.9, 1.0),)), (E.AH // 64 + 1, E.AW // 64 + 1))[:E.AH, :E.AW]
CLIFF_TEX[_vein > 0.73] = hexc("#867464")
CLIFF_TEX[_vein < 0.16] = hexc("#261f1a")

# sendero nevado en zigzag a la izquierda que baja de la cornisa (x~10, y=12) hasta la planicie (x~7, y=24)
ZIGZAG = (cells(9, 12, 11, 13) | cells(6, 14, 10, 15) | cells(4, 16, 7, 17) |
          cells(6, 18, 10, 19) | cells(4, 20, 7, 21) | cells(5, 22, 9, 23))
CLIFF_CELLS = cells(0, CLIFF_Y0, EW - 1, CLIFF_Y1)
E.paint(CLIFF_CELLS, CLIFF_TEX)

# pintado continuo de planicie (abajo) antes de recortar la linea organica del sendero y del risco
E.paint(cells(0, PLAIN_Y0, EW - 1, EH - 1), SNOW)
_snow_full = np.tile(SNOW, (E.AH // 128 + 1, E.AW // 128 + 1, 1))[:E.AH, :E.AW]

# mascara de nieve continua del sendero (capsula redondeada sin esquinas cuadradas) + vetas claras en la roca
_pm = np.zeros((E.AH, E.AW), bool)
waypoints = [(10.5 * A, 12.2 * A, 25), (9.0 * A, 14.8 * A, 25), (5.5 * A, 16.5 * A, 24),
             (8.8 * A, 18.8 * A, 24), (5.5 * A, 20.8 * A, 24), (7.5 * A, 23.8 * A, 27)]
_yy, _xx = np.mgrid[0:E.AH, 0:E.AW]
for (x0, y0, r0), (x1, y1, r1) in zip(waypoints, waypoints[1:]):
    dx_, dy_ = x1 - x0, y1 - y0
    l2 = dx_ * dx_ + dy_ * dy_
    t_ = np.clip(((_xx - x0) * dx_ + (_yy - y0) * dy_) / l2, 0, 1)
    dist = np.hypot(_xx - (x0 + t_ * dx_), _yy - (y0 + t_ * dy_))
    rad = r0 * (1 - t_) + r1 * t_ + 2.5 * np.sin((_yy + _xx) * 0.14)
    _pm |= (dist <= rad)
# algunos neveros irregulares no repetidos en salientes del acantilado
from scipy import ndimage
_rcliff = ndimage.gaussian_filter(rng(93).random((E.AH, E.AW)), 10, mode="constant")
_cliff_snow = (_rcliff > 0.56) & (_yy > 14 * A) & (_yy < 22 * A) & (_xx > 13 * A)
# linea ondulada del borde superior (y~13*A) e inferior (y~24*A) del acantilado
_top_edge = (13 * A + 4 * np.sin(_xx * 0.08) + 2 * np.cos(_xx * 0.21)).astype(int)
_bot_edge = (24 * A + 5 * np.sin(_xx * 0.06 + 1.1) + 3 * np.cos(_xx * 0.19)).astype(int)
_cliff_zone = (_yy >= _top_edge) & (_yy < _bot_edge) & (~_pm) & (~_cliff_snow)
E.G[_cliff_zone] = CLIFF_TEX[_cliff_zone]
E.G[(~_cliff_zone) & (_yy >= 12 * A)] = _snow_full[(~_cliff_zone) & (_yy >= 12 * A)]

# borde de sombra/contorno bajo la nieve del borde superior y a lo largo del sendero
for x in range(E.AW):
    yt = int(_top_edge[0, x]); yb = int(_bot_edge[0, x])
    if not _pm[yt, x]:
        E.G[max(0, yt - 2):yt, x] = hexc("#8b9bb0")
        E.G[yt:min(E.AH, yt + 3), x] = hexc("#251e19")
    if not _pm[yb - 1, x]:
        E.G[max(0, yb - 2):yb, x] = hexc("#2c231c")
        E.G[yb:min(E.AH, yb + 3), x] = hexc("#9aa8bc")
# contorno suave alrededor de la mascara del sendero dentro del risco
for y in range(12 * A, 24 * A):
    for x in range(1, E.AW - 1):
        if _pm[y, x] and not _pm[y - 1, x]:
            E.G[y:min(E.AH, y + 2), x] = hexc("#8998ad")
        if _pm[y, x] and (not _pm[y, x - 1] or not _pm[y, x + 1]):
            E.G[y, x] = hexc("#6f7e91")

for y in range(CLIFF_Y0, CLIFF_Y1 + 1):
    for x in range(EW):
        if (x, y) not in ZIGZAG:
            E.blocked.add((x, y))

# motonieve detallada estilo B/N aparcada en la planicie (x=18..20, y=26..27)
SX, SY = 18 * A + 2, 26 * A + 2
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
E.blocked |= cells(18, 26, 20, 27)

EWALK = GROUND - E.blocked
n2 = E.save("escape_salida", "Shadow Moses Escape Exit", EWALK)
Image.open(OUT + "escape_salida_preview.png").save("work/capturas/escape_salida_mapa.png")

json.dump({
    "tunel": {
        "arrive": [1, 8], "jeep_parked": [14, 7], "jeep_chase": [13, 14],
        "cp1": 22, "cp2": 36, "loop_a": [42, 54], "loop_b": [65, 77], "exit": [13, 94]
    },
    "salida": {"arrive": [13, 10], "jeep_player": [11, 9], "jeep_liquid": [16, 9], "liquid": [15, 10],
               "plain": [13, 27], "snowmobile": [19, 28]}
}, open(OUT + "escape_points.json", "w"))
print(f"escape_tunel: {n1} baldosas; escape_salida: {n2} baldosas")
