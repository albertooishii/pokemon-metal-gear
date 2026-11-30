#!/usr/bin/env python3
"""Laboratorio de Otacon (MGS1, cap. 9-10: el Ninja y Hal Emmerich), al fondo del pasillo de los muertos del almacen B2; plano aprobado
work/capturas/lab_plano.png (work/planos/lab_plano.py), del original de VGCartography (work/capturas/lab_original.png). Con los bloques de
los interiores (Room de hangar_rooms.py) y los muebles de Blanco/Negro (fr_muebles.py):
  - Moqueta verde a cuadros; la pared del fondo de paneles verdes con carteles y notas.
  - Al fondo, dos tramos de consolas con monitores, cada uno en forma de "¬" (a su derecha bajan), y entre ellos el bloque del medio; el de la
    derecha llega hasta la pared. A la izquierda de las consolas, las dos taquillas (eventos: Hal se mete en la de la derecha).
  - En medio, una mesa en L invertida (arriba a la derecha) y otra en L (abajo a la izquierda), con ordenadores.
  - A la izquierda, la salita de cristal: las dos maquinas de Otacon (fosiles y formas), el superordenador y, abajo, la racion.
  - El banco largo contra la pared derecha.
  - Salida como en Pokemon (felpudo de dos de ancho), abajo a la izquierda: al pasillo de los muertos.
Salida en work/blocks/lab_* y work/capturas/lab_original_vs_nuestro.png. Uso: python3 tools/blocks/lab_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from hangar_rooms import Room, A, OUT, ramp, periodic, hexc, lerp
from paintlib import dither_levels, rng
from fr_muebles import fr_pc, fr_pc_back, bw_counter, bw_laptop, bw_paper, office_chair, LAB_COUNTER
from sotano import Floor

W, H = 30, 18
r = Room(W, H); R = r.R
MAT = (3, 4)                                                                    # la salida (felpudo), abajo a la izquierda
def cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}

# =============================== SUELO Y PAREDES ===============================
# moqueta verde de placas de 2x2 casillas, claras y oscuras alternadas (como la del laboratorio de MGS1)
CARPET = ramp("#33503f", "#355342", "#385645", "#3b5948")[dither_levels(0.35 + periodic(64, 611, ((3, 1.0), (1.2, 0.6))) * 0.5, 4, 0.4)].copy()
cr = rng(612).random((64, 64)); CARPET[cr > 0.992] = hexc("#46664f")
chk = (np.add.outer(np.arange(64) // 32, np.arange(64) // 32) % 2 == 1)
CARPET[chk] = (CARPET[chk].astype(int) - 8).clip(0, 255).astype(np.uint8)
r.floor(1, 3, 28, 16, CARPET); r.shell(1, 3, 28, 16, mat=MAT)
# la pared del fondo, de paneles verdes (la del laboratorio), sobre la de acero de shell: mas oscura abajo, juntas cada 3 casillas y el zocalo
X0, X1 = 1 * A, 29 * A
for k, yy in enumerate(range(0, 3 * A)): R(X0, yy, X1, yy + 1, lerp("#5f7a6c", "#3d5247", k / (3 * A - 1)))
for xx in range(X0, X1, 48):
    R(xx, 0, xx + 2, 3 * A, "#4a6256"); R(xx, 0, xx + 1, 3 * A, "#7a9585")
R(X0, A + 6, X1, A + 7, "#4a6256")                                                # (la junta de en medio, entre las dos placas)
R(X0, 0, X1, 3, "#83a090"); R(X0, 3 * A - 5, X1, 3 * A - 3, "#2f4038"); R(X0, 3 * A - 3, X1, 3 * A, "#25332c")   # canto de arriba y zocalo
# carteles de la pared (MGS1: Policenauts y una foto de los Orbital Frames de Zone of the Enders, otros juegos de Kojima): pixel art de Gemini
# (work/gemini/posters, de referencias/poster_*.png), reducido al hueco de encima de las consolas cogiendo el color que mas se repite (sin
# emborronar), con su marco y su sombra en la pared; y las notas clavadas
def poster(img, X, Y):
    p = Image.open(img).convert("RGBA"); w, h = p.size
    R(X - 1, Y - 1, X + w + 1, Y + h + 1, "#20292a"); r.obj.alpha_composite(p, (X, Y)); R(X - 1, Y + h + 1, X + w + 1, Y + h + 3, (8, 12, 22, 70))
poster("work/gemini/posters/pol_D_24.png", 12 * A + 2, 2)
poster("work/gemini/posters/zoe_B_31.png", 20 * A + 4, 5)
for nx, ny, w, h in ((24 * A + 4, 8, 10, 13), (25 * A + 2, 10, 12, 9), (26 * A + 2, 7, 9, 12)):   # notas clavadas
    R(nx, ny, nx + w, ny + h, "#e6e3d6"); R(nx, ny, nx + w, ny + 1, "#f6f4ec"); R(nx + w // 2 - 1, ny + 1, nx + w // 2 + 1, ny + 3, "#c0443a")
    for ly in range(ny + 4, ny + h - 2, 3): R(nx + 2, ly, nx + w - 2, ly + 1, "#9fa29a")
    R(nx, ny + h, nx + w, ny + h + 1, (8, 12, 22, 70))

# =============================== MUEBLES ===============================
# la salita de cristal (a la izquierda): abajo, la pared de cristal de las oficinas del B1 (sotano.Floor.face "glass", baja, de 2 filas), con
# el paso en x 4-5 abierto de arriba abajo entre dos montantes (como la entrada de las oficinas); a la derecha, la mampara vertical (x 7)
Floor.glass_v(r, 7, 3, 11)                                                       # la mampara vertical (sotano.Floor.glass_v)
Floor.face(r, 1, 6, 11, "glass", True, 2)
r.blocked -= cells(1, 10, 6, 10); r.high |= cells(1, 10, 6, 10)                 # (se pasa por detras, tapado por el cristal)
GX0 = 4 * A                                                                     # el paso: sin cristal (ni su sombra) y un montante de acero a cada lado
r.obj.paste((0, 0, 0, 0), (GX0, 10 * A, GX0 + 2 * A, 12 * A + 6))
for ex in (GX0 - 3, GX0 + 2 * A):                                               # (del alto del cristal)
    R(ex, 10 * A, ex + 3, 12 * A, "#46585f"); R(ex + (2 if ex < GX0 else 0), 10 * A, ex + (3 if ex < GX0 else 1), 12 * A, "#6b7f87")
r.blocked -= cells(4, 10, 5, 11); r.high -= cells(4, 10, 5, 10)
# el superordenador de la salita, contra la pared de la izquierda: armario largo de servidores, en 3/4 (tapa con rejillas, frente en sombra
# abajo, pilotos). Arriba, contra la pared del fondo, donde estaba la mesa (el autor), las dos maquinas de Otacon: la de revivir fosiles y la de
# cambiar formas (tools/maquinas_lab.py, sus eventos en tools/lab_events.rb)
MACHINES = {"fosil": 2, "forma": 4}                                            # (su columna de la izquierda; de 2 de ancho, con los pies en
for name, mx in MACHINES.items():                                               #   la fila 3: se usan desde la 4)
    r.obj.alpha_composite(Image.open(f"work/blocks/maquina_{name}.png").convert("RGBA"), (mx * A, 4 * A - 48))
r.block(2, 3, 4, 1)
SX0, SX1, SY0, SY1 = 1 * A + 1, 3 * A - 2, 5 * A + 2, 10 * A - 2
fr = r.box3q(SX0, SY0, SX1, SY1, 4 * A - 6, "#4c575d", "#3a444a", "#262e33", "#7d8a91", "#1b2125")
for yy in range(SY0 + 4, SY0 + 4 * A - 10, 6):                                  # rejillas de la tapa y pilotos
    R(SX0 + 3, yy, SX1 - 3, yy + 1, "#323b40")
    R(SX1 - 6, yy + 2, SX1 - 4, yy + 4, ("#6fd0c4", "#e0953a", "#6fd0c4", "#d8dcd2")[(yy // 6) % 4])
R(SX0 + 4, fr + 2, SX1 - 4, fr + 4, "#4f5d64")
r.block(1, 5, 2, 5)
# las dos taquillas de Hal, contra la pared a la izquierda de las consolas: son eventos (charset taquilla, tools/locker_sprite.py: se abren y
# uno se puede meter dentro); aqui solo su sombra en el suelo. La casilla de cada una no se bloquea: la bloquea su evento
LOCKERS = [(9, 3), (10, 3)]
r.shadow(9 * A + 1, 4 * A - 1, 11 * A - 1, 4)
# consolas con monitores (Room.console, las de la sala de tortura): dos tramos contra la pared del fondo; a la derecha de cada uno, la
# consola baja (fila 5-6: mostrador con el ordenador) que hace la "¬"; entre los dos, el bloque del medio
CY = 2                                                                          # (contra la pared, como la mesa de la salita)
r.console(12, CY, 7, "down", per=2, pad=(2, 0)); r.console(19, CY, 10, "down", per=2, pad=(0, 0), no_buttons=(19,))   # (empalmados en x 19 y, el segundo, pegado a la pared; los
for k in range(2): R(20 * A + 1 + k * 6, CY * A - 4 + 16, 20 * A + 4 + k * 6, CY * A - 4 + 18, ("#e0953a", "#6fd0c4")[k])   #   botones del primer trozo, a la derecha de su bajada)   # (el primero llega a x 18: encima de su segunda bajada)
for x in (22, 26): office_chair(r, x, CY + 2)                        # sillas (las de las celdas): delante de las consolas (sin la de la
#                                                                       izquierda: el autor; ahi se pone Otacon en el posjuego, OTACON_VR)
# la silla de la derecha, ademas, como evento "Respaldo" (charset silla_lab: la misma silla, sin su sombra), para que Otacon, sentado en ella
# en su charla (tools/lab_events.rb), quede detras del respaldo
_ch = Room(3, 2); office_chair(_ch, 1, 1)
_f = _ch.obj.crop((A // 2, 0, A // 2 + 2 * A, 2 * A)); _a = np.asarray(_f).copy(); _a[_a[..., 3] < 255] = 0
_f = Image.fromarray(_a); _sheet = Image.new("RGBA", (8 * A, 8 * A), (0, 0, 0, 0))
for _i in range(16): _sheet.alpha_composite(_f, ((_i % 4) * 2 * A, (_i // 4) * 2 * A))
_sheet.resize((16 * A, 16 * A), Image.NEAREST).save(OUT + "silla_lab.png")
for x in (18, 19, 28):                                                          # (la bajada de cada tramo: del mismo acero que la consola,
    BX0, BX1, BY0, BY1 = x * A + 2, (x + 1) * A - (0 if x == 28 else 2), CY * A + 10, (CY + 4) * A - 3     #   su tablero sigue hacia abajo, con una pantallita)
    fr = r.box3q(BX0, BY0, BX1, BY1, BY1 - BY0 - 16, "#8a9a98", "#4b5a58", "#2f3a39", "#b3c3c1", "#222c2b")
    R(BX0 + 1, BY0, BX1 - 1, BY0 + 1, "#8a9a98")                                # (sin canto donde empalma con la consola)
    R(BX0 + 3, BY0 + 22, BX1 - 3, BY0 + 31, "#2c4a4c"); R(BX0 + 4, BY0 + 23, BX1 - 4, BY0 + 25, "#7fe0d4"); R(BX0 + 4, BY0 + 27, BX1 - 6, BY0 + 28, "#4fa39c")
    for k in range(2): R(BX0 + 3 + k * 5, BY0 + 34, BX0 + 6 + k * 5, BY0 + 36, ("#e0953a", "#6fd0c4")[k])
    r.block(x, CY + 2, 1, 2)
# (en medio, dos bajadas juntas: la del final del primer tramo, en x 18, y la del principio del segundo, en x 19)
# las dos mesas del centro (mostrador de Blanco/Negro): la L invertida arriba a la derecha y la L abajo a la izquierda, con ordenadores,
# portatiles y papeles
L_INV = cells(14, 9, 24, 10) | cells(24, 11, 24, 13)                              # (los tramos horizontales, de dos de fondo, como las mesas del B1)
L_ = cells(11, 10, 11, 12) | cells(11, 13, 21, 14)
office_chair(r, 12, 12, facing=2)                                               # la silla del ordenador de abajo a la izquierda, enfrente y de cara: detras
bw_counter(r, L_INV, colors=LAB_COUNTER); bw_counter(r, L_, colors=LAB_COUNTER)   #   de la mesa y del ordenador (se dibuja antes: la tapan)
for x in (16, 20): office_chair(r, x, 11)                                       # y delante de la L invertida (despues de la mesa: su respaldo la tapa)
for px, py in ((15 * A + 3, 10 * A - 13), (20 * A + 3, 10 * A - 13)): r.obj.alpha_composite(fr_pc(), (px, py))   # (los de arriba, de cara, en la parte de delante de la mesa)
for px, py in ((12 * A + 1, 13 * A - 7), (18 * A + 3, 13 * A - 7)): r.obj.alpha_composite(fr_pc_back(), (px, py))   # los de abajo, mirando hacia arriba: se
r.high |= {(12, 12), (13, 12), (18, 12), (19, 12)}                              #   ve su trasera, en el fondo de la mesa (asoman por encima: tapan a quien pasa detras)
for k, (cx_, py) in enumerate(((24, 11 * A - 2), (11, 11 * A - 2))):                # (centrados en su casilla, sin salirse de la mesa)
    lp = bw_laptop(k); r.obj.alpha_composite(lp, (cx_ * A + (A - lp.width) // 2, py))
for k, (px, py) in enumerate(((18 * A + 4, 9 * A + 2), (23 * A + 2, 9 * A + 3), (11 * A + 3, 13 * A + 2), (16 * A + 4, 14 * A + 3), (24 * A + 1, 12 * A + 4))):
    r.obj.alpha_composite(bw_paper(k % 4), (px, py))
# el banco largo contra la pared derecha
bw_counter(r, cells(28, 9, 28, 14), colors=LAB_COUNTER)
for k, py in enumerate((9 * A + 4, 11 * A + 6, 13 * A + 2)): r.obj.alpha_composite(bw_paper((k + 1) % 4), (28 * A + 2, py))

# todo lo que se pisa, alcanzable desde la salida (y la columna x 8, entre la salita y las taquillas, donde va la escena del Ninja); y delante de lo que se usa (la taquilla, los objetos), una casilla libre
WALK = r.walk - r.blocked
seen, todo = set(), [(MAT[0], 16)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
for c in ((9, 3), (10, 3), (9, 4), (10, 4), (8, 3), (8, 5), (8, 8), (8, 12), (2, 10), (4, 5), (27, 10), (27, 16)): assert c in seen, f"no se llega a {c}"
# capas: nada opaco en una casilla que se pisa sin prioridad (salvo el felpudo, que va en el suelo)
_o = np.asarray(r.obj)[..., 3]
loose = [(x, y) for x, y in sorted(WALK - r.high) if (x, y) not in {(MAT[0], 16), (MAT[1], 16)} and (_o[y * A:(y + 1) * A, x * A:(x + 1) * A] == 255).any()]
assert not loose, f"asoma sin prioridad: {loose}"
r.save("lab", "Shadow Moses Lab")
json.dump({"exit": [[x, 16] for x in range(MAT[0], MAT[1] + 1)], "lockers": [list(c) for c in LOCKERS], "hal": [8, 5], "ninja": [8, 8],
           "chair": [26, CY + 2], "otacon_vr": [14, CY + 2], "bed": [17, CY + 2], "items": {"ration": [2, 10], "ammo": [[4, 5], [27, 10], [27, 16]]}}, open(OUT + "lab_points.json", "w"))
# vista para el autor: el original al lado del nuestro, a la misma altura
o = Image.open("work/capturas/lab_original.png").convert("RGB"); m = Image.open(OUT + "lab_preview.png").convert("RGB").resize((W * A * 2, H * A * 2), Image.NEAREST)
oh = m.height; o = o.resize((int(o.width * oh / o.height), oh))
cmp_ = Image.new("RGB", (o.width + m.width + 20, oh), (22, 26, 30)); cmp_.paste(o, (0, 0)); cmp_.paste(m, (o.width + 20, 0))
cmp_.save("work/capturas/lab_original_vs_nuestro.png"); m.save("work/capturas/lab_mapa.png")
print(f"laboratorio: {W}x{H}; {len(r.walk - r.blocked)} casillas transitables")
