#!/usr/bin/env python3
"""El bosque de los lagos de la vision de Mew (laboratorio secreto, docs/diseno_pendiente.md, seccion 4: "12 de mayo de 1968. Bosque de los
Lagos, al norte de Canada"): un claro en el bosque con un lago grande y una charca, rodeado de arboles. Con las piezas de exterior de Pokemon
Anil (hoja "ExteriorBosqueCeleste": la hierba, los arboles redondos y los abetos, el lago con su orilla de tierra y sus esquinas de dentro,
y las flores; la hierba alta, la del Canon en verano), apagadas de color como la Cueva (bw_cave.desat). Solo para la escena (Snake no anda por el): el claro se pisa
para los que salen en ella.
Salida en work/blocks/: tileset, bosque_mew_blocks.json, bosque_mew_points.json y vista previa (work/capturas/bosque_mew_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/bosque_mew_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from sotano import Floor, A, OUT, cells
from paintlib import rng
from bosque import cut, lawn, lake, trees

W, H = 30, 22
F = Floor(W, H)

# =============================== PLANO ===============================
def rows(spans): return {(x, y) for y, (a, b) in spans.items() for x in range(a, b + 1)}
LAKE = rows({6: (19, 23), 7: (18, 24), 8: (17, 25), 9: (16, 25), 10: (16, 25), 11: (16, 25), 12: (16, 25), 13: (17, 24), 14: (18, 23)})                                                                          # el lago grande (a la derecha del claro)
POND = rows({15: (5, 7), 16: (5, 7)})                                                                    #   y una charca (abajo a la izquierda)
CLEAR = (cells(4, 6, 26, 18) | cells(9, 4, 21, 5) | cells(3, 9, 3, 15) | cells(10, 19, 20, 19)) - LAKE - POND   # el claro
# los arboles: en filas de 2 en 2 casillas (como los bosques de B/N, cada fila tapa el pie de la de detras), todo lo que no es claro
TREES = [(x, y) for y in range(0, H + 2, 2) for x in range(-1 + (y // 2) % 2, W, 2)
         if not any((x + i, y + j) in CLEAR | LAKE | POND for i in (0, 1) for j in (0, 1))]

# =============================== SUELO ===============================
F.paint(cells(0, 0, W - 1, H - 1), lawn())                              # la hierba (su dibujo de 4x4)
lake(F, LAKE); lake(F, POND)                                             # el lago grande y la charca, con su orilla
r = rng(1968)
def decal(t, x, y):                                                      # una pieza con transparencia sobre el suelo (casilla x, y)
    m = t[..., 3:4] / 255.0; reg = F.G[y * A:(y + 1) * A, x * A:(x + 1) * A]; reg[:] = (t[..., :3] * m + reg * (1 - m)).astype(np.uint8)
FLOWERS = [cut(96, 32, A, A), cut(96, 48, A, A), cut(80, 48, A, A), cut(64, 48, A, A)]   # (las flores blancas, las rosas y las matas de hierba)
for x, y in [(6, 8), (7, 8), (6, 9), (11, 6), (12, 6), (13, 14), (14, 14), (13, 15), (9, 11), (24, 17), (25, 17), (4, 11), (10, 18), (26, 13), (15, 5)]:
    if (x, y) in CLEAR: decal(FLOWERS[int(r.integers(0, 4))], x, y)

from nieve import tall_grass                                              # la hierba alta: la del Canon (el kit B/N), en su version de verano
F.grass = tall_grass(cells(13, 7, 15, 8) | cells(4, 13, 5, 14) | cells(9, 15, 10, 16) | cells(23, 15, 25, 16),   # (manchas de 2x2 o mas: la
                     "referencias/essentials_bw/repo/Graphics/Tilesets/Outdoor_summer.png", __import__("bw_cave").desat)   #   pieza es de 3x3)

# =============================== ARBOLES ===============================
trees(F, TREES, r)                                                       # (el redondo y el abeto sueltos de la hoja)
# lo de los arboles que cae sobre el claro (sus copas) tapa a quien pasa por detras
for x, y in CLEAR:
    if np.asarray(F.obj)[y * A:(y + 1) * A, x * A:(x + 1) * A, 3].any(): F.high.add((x, y))
F.blocked |= LAKE | POND

# =============================== COMPROBAR Y GUARDAR ===============================
WALK = CLEAR - F.blocked
seen, todo = set(), [(12, 12)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
PTS = {"mew": (17, 7), "scientists": [(4, 12), (4, 13)], "net": (14, 9), "snake": (12, 12)}   # (la escena: Mew junto al lago; los investigadores
for k, c in [("mew", PTS["mew"]), ("net", PTS["net"]), ("snake", PTS["snake"])] + [("sci", c) for c in PTS["scientists"]]:   #   entran por la izquierda)
    assert c in seen, f"no se llega a {k} {c}"
n = F.save("bosque_mew", "Mew Lake Forest", WALK)
json.dump({k: v for k, v in PTS.items()}, open(OUT + "bosque_mew_points.json", "w"))
Image.open(OUT + "bosque_mew_preview.png").save("work/capturas/bosque_mew_mapa.png")
print(f"bosque de los lagos: {n} baldosas; {len(WALK)} casillas transitables, {len(seen)} unidas")
