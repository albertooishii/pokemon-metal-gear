#!/usr/bin/env python3
"""Sala de tortura (MGS1, junto a las celdas del B1; referencias/tortura_mgs1_*.png), con los bloques de los interiores
(Room de tools/blocks/hangar_rooms.py): suelo de planchas de acero verdoso, muro de paneles al fondo y, contra el, la
maquina de tortura (marco de acero con abrazaderas para munecas y tobillos y un pilar a cada lado: Gemini, opcion D,
work/gemini/tortura/maquina_D_px.png); a la izquierda la consola con su pantalla, a la derecha dos armarios de equipos,
tiras de luz naranja en la pared y cables por el suelo. Salida como en Pokemon (felpudo de dos de ancho abajo) y, a la derecha,
la salida lateral de B/N (Room.side_exit) con una puerta corredera de nivel 6, por la que se va Wolf.
Salida en work/blocks/tortura_*. Ademas, el recuerdo de la fuga (MGS1: Liquid, Ocelot y Mantis con el Jefe atado):
work/capturas/tortura_escena.png y, con --install, Graphics/Pictures/flash_tortura.png (a pantalla completa).
Uso: python3 tools/blocks/tortura_blocks.py [--install]"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from hangar_rooms import Room, A, OUT, ramp, periodic, hexc, lerp
from paintlib import dither_levels

# suelo: planchas de acero verdoso de 2x2 casillas (el tono de la sala en MGS1), con juntas
PLATE = ramp("#3f4b49", "#43504d", "#475451", "#4b5855")[dither_levels(0.3 + periodic(64, 131, ((10, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32):
    PLATE[:, g] = hexc("#33403e"); PLATE[g, :] = hexc("#33403e"); PLATE[1:, g + 1] = hexc("#57646a"); PLATE[g + 1, 1:] = hexc("#57646a")

W, H = 15, 11                                                                       # (la columna 14: el muro de fuera de la salida de la derecha)
r = Room(W, H)
r.floor(1, 3, 12, 9, PLATE); r.shell(1, 3, 12, 9, mat=(6, 7))
r.side_exit(13, 6, 3, PLATE, door=True)                                             # la salida de la derecha (por la que se va Wolf), como en B/N,
Room.plaque(r, 13 * A + 4, 4 * A + 2, 6)                                            #   con su corredera (tools/door_side.py) y la placa de nivel 6
R = r.R
# tiras de luz naranja en la pared del fondo, sobre la consola y los armarios (con su resplandor)
for x0, x1 in ((1 * A + 2, 4 * A - 2), (10 * A + 2, 13 * A - 2)):
    R(x0, 2 * A - 2, x1, 2 * A + 2, (230, 140, 40, 70)); R(x0, 2 * A - 1, x1, 2 * A + 1, "#e0953a"); R(x0, 2 * A - 1, x1, 2 * A, "#ffd08a")
r.console(1, 3, 2, "down")                                                          # la de la consola de la tortura (a la izquierda)
r.console(2, 9, 2, "up"); r.console(10, 9, 2, "up")                                   # detras de ellos, contra la pared de abajo, a los lados de la puerta
# armarios de equipos (derecha): dos bloques altos de acero con paneles y pilotos
for x in (11, 12):                                                                  # (pegados al muro de la derecha: simetricos a la consola)
    X0, X1, Y1 = x * A + 1, (x + 1) * A - 1, 5 * A - 1
    fr = r.box3q(X0, 2 * A + 6, X1, Y1, 7, "#7f8f8d", "#5e6e6c", "#3f4d4b", "#a9b8b6", "#263231")
    R(X0 + 3, fr + 3, X1 - 3, fr + 12, "#33403e"); R(X0 + 3, fr + 3, X1 - 3, fr + 4, "#4f5d5b")
    for k, c in enumerate(("#6fd0c4", "#e0953a", "#6fd0c4")): R(X0 + 4 + k * 3, fr + 15, X0 + 6 + k * 3, fr + 17, c)
    for yy in range(fr + 20, Y1 - 3, 4): R(X0 + 3, yy, X1 - 3, yy + 1, "#34413f")
    r.block(x, 3, 1, 2); r.high.add((x, 2))
# la maquina de tortura, en el centro contra el fondo (sobre la columna 7: el atado queda en su casilla, 7,5)
m = np.asarray(Image.open("work/gemini/tortura/maquina_D_px.png").convert("RGBA")).copy()
cr, cg, cb = [m[..., c].astype(int) for c in range(3)]
m[(cr > 200) & (cg < 80) & (cb > 200), 3] = 0                                   # (sin el magenta)
blu = (m[..., 3] > 0) & (cb > cr + 30) & (cb > cg + 10)                        # su sombra azul de Gemini -> la nuestra, gris azulada
m[blu] = (8, 12, 22, 100)
mi = Image.fromarray(m); bb = mi.getbbox(); mi = np.asarray(mi.crop(bb)).copy()
hw = mi.shape[1] // 2; mi[:, :hw] = mi[:, mi.shape[1] - hw:][:, ::-1]           # simetrica: la mitad izquierda, espejo de la derecha
mi = Image.fromarray(mi)
MX = 7 * A + 8 - mi.width // 2; MY = 6 * A - mi.height                         # apoyada en el suelo de la fila 5, contra el muro
# cables por el suelo, de la consola al pilar izquierdo de la maquina (se meten bajo su base)
ma = np.asarray(mi)[..., 3]
foot = [y for y in range(ma.shape[0]) if (ma[y] == 255).any()][-1]               # ultima fila del pilar izquierdo
PX = MX + int(np.nonzero(ma[foot - 6] == 255)[0][0]) + 4                        # (el cable entra bajo su base)
for k, (dx, c) in enumerate(((0, "#1f2626"), (5, "#262e2e"))):
    cx, cy = 2 * A + 6 + dx, 6 * A - 7 + dx
    R(cx, 5 * A - 4, cx + 2, cy + 2, c); R(cx, cy, PX, cy + 2, c); R(cx + 2, cy - 1, PX, cy, "#3a4646")
r.obj.alpha_composite(mi, (MX, MY))
r.block(5, 3, 5, 3)
r.save("tortura", "Shadow Moses Tortura")
json.dump({"machine": [7, 5], "exit": [[6, 9], [7, 9]], "console": [2, 4], "side_exit": [[13, 6], [13, 7]], "side_door": [14, 7]}, open(OUT + "tortura_points.json", "w"))

# el recuerdo de la fuga: la sala con el Jefe atado (subido al centro de la maquina) y, de izquierda a derecha, Mantis,
# Liquid y Ocelot mirando a la maquina; centrada en una imagen del tamano de la pantalla (el tono lo pone MGFlash)
G = 2 * A
scene = Image.open(OUT + "tortura_preview.png").convert("RGBA")
def put(name, x, y, row=0, dx=0, dy=0, src="game/Graphics/Characters/"):
    b = Image.open(f"{src}{name}.png").convert("RGBA"); fw, fh = b.width // 4, b.height // 4
    scene.alpha_composite(b.crop((0, row * fh, fw, (row + 1) * fh)), (x * G + G // 2 - fw // 2 + dx, (y + 1) * G - fh + dy))
put("anderson_brazos", 7, 5, 0, dx=2, dy=-42)
put("mantis", 5, 7, 3); put("liquid", 7, 7, 3); put("ocelot", 9, 7, 3)
put("door_side", 14, 7, src="work/blocks/")                                     # (la corredera de la derecha, cerrada: tools/door_side.py)
full = Image.new("RGBA", (512, 384), (11, 14, 20, 255)); full.alpha_composite(scene, ((512 - scene.width) // 2, (384 - scene.height) // 2))
full.convert("RGB").save("work/capturas/tortura_escena.png")
if "--install" in sys.argv: full.convert("RGB").save("game/Graphics/Pictures/flash_tortura.png")
