#!/usr/bin/env python3
"""Ala de la sala de tortura (MGS1: tras la puerta 6 del B1 del Hangar; VGCartography, "Medical Room"; plano: work/planos/ala_plano.py),
con los bloques del sotano (sotano.Floor), como el B1:
  - Arriba, la sala de tortura (referencias/tortura_mgs1_*.png): suelo de planchas de acero verdoso, muro de paneles al fondo con tiras
    de luz naranja y, contra el, la maquina de tortura (Gemini, opcion D, work/gemini/tortura/maquina_D_px.png); a la izquierda la
    consola, a la derecha dos armarios de equipos y cables por el suelo. En su muro de la derecha, dos salidas laterales de B/N
    (Floor.side_exit, la puerta en la pared y el felpudo delante): arriba la puerta 6 (corredera de nivel 6, al B1: por ella se va Wolf)
    y debajo la del aseo (vater, lavabo y papelera).
  - Abajo, tras un muro de cristal con un tramo de acero en medio (la puerta doble por la que sale Liquid y entra Otacon, con su panel y
    su luz), la sala de la celda: la celda de Snake (de cristal, con su puerta; el catre), separada 3 casillas de la pared de la
    izquierda (se baja por ahi), y a la derecha el puesto de Johnny (su mesa, su silla y dos armarios).
Salida en work/blocks/tortura_*. Ademas, el recuerdo de la fuga (MGS1: Liquid, Ocelot y Mantis con el Jefe atado):
work/capturas/tortura_escena.png y, con --install, Graphics/Pictures/flash_tortura.png (a pantalla completa).
Uso: python3 tools/blocks/tortura_blocks.py [--install]"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from hangar_rooms import Room, ramp, periodic
from sotano import Floor, OUT, A, hexc, cells, SLAB, CELLF, WCF
from fr_muebles import office_chair
from paintlib import dither_levels

# suelo de la sala de tortura: planchas de acero verdoso de 2x2 casillas (el tono de la sala en MGS1), con juntas
PLATE = ramp("#3f4b49", "#43504d", "#475451", "#4b5855")[dither_levels(0.3 + periodic(64, 131, ((10, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32):
    PLATE[:, g] = hexc("#33403e"); PLATE[g, :] = hexc("#33403e"); PLATE[1:, g + 1] = hexc("#57646a"); PLATE[g + 1, 1:] = hexc("#57646a")

# =============================== PLANO ===============================
W, H = 21, 27
TORT = cells(1, 3, 12, 12)                                                      # la sala de tortura
BATH = cells(14, 10, 19, 12)                                                    # el aseo
ROOM = cells(1, 16, 19, 25)                                                     # la sala de la celda
CELL = cells(5, 21, 11, 25)                                                     # la celda (sus lados de cristal, en x 4 y 12, pegados a ella; el frente, pie en la 20)
DOOR6, BATH_DOOR = (13, 5), (13, 11)                                            # salidas laterales (la pared, la primera fila del hueco)
LDOOR = (6, 15)                                                                 # la puerta doble (x de la hoja izquierda, pie del muro)
CELL_DOOR = (8, 20)
BEHIND = cells(4, 18, 12, 19)                                                   # tras el frente de cristal de la celda (el paso): se pasa, tapado, de
                                                                                #   un lado a otro, por debajo de lo alto de sus lados
WALL_BEHIND = cells(1, 13, 12, 14) | cells(14, 13, 19, 13)                      # y tras el muro de la puerta doble: en la sala de tortura se baja hasta la
                                                                                #   altura de la puerta, pegado al cristal (como en la celda); en el aseo, de
                                                                                #   acero, una fila (asoma la cabeza: mas abajo no se le veria)
DESK, CHAIR = (14, 21, 4), (16, 23)                                             # el puesto de Johnny (la mesa del vigilante del B1)
COT = (10, 25)                                                                  # (en horizontal, abajo a la derecha: la almohada a la derecha)

F = Floor(W, H); R = F.R
F.paint(TORT | cells(1, 13, 12, 15), PLATE)                                     # (bajo el cristal, el suelo de detras)
F.paint(ROOM - CELL, SLAB); F.paint(CELL, CELLF); F.paint(BATH, WCF)

# =============================== MUROS ===============================
F.face(1, 12, 2, "steel", top=False)                                            # el fondo de la sala de tortura
for x0, x1 in ((1 * A + 2, 4 * A - 2), (10 * A + 2, 13 * A - 2)):              # tiras de luz naranja, sobre la consola y los armarios
    R(x0, A - 2, x1, A + 2, (230, 140, 40, 70)); R(x0, A - 1, x1, A + 1, "#e0953a"); R(x0, A - 1, x1, A, "#ffd08a")
F.caps([(0, 0, 0, 25), (13, 13, 0, 12), (20, 20, 7, 25)])
F.side_exit(*DOOR6, PLATE)                                                      # la puerta 6, al B1 (por ella se va Wolf), y su placa de nivel 6
Room.plaque(F, DOOR6[0] * A + 4, (DOOR6[1] - 2) * A + 2, 6)
F.side_exit(*BATH_DOOR, PLATE, to=WCF)                                          # la del aseo
F.face(1, 4, 15, "glass", True); F.face(5, 8, 15, "steel", True); F.face(9, 12, 15, "glass", True)   # entre las dos salas
F.face(13, 19, 15, "steel", True)                                               # la pared de la sala de la celda, bajo el aseo
F.face(14, 19, 9, "tile", True)                                                 # la del fondo del aseo
F.face(5, 11, CELL_DOOR[1], "glass", True)                                      # el frente de la celda
F.behind |= BEHIND | WALL_BEHIND; F.blocked -= BEHIND | WALL_BEHIND
GAPS = F.door_gaps([LDOOR, (LDOOR[0] + 1, LDOOR[1]), CELL_DOOR])
GLASS_BASE = F.glass_base([(1, 4, 15, "glass"), (9, 12, 15, "glass"), (5, 11, CELL_DOOR[1], "glass")], BEHIND | WALL_BEHIND)   # (su pie, tambien; despues
                                                                                #   de los huecos de las puertas, que se quedan como estan)
DX, DY = (LDOOR[0] + 1) * A, (LDOOR[1] - 1) * A                                 # la doble: sin el poste del medio, con la sombra del dintel seguida
F.obj.paste((0, 0, 0, 0), (DX - 3, DY + 2, DX + 3, (LDOOR[1] + 1) * A - 2)); R(DX - 3, DY + 2, DX + 3, DY + 5, (8, 12, 22, 110))
for gx, right in ((4, True), (12, False)):                                      # los lados de la celda (pegados a ella), del alto del frente al
    F.glass_v(gx, 21, 25, right=right, t=(CELL_DOOR[1] - 2) * A, b=26 * A)      #   muro de abajo: su casilla no se pisa desde el pie del frente (Snake se veria
    F.blocked |= cells(gx, CELL_DOOR[1], gx, 25)                                #   encima del cristal; lo de arriba, tras el frente, si)
CORNERS = {(4, CELL_DOOR[1]), (12, CELL_DOOR[1])}                               # salvo sus dos esquinas de la celda, a la altura del pie de su frente: se
F.blocked -= CORNERS; GLASS_BASE |= CORNERS                                     #   pisan por fuera, pegado al cristal y tapado por el (como el pie)
for c in CORNERS: F.pri[c] = max(F.pri.get(c, 0), 1)
R(0, 26 * A, W * A, 26 * A + 7, "#3e4950"); R(0, 26 * A, W * A, 26 * A + 2, "#5a6770"); R(0, 26 * A + 6, W * A, 26 * A + 7, "#262d33")   # muro de abajo, fino
F.blocked |= cells(0, 26, W - 1, 26)
# la puerta doble: su panel a la izquierda (como en MGS1) y una luz encima
PX, PY = LDOOR[0] * A - 14, (LDOOR[1] + 1) * A - 27
R(PX, PY + 8, PX + 7, PY + 20, "#26323e"); R(PX + 1, PY + 10, PX + 6, PY + 13, "#6fd0c4"); R(PX + 1, PY + 15, PX + 6, PY + 16, "#4f5b63")
LY = (LDOOR[1] - 2) * A + 9
R(LDOOR[0] * A + 4, LY, (LDOOR[0] + 2) * A - 4, LY + 3, "#bfe8e4"); R(LDOOR[0] * A + 4, LY + 3, (LDOOR[0] + 2) * A - 4, LY + 4, "#5e8f8c")

# =============================== SALA DE TORTURA ===============================
Room.console(F, 1, 2, 2, "down")                                               # la consola de la tortura (a la izquierda, contra la pared)
Room.console(F, 2, 9, 2, "up"); Room.console(F, 10, 9, 2, "up")                 # las de abajo, hacia el medio de la sala (sin estorbar el paso)
def cabinet(x, y):                                                              # armario de equipos: bloque alto de acero con paneles y pilotos
    X0, X1, Y1 = x * A + 1, (x + 1) * A - 1, (y + 2) * A - 1
    fr = Room.box3q(F, X0, (y - 1) * A + 6, X1, Y1, 7, "#7f8f8d", "#5e6e6c", "#3f4d4b", "#a9b8b6", "#263231")
    R(X0 + 3, fr + 3, X1 - 3, fr + 12, "#33403e"); R(X0 + 3, fr + 3, X1 - 3, fr + 4, "#4f5d5b")
    for k, c in enumerate(("#6fd0c4", "#e0953a", "#6fd0c4")): R(X0 + 4 + k * 3, fr + 15, X0 + 6 + k * 3, fr + 17, c)
    for yy in range(fr + 20, Y1 - 3, 4): R(X0 + 3, yy, X1 - 3, yy + 1, "#34413f")
    F.block(x, y, 1, 2); F.high.add((x, y - 1))
for x in (11, 12): cabinet(x, 2)                                                # (contra la pared y pegados al muro de la derecha: simetricos a la consola)
# la maquina de tortura, en el centro contra el fondo (sobre la columna 7: el atado queda en su casilla, 7,5)
m = np.asarray(Image.open("work/gemini/tortura/maquina_D_px.png").convert("RGBA")).copy()
cr, cg, cb = [m[..., c].astype(int) for c in range(3)]
m[(cr > 200) & (cg < 80) & (cb > 200), 3] = 0                                   # (sin el magenta)
blu = (m[..., 3] > 0) & (cb > cr + 30) & (cb > cg + 10)                        # su sombra azul de Gemini -> la nuestra, gris azulada
m[blu] = (8, 12, 22, 100)
mi = Image.fromarray(m); bb = mi.getbbox(); mi = np.asarray(mi.crop(bb)).copy()
hw = mi.shape[1] // 2; mi[:, :hw] = mi[:, mi.shape[1] - hw:][:, ::-1]           # simetrica: la mitad izquierda, espejo de la derecha
mi = Image.fromarray(mi)
# la maquina por delante: el mismo dibujo en un charset (su primer fotograma), para un evento en su casilla (7,5) que tapa a quien pasa
# por detras de ella (Snake, al vestirse: tortura_events.rb); sin su sombra, que ya esta en el suelo
ov = np.asarray(mi).copy(); ov[ov[..., 3] < 255, 3] = 0
ov = Image.fromarray(ov).resize((mi.width * 2, mi.height * 2), Image.NEAREST)
sheet = Image.new("RGBA", (ov.width * 4, ov.height * 4), (0, 0, 0, 0)); sheet.paste(ov, (0, 0)); sheet.save(OUT + "maquina_delante.png")
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/maquina_delante.png")
MX = 7 * A + 8 - mi.width // 2; MY = 6 * A - mi.height                         # apoyada en el suelo de la fila 5, contra el muro
ma = np.asarray(mi)[..., 3]                                                     # cables por el suelo, de la consola al pilar izquierdo
foot = [y for y in range(ma.shape[0]) if (ma[y] == 255).any()][-1]               #   de la maquina (se meten bajo su base)
PXc = MX + int(np.nonzero(ma[foot - 6] == 255)[0][0]) + 4
for k, (dx, c) in enumerate(((0, "#1f2626"), (5, "#262e2e"))):
    cx, cy = 2 * A + 6 + dx, 6 * A - 7 + dx
    R(cx, 4 * A - 4, cx + 2, cy + 2, c); R(cx, cy, PXc, cy + 2, c); R(cx + 2, cy - 1, PXc, cy, "#3a4646")
F.obj.alpha_composite(mi, (MX, MY))
F.block(5, 3, 5, 3)

# =============================== ASEO Y SALA DE LA CELDA ===============================
F.sink(15, 10, pedestal=False); F.toilet(17, 10); F.bin(19, 12)                # el lavabo a la izquierda y el vater (MGS1), y su papelera
F.cot(*COT, horizontal=True)                                                    # el catre de la celda, abajo a la derecha
F.guard_desk(*DESK, seat=CHAIR[0]); office_chair(F, *CHAIR)                                    # el puesto de Johnny
for x in (18, 19): cabinet(x, 15)                                               # y sus armarios, contra la pared (como los de la sala de tortura)

# =============================== GUARDAR ===============================
FLOOR = TORT | BATH | ROOM | GAPS | BEHIND | WALL_BEHIND | GLASS_BASE | cells(BATH_DOOR[0], BATH_DOOR[1], BATH_DOOR[0], BATH_DOOR[1] + 1)
WALK = {c for c in FLOOR if c not in F.blocked}
F.shadow(16 * A + 1, 17 * A - 1, 17 * A - 1)                                      # la de la taquilla de la 16,16 (tortura_events.rb)
n = F.save("tortura", "Shadow Moses Tortura", WALK)
json.dump({"machine": [7, 5], "console": [2, 3], "case": [4, 3], "side_exit": [[12, DOOR6[1]], [12, DOOR6[1] + 1]], "side_door": [13, DOOR6[1] + 1],
           "bath_door": [13, BATH_DOOR[1] + 1], "bin": [19, 12],
           "liquid_door": list(LDOOR), "cell_door": list(CELL_DOOR), "cell": [5, 21, 11, 25], "cot": list(COT), "desk": list(DESK),
           "items": {"servidores": [17, 16], "esquina": [1, 25]}},                # (a la izquierda de los armarios de Johnny y abajo a la izquierda)
          open(OUT + "tortura_points.json", "w"))
print(f"tortura: {n} tiles, {len(WALK)} casillas transitables")

# el recuerdo de la fuga: la sala con el Jefe atado (subido al centro de la maquina) y, de izquierda a derecha, Mantis,
# Liquid y Ocelot mirando a la maquina; la sala de tortura, del tamano de la pantalla (el tono lo pone MGFlash)
G = 2 * A
scene = Image.open(OUT + "tortura_preview.png").convert("RGBA").crop((0, 0, 16 * G, 12 * G))
def put(name, x, y, row=0, dx=0, dy=0, src="game/Graphics/Characters/"):
    b = Image.open(f"{src}{name}.png").convert("RGBA"); fw, fh = b.width // 4, b.height // 4
    scene.alpha_composite(b.crop((0, row * fh, fw, (row + 1) * fh)), (x * G + G // 2 - fw // 2 + dx, (y + 1) * G - fh + dy))
put("anderson_brazos", 7, 5, 0, dx=2, dy=-42)
put("mantis", 5, 7, 3); put("liquid", 7, 7, 3); put("ocelot", 9, 7, 3)
put("door_side", DOOR6[0], DOOR6[1] + 1, src="work/blocks/")                  # (la corredera de la derecha, cerrada: tools/door_side.py)
scene.convert("RGB").save("work/capturas/tortura_escena.png")
if "--install" in sys.argv: scene.convert("RGB").save("game/Graphics/Pictures/flash_tortura.png")
