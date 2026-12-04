#!/usr/bin/env python3
"""Hangar de tanques con sus almacenes en el MISMO mapa (78): asi los guardias pueden entrar si te ve la camara.
Junta work/blocks/hangar_blocks.json (36x30, tools/blocks/hangar_blocks.py) y los dos almacenes
(tools/blocks/hangar_rooms.py): cada almacen va arriba, detras de su puerta (a la altura de la pasarela, 2F), y el
hangar baja OY filas. Los almacenes no tienen muro de abajo: su suelo llega al muro norte del Hangar, que se cruza
andando por las puertas (como las del Sotano B1: hueco con dintel), asi que los guardias entran solos.
Salida en work/blocks/: hangar_full_blocks.json, su tileset, hangar_full_points.json y hangar_full_preview.png.
Uso: python3 tools/blocks/hangar_full.py (despues de hangar_blocks.py, sus versiones --sin-tanque y --puerta=1..4, y hangar_rooms.py)"""
import json
import numpy as np
from PIL import Image

OUT = "work/blocks/"; T = 32                                                    # baldosas a x2 (32 px)
OY = 11                                                                         # filas que se anaden arriba (los almacenes)
ROOMS = {"w": ("hangar_store_w", 0, 1), "e": ("hangar_store_e", 22, 0)}         # nombre, x, y en el mapa nuevo

def load(name):
    j = json.load(open(OUT + f"{name}_blocks.json"))
    ts = np.asarray(Image.open(OUT + j["tileset"] + ".png").convert("RGBA"))
    cols = ts.shape[1] // T
    tiles = [ts[(i // cols) * T:(i // cols + 1) * T, (i % cols) * T:(i % cols + 1) * T] for i in range(j["tiles"])]
    return j, tiles

hj, htiles = load("hangar")
W, H = hj["w"], hj["h"] + OY
tiles, attrs, index = [], [], {}
def add(t, at):
    k = (t.tobytes(), tuple(at))
    if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(list(at))
    return index[k]
layers = [[[-1] * W for _ in range(H)] for _ in range(3)]
def paste(j, src_tiles, ox, oy):
    for y in range(j["h"]):
        for x in range(j["w"]):
            vs = [j["layers"][l][y][x] for l in range(3)]
            if all(v < 0 for v in vs): continue
            for l in range(3):                                                  # (sustituye la casilla entera: capas incluidas)
                v = vs[l]
                layers[l][oy + y][ox + x] = add(src_tiles[v], j["attrs"][v]) if v >= 0 else -1
paste(hj, htiles, 0, OY)                                                        # (la fila de encima de su muro la pisan los almacenes)
room_cells = set()
for key, (name, rx, ry) in ROOMS.items():
    rj, rtiles = load(name)
    paste(rj, rtiles, rx, ry)
    for y in range(rj["h"]):
        for x in range(rj["w"]):
            v = rj["layers"][0][y][x]
            if v >= 0 and rj["attrs"][v][0] == 0: room_cells.add((rx + x, ry + y))
# cajas del almacen este pegadas al pie del muro del Hangar (hangar_rooms.py): asoma su parte alta por encima del muro (va
# encima, con prioridad: tapa a quien pasa por detras); lo de abajo lo tapa el muro. Sus casillas (detras del muro) se bloquean.
ex, ey = ROOMS["e"][1], ROOMS["e"][2]
wc = np.asarray(Image.open(OUT + "hangar_store_e_wallcrates.png").convert("RGBA"))
for y in range(wc.shape[0] // T):
    for x in range(wc.shape[1] // T):
        t = wc[y * T:(y + 1) * T, x * T:(x + 1) * T]
        my, mx = ey + y, ex + x
        if not t[..., 3].any() or my >= OY + 1: continue                       # (de la fila 1 del Hangar para abajo, el muro las tapa)
        base_v = layers[2][my][mx]
        m = tiles[base_v].copy() if base_v >= 0 else np.zeros((T, T, 4), np.uint8)
        al = t[..., 3:4] / 255.0
        m[..., :3] = (t[..., :3] * al + m[..., :3] * (1 - al)).astype(np.uint8); m[..., 3] = np.maximum(m[..., 3], t[..., 3])
        layers[2][my][mx] = add(m, [attrs[base_v][0] if base_v >= 0 else 0, 2, 0])
for bx, by in json.load(open(OUT + "hangar_store_e_wallcrates.json"))["block"]:
    for l in range(3):
        v = layers[l][ey + by][ex + bx]
        if v >= 0: layers[l][ey + by][ex + bx] = add(tiles[v], [15, attrs[v][1], attrs[v][2]])
# la cabina del ascensor (detras de la puerta, dentro del muro norte): suelo 4x2 y el hueco de la puerta, transitables y
# sin prioridad (la pinta el plugin con Snake dentro: ascensor.rb, CABINS => x0, y0 = 12, 11)
LX = [x for x, _ in json.load(open(OUT + "hangar_points.json"))["lift"]]
CABIN = {(x, y) for x in range(LX[0] - 1, LX[-1] + 2) for y in (OY + 1, OY + 2)} | {(x, y) for x in LX for y in (OY + 3, OY + 4)}
for x, y in CABIN:
    for l in range(3):
        v = layers[l][y][x]
        if v >= 0: layers[l][y][x] = add(tiles[v], [0, 0, attrs[v][2]])
void = add(np.zeros((T, T, 4), np.uint8) + np.array([0x23, 0x2a, 0x30, 255], np.uint8), [15, 0, 0])   # entre los almacenes: muro (el color de los del Hangar)
for y in range(H):
    for x in range(W):
        if all(layers[l][y][x] < 0 for l in range(3)): layers[0][y][x] = void

# versiones del hangar que pone el juego cambiando casillas (MGS1, cap. 7; MGTiles.swap): sin el tanque de la derecha
# (hangar_blocks.py --sin-tanque, tras la muerte de Baker) y la compuerta del Canon abriendose (--puerta=1..4). De cada
# una, las casillas que cambian respecto al hangar normal, con sus baldosas en este tileset
def variant(name):
    nj, ntiles = load(name); out = []
    for y in range(hj["h"]):
        for x in range(hj["w"]):
            key = lambda j, ts, l: None if j["layers"][l][y][x] < 0 else (ts[j["layers"][l][y][x]].tobytes(), tuple(j["attrs"][j["layers"][l][y][x]]))
            if all(key(hj, htiles, l) == key(nj, ntiles, l) for l in range(3)): continue
            out.append([x, y + OY] + [add(ntiles[v], nj["attrs"][v]) if v >= 0 else -1 for v in (nj["layers"][l][y][x] for l in range(3))])
    return out
notank = variant("hangar_sintanque")
gate = [variant(f"hangar_puerta{k}") for k in (1, 2, 3, 4)]
cols = 8; rows = (len(tiles) + cols - 1) // cols
ts = Image.new("RGBA", (cols * T, rows * T), (0, 0, 0, 0))
for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * T, (i // cols) * T))
TSNAME = "Shadow Moses Hangar Full"
ts.save(OUT + TSNAME + ".png")                                                  # (ya a x2, como los demas tilesets)
json.dump({"w": W, "h": H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": TSNAME,
           "rails": [[x, y + OY] for x, y in hj.get("rails", [])]}, open(OUT + "hangar_full_blocks.json", "w"))

# puntos: los del hangar, bajados OY filas, y los de los almacenes
def shift(v):
    if isinstance(v, list) and len(v) == 2 and all(isinstance(a, int) for a in v): return [v[0], v[1] + OY]
    if isinstance(v, list): return [shift(a) for a in v]
    if isinstance(v, dict): return {k: shift(a) for k, a in v.items()}
    return v
P = shift(json.load(open(OUT + "hangar_points.json")))
P["OY"] = OY
P["notank"] = notank
P["gate"] = gate
P["rooms"] = {k: [rx, ry] for k, (_, rx, ry) in ROOMS.items()}
cells = sorted(room_cells)
P["upper"] = P["upper"] + [list(c) for c in cells]                              # los almacenes estan en el 2F
P["arrive"] = P["arrive"] + [list(c) for c in cells]
for y in range(1, 5):                                                           # detras del muro norte y sus puertas: tambien 2F
    for x in range(W):
        v = hj["layers"][0][y][x]
        if v >= 0 and hj["attrs"][v][0] == 0: P["upper"].append([x, y + OY]); P["arrive"].append([x, y + OY])
json.dump(P, open(OUT + "hangar_full_points.json", "w"))

prev = np.zeros((H * T, W * T, 3), np.uint8)
for l in range(3):
    for y in range(H):
        for x in range(W):
            v = layers[l][y][x]
            if v < 0: continue
            t = tiles[v]; al = t[..., 3:4] / 255.0; dst = prev[y * T:(y + 1) * T, x * T:(x + 1) * T]
            dst[:] = (t[..., :3] * al + dst * (1 - al)).astype(np.uint8)
Image.fromarray(prev).save(OUT + "hangar_full_preview.png")
print(f"Hangar completo: {W}x{H}, {len(tiles)} tiles, {len(cells)} casillas de almacen")
