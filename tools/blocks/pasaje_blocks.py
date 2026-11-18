#!/usr/bin/env python3
"""Pasaje subterraneo (MGS1, cap. 22; plano aprobado work/planos/pasaje_plano.py, capturas referencias/pasaje_subterraneo/): de la puerta 7 del
almacen de Raven a la puerta 7 de la base subterranea de mantenimiento. Con el hormigon y los muros del Pasillo de Wolf (nieve.CONC,
acantilado.wall_band), la barandilla del juego y, para el agua, las cascadas y la corriente del kit B/N (autotiles animados) en el verde
apagado de las aguas residuales radiactivas. De abajo arriba:
  - la puerta 7 del almacen (abajo, su hueco) y el pasillo entre muros, con dos trampillas seguidas (las de la Armeria: trampillas.rb);
  - el rellano, con la barandilla sobre el rio, que sale del tubo grande de la derecha y corre hacia la izquierda;
  - el puentecito con barandillas y los escalones a la pasarela de arriba: a la izquierda, la puerta 7 de la base, y mas alla el tubo
    doblado y la cascada que sale de un tunel del fondo y cae al rio (el autor); a la derecha, la cornisa.
Salida en work/blocks/: tileset, pasaje_blocks.json, pasaje_points.json, los autotiles del agua y la vista previa.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/pasaje_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT, lerp, hexc
from nieve import CONC, periodic
from acantilado import wall_band
from compuerta import exit_gap
from hangar_rooms import Room
from pasarela import flight_up
from trapdoor import frames as trap_frames
import barandilla

W, H = 34, 34
# =============================== PLANO (el aprobado) ===============================
WALKWAY = cells(6, 4, 21, 7)                                                    # la pasarela de arriba (su cara, filas 8-9)
LEDGE = cells(22, 4, 32, 5)                                                     # la cornisa (su cara, filas 6-7; debajo, el rio)
STEPS = cells(15, 8, 16, 9)                                                     # escalones de la pasarela al puente
BRIDGE = cells(15, 10, 16, 13)
LANDING = cells(5, 14, 26, 17)
CORRIDOR = cells(14, 18, 17, 32)
EXIT = (15, 16)                                                                 # la puerta 7 del almacen (fila 33)
DOOR = (8, 3)                                                                   # la puerta 7 de la base (x izquierda, pie del muro): dos de ancho
FALL = (0, 3)                                                                   # la cascada (columnas): tunel en el muro (filas 1-2), cresta (3),
                                                                                #   cae (4-9) y su espuma en el rio (10)
PIPE = (4, 5)                                                                   # el tubo doblado, entre la cascada y la pasarela
TUBE = (29, 33)                                                                 # el tubo grande del que sale el rio (filas 6-13)
RIVER = (cells(0, 10, 28, 13) | cells(22, 8, 28, 9)) - BRIDGE                   # (bajo la cornisa, mas ancho)
TRAPS = [(15, 23, 2, 2), (15, 26, 2, 2)]                                        # x, y, ancho, alto: una tras otra en medio del pasillo
RATION = (15, 20)
AMMO = [(7, 6), (30, 4), (31, 4), (32, 5)]                                      # municion (MGS1): junto a la puerta y al fondo de la cornisa
WILD = [(8, 15), (24, 16), (11, 6), (19, 5)]                                    # (donde las camaras: salvajes que se ven por el mapa)

F = Floor(W, H); R, d, C = F.R, F.d, F.C
AW, AH = F.AW, F.AH
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m

# =============================== AGUA (kit B/N, recoloreada) ===============================
# las del kit (referencias/essentials_bw: Waterfall, Waterfall crest, Waterfall bottom, Water current west) al verde apagado del agua
# radiactiva: cada color, por su luz, a una rampa de 5 tonos (sigue siendo pixel art: los mismos pixeles, otra paleta)
RAMP = [hexc(c) for c in ("#17302b", "#25483e", "#3a6652", "#5f8c6c", "#a9c9a6")]
def recolor(src, dst):
    im = Image.open("referencias/essentials_bw/repo/Graphics/Autotiles/" + src + ".png").convert("RGBA"); a = np.asarray(im).copy()
    lum = a[..., :3] @ np.array([0.3, 0.55, 0.15]); vis = a[..., 3] > 0
    lo, hi = np.percentile(lum[vis], 2), np.percentile(lum[vis], 98)
    t = np.clip((lum - lo) / max(1, hi - lo), 0, 1) * (len(RAMP) - 1)
    i = np.floor(t).astype(int).clip(0, len(RAMP) - 2); f = (t - i)[..., None]
    rp = np.array(RAMP, float); a[..., :3] = (rp[i] * (1 - f) + rp[i + 1] * f).round().astype(np.uint8)
    Image.fromarray(a).save(OUT + dst + ".png"); return dst
CUR = recolor("Water current west", "Pasaje corriente")
FALLW = recolor("Waterfall", "Pasaje cascada")
CREST = recolor("Waterfall crest", "Pasaje cascada cresta")
FOAM = recolor("Waterfall bottom", "Pasaje cascada espuma")
WATER = (15, 0, 0)                                                              # (no se pisa)
F.autos = {c: (CUR, WATER) for c in RIVER}
F.autos.update({(x, 10): (FOAM, WATER) for x in range(FALL[0], FALL[1] + 1)})
F.autos.update({(x, y): (FALLW, WATER) for x in range(FALL[0], FALL[1] + 1) for y in range(4, 10)})
F.autos.update({(x, 3): (CREST, WATER) for x in range(FALL[0], FALL[1] + 1)})

# =============================== SUELO Y MUROS ===============================
# el hormigon del Pasillo de Wolf; los muros (wall_band): su cara de paneles de encofrado (la del Pasillo), mas oscura abajo, y su tapa clara;
# fuera, el vacio. El rio, la cascada y las caras de la pasarela y la cornisa, dentro del recinto (sin muro): se pintan encima
G = np.zeros((AH, AW, 3), np.uint8)
FACE = np.zeros((45, 48, 3))
for y in range(45): FACE[y] = lerp("#5d6676", "#373d49", y / 44)
FACE += (periodic(48, 212, ((2, 1.0),))[:45] * 10 - 5)[..., None]
for x in (0, 24): FACE[:, x] = hexc("#2f353f"); FACE[:, x + 1] = hexc("#6c7585")
for y in (15, 30): FACE[y] = FACE[y] * 0.78; FACE[y + 1] = FACE[y + 1] * 1.08
for tx in (7, 17, 31, 41):
    for ty in (7, 22, 37): FACE[ty:ty + 2, tx:tx + 2] = hexc("#2a2f38")
FACE = FACE.clip(0, 255)
HALL = cells(0, 4, W - 1, 13)                                                   # (de la pasarela al rio, de lado a lado)
valley = cmask(HALL | LANDING | CORRIDOR | {(x, 33) for x in EXIT})
conc = F.tiled(np.roll(CONC, 32, 1))
G[valley] = conc[valley]
wall_band(G, valley, FACE, (conc.astype(int) * 1.55).clip(0, 255).astype(np.uint8))
F.G[:] = G

def face(x0, x1, y0, y1):                                                       # cara de hormigon de una pasarela sobre el agua (px): la del muro,
    for yy in range(y0, y1):                                                    #   con su canto de luz arriba, mas oscura abajo y el pie en sombra
        k = (yy - y0) / max(1, y1 - y0 - 1)
        F.G[yy, x0:x1] = (FACE[int(k * 44), np.arange(x0, x1) % 48] * (1 - 0.25 * k)).astype(np.uint8)
    F.G[y0:y0 + 3, x0:x1] = hexc("#8c96a6"); F.G[y0 + 3, x0:x1] = hexc("#4a535f")
    F.G[y1 - 3:y1, x0:x1] = hexc("#1d2229")
face(6 * A, 22 * A, 8 * A, 10 * A)                                  # la pasarela (filas 8-9) y la cornisa (6-7)
face(22 * A, 29 * A, 6 * A, 8 * A)
for x in range(PIPE[0], PIPE[1] + 1):                                           # (bajo el tubo doblado, la misma cara de muro hasta el agua)
    F.G[4 * A:10 * A, x * A:(x + 1) * A] = (FACE[np.linspace(0, 44, 6 * A).astype(int)][:, (np.arange(x * A, (x + 1) * A)) % 48] * 0.8).astype(np.uint8)

# el tunel de la cascada, en el muro del fondo (filas 1-2): boca oscura con su arco de hormigon (la cresta del agua, en la 3: autotile)
TX0, TX1 = FALL[0] * A, (FALL[1] + 1) * A
for k, yy in enumerate(range(1 * A, 3 * A)): F.G[yy, TX0:TX1 - 3] = np.array(lerp("#05080a", "#0f1a17", k / (2 * A - 1)))
R(TX1 - 3, 1 * A - 4, TX1 + 2, 3 * A, "#6c7585"); R(TX1 - 1, 1 * A - 4, TX1 + 2, 3 * A, "#3a414d")   # el canto del arco: luz y sombra
R(TX0, 1 * A - 6, TX1 + 2, 1 * A - 2, "#8c96a6"); R(TX0, 1 * A - 2, TX1 - 3, 1 * A, "#2a303a")
for xx in range(TX0 + 2, TX1 - 4, 6): R(xx, 3 * A - 3, xx + 3, 3 * A, (169, 201, 166, 255))   # el agua asomando por el labio

# =============================== OBJETOS ===============================
# el tubo doblado (captura 6): sale del muro del fondo con un codo y baja hasta el agua; acero oscuro con la luz a la izquierda y abrazaderas
PX0, PX1 = PIPE[0] * A + 2, (PIPE[1] + 1) * A - 2
def pipe_col(X0, X1, Y0, Y1):
    for xx in range(X0, X1):
        u = (xx - X0) / max(1, X1 - X0 - 1); c = lerp("#7c8894", "#2a3138", min(1.0, abs(u - 0.3) * 1.6))
        R(xx, Y0, xx + 1, Y1, c)
pipe_col(PX0, PX1, 2 * A, 10 * A + 6)
el = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); de = ImageDraw.Draw(el)         # el codo: sale del muro hacia delante y se dobla hacia abajo;
for k in range(12):                                                            #   desde arriba se ve su lomo curvo, con luz arriba
    de.ellipse((PX0, 1 * A - 2 + k, PX1 - 1, 1 * A + 12 + k), fill=C(lerp("#a9b4c0", "#59636d", k / 11)))
de.ellipse((PX0 + 3, 1 * A - 1, PX1 - 4, 1 * A + 6), fill=C("#c3ccd6"))
F.obj.alpha_composite(el)
R(PX0 - 2, 1 * A - 5, PX1 + 2, 1 * A - 1, "#3a424b"); R(PX0 - 2, 1 * A - 5, PX1 + 2, 1 * A - 4, "#8c97a3")   # la brida contra el muro
for yy in (4 * A + 4, 7 * A + 4):                                               # abrazaderas
    R(PX0 - 2, yy, PX1 + 2, yy + 4, "#3a424b"); R(PX0 - 2, yy, PX1 + 2, yy + 1, "#8c97a3")
R(PX0 - 2, 10 * A + 2, PX1 + 2, 10 * A + 8, (169, 201, 166, 140))               # (el agua revuelta donde entra)

# el tubo grande de la derecha (captura 5), tumbado, del que sale el rio: su lomo con luz arriba, la boca abierta a la izquierda, oscura,
# con el agua saliendo
GX0, GX1, GY0, GY1 = TUBE[0] * A, (TUBE[1] + 1) * A, 6 * A + 4, 14 * A - 2
for yy in range(GY0, GY1):
    v = (yy - GY0) / (GY1 - GY0 - 1); c = lerp("#a3adb8", "#262c33", min(1.0, abs(v - 0.22) * 1.5))
    R(GX0 + 10, yy, GX1, yy + 1, c)
for xx in range(GX0 + 34, GX1, 22): R(xx, GY0, xx + 3, GY1, "#3f4851"); R(xx, GY0, xx + 1, GY1, "#8a95a1")   # sus juntas
im = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); di = ImageDraw.Draw(im)
MX0, MX1, MY0, MY1 = GX0 + 2, GX0 + 22, GY0, GY1 - 1                          # la boca, vista de lado: un ovalo estrecho
di.ellipse((MX0, MY0, MX1, MY1), fill=C("#3a424b"))                             #   con su borde de acero (luz arriba a la izquierda),
di.ellipse((MX0, MY0, MX1 - 2, MY1 - 2), fill=C("#8c97a3"))
di.ellipse((MX0 + 3, MY0 + 4, MX1 - 3, MY1 - 4), fill=C("#0b1210"))             #   oscura por dentro
for k, yy in enumerate(range(MY1 - 40, MY1 - 4)):                               # el agua que sale: llena la parte de abajo de la boca
    w = int(((MX1 - MX0 - 6) / 2) * np.sqrt(max(0, 1 - ((yy - (MY0 + MY1) / 2) / ((MY1 - MY0 - 8) / 2)) ** 2)))
    cx = (MX0 + MX1) // 2; c = C(lerp("#3a6652", "#25483e", k / 35))
    di.line((cx - w, yy, cx + w, yy), fill=c)
    if k % 6 == 1: di.point((cx - w + 2, yy), fill=C("#a9c9a6"))                 #   con brillos
for xx in range(MX0 - 10, MX0 + 8, 3): di.point((xx, MY1 - 3 - (xx % 2)), fill=C("#a9c9a6"))   # y espuma donde cae al rio
F.obj.alpha_composite(im)
F.shadow(GX0 + 10, GY1 - 2, GX1, 4)

# el puentecito: chapa de acero sobre el rio, con sus vigas de canto, y los escalones de la pasarela
BX0, BX1 = 15 * A, 17 * A
R(BX0, 10 * A, BX1, 14 * A, "#5d6676")
for yy in range(10 * A, 14 * A, 8): R(BX0, yy, BX1, yy + 1, "#4b5361")          # chapa estriada
for xx in range(BX0 + 4, BX1 - 2, 6): R(xx, 10 * A, xx + 1, 14 * A, "#6c7585")
R(BX0, 10 * A, BX0 + 1, 14 * A, "#8c96a6"); R(BX1 - 1, 10 * A, BX1, 14 * A, "#2f353f")
F.shadow(BX0 - 2, 14 * A, BX1 + 2, 3)
flight_up(R, BX0, BX1, 8 * A, 10 * A); F.stairs |= STEPS

# la puerta 7 de la base: su hueco (dos de ancho, la hoja es un evento), la placa y el lector; un fluorescente encima y otro al fondo
dx = DOOR[0]
F.door_gaps([(dx, DOOR[1]), (dx + 1, DOOR[1])])
F.obj.paste((0, 0, 0, 0), ((dx + 1) * A - 3, (DOOR[1] - 1) * A + 2, (dx + 1) * A + 1, (DOOR[1] + 1) * A - 2))   # (un solo marco)
Room.plaque(F, (dx + 2) * A + 3, (DOOR[1] - 2) * A + 5, 7); F.reader((dx + 2) * A + 2, (DOOR[1] + 1) * A - 27)
for lx in (dx * A + 4, 18 * A):                                                 # fluorescentes del muro, con su halo
    R(lx - 8, 1 * A - 6, lx + 34, 1 * A + 10, (240, 250, 220, 28))
    R(lx, 1 * A, lx + 26, 1 * A + 4, "#2a3036"); R(lx + 1, 1 * A + 1, lx + 25, 1 * A + 3, "#dff2e6")
# la rejilla del muro, al fondo de la cornisa (captura 5)
RX0, RX1, RY0, RY1 = 30 * A, 33 * A - 4, 1 * A + 4, 3 * A + 6
R(RX0, RY0, RX1, RY1, "#2a3036")
for yy in range(RY0 + 2, RY1 - 1, 4):
    for xx in range(RX0 + 2 + (yy // 4 % 2) * 2, RX1 - 2, 4): R(xx, yy, xx + 2, yy + 2, "#56616c")
R(RX0, RY0, RX1, RY0 + 1, "#8c96a6")

# la puerta 7 del almacen (abajo): su hueco, como la puerta 5 del Pasillo
exit_gap(R, d, C, EXIT[0] * A, (EXIT[1] + 1) * A, 33 * A)

# =============================== BARANDILLAS ===============================
# de frente: la de la pasarela y la de la cornisa (delante: tapan a quien va por ellas, prioridad 1) y la del rellano, sobre el rio; los
# laterales del puente, de la pasarela al rellano, juntos con ellas en sus esquinas
def RF(x0, y0, x1, y1, c):
    c = C(c)
    if x1 <= x0 or y1 <= y0: return
    F.front.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
YW, YL, YC = 8 * A, 14 * A + 4, 6 * A                                           # bases: borde de la pasarela, del rellano y de la cornisa
barandilla.fence([(RF, 6 * A, BX0, YW), (RF, BX1, 22 * A, YW), (R, 5 * A, BX0, YL), (R, BX1, 27 * A, YL)],
                 [(R, BX0 - 4, YW, YL, False), (R, BX1, YW, YL, False)])
barandilla.fence([(RF, 22 * A, W * A, YC)], [(RF, 22 * A - 4, YC, YW, False)])
ground = cmask(LANDING | CORRIDOR | WALKWAY | LEDGE | BRIDGE)
barandilla.cast(lambda: F.obj, ground)

# =============================== TRAMPILLAS (baldosas sueltas: las ponen sus eventos, trampillas.rb) ===============================
extra_tiles = {}
for i, (tx, ty, tw, th) in enumerate(TRAPS):
    for st, im_ in enumerate(trap_frames(tw, th)[1:], 1):                       # (cerrada no hace falta: es el suelo, camuflada)
        a_ = np.asarray(im_)
        for k in range(tw * th): extra_tiles[f"trap{i}_{st}_{k}"] = a_[(k // tw) * A:(k // tw + 1) * A, (k % tw) * A:(k % tw + 1) * A].copy()

# =============================== COMPROBAR Y GUARDAR ===============================
DOOR_CELLS = {(dx + i, DOOR[1] - k) for i in (0, 1) for k in range(3)}
F.blocked |= {(x, y) for x in range(PIPE[0], PIPE[1] + 1) for y in range(2, 10)}
WALK = ((WALKWAY | LEDGE | STEPS | BRIDGE | LANDING | CORRIDOR) - F.blocked) | DOOR_CELLS | {(x, 33) for x in EXIT}
F.edge_bits.update({(x, 7): 1 for x in range(6, 22) if (x, 8) not in STEPS})   # (de la pasarela no se baja al agua; la barandilla)
F.edge_bits.update({(x, 5): 1 for x in range(22, 33)})
F.edge_bits.update({(x, 14): 8 for x in range(5, 27) if (x, 13) not in BRIDGE})
F.edge_bits.update({(21, y): 4 for y in (6, 7)})                                # (ni por el lado derecho de la pasarela, bajo la cornisa)
seen, todo = set(), [(EXIT[0], 32)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx_, c[1] + dy_) for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
for c in [RATION, *AMMO, *WILD]: assert c in seen, f"no se llega a {c}"
n = F.save("pasaje", "Shadow Moses Underground Passage", WALK, extra_tiles=extra_tiles)
json.dump({"exit": [[x, 33] for x in EXIT], "arrive": [EXIT[0], 32], "door": list(DOOR), "base_arrive": [DOOR[0], DOOR[1] + 1],
           "traps": TRAPS, "ration": list(RATION), "ammo": [list(c) for c in AMMO], "wild": [list(c) for c in WILD],
           "zone": [5, 4, 32, 17]}, open(OUT + "pasaje_points.json", "w"))
Image.open(OUT + "pasaje_preview.png").save("work/capturas/pasaje_mapa.png")
print(f"pasaje subterraneo: {n} baldosas; {len(WALK)} casillas transitables")
