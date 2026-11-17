#!/usr/bin/env python3
"""Los mapas del montacargas (MGS1, tras el alto horno; boceto aprobado: work/planos/montacargas_plano.py; piezas: montacargas.py):
  - piso 1 (mapa 117): la sala en U del ascensor 1, a la que se entra por la puerta del alto horno (abajo, su hueco);
  - la bajada (118): la plataforma en medio del pozo, con la pared pasando (Pictures/montacargas_pozo, por debajo de las baldosas: su suelo
    alli es un autotile vacio, como el metal del alto horno);
  - piso 2 (119): donde llega el ascensor 1, el pasillo y la sala en U del ascensor 2;
  - piso 3 (120): escarchado, donde llega el ascensor 2, con la puerta 6 al almacen.
La barandilla de delante y la de detras de cada plataforma suben y bajan (montacargas.rb): sus baldosas de las dos maneras van en el json
("l<ascensor>_<up|dn>_<x>_<y>"). Y las imagenes de la llegada del ascensor 1 la primera vez (el pozo vacio y la plataforma subiendo).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/montacargas_blocks.py [--install] (con --install, las imagenes a Graphics/Pictures)"""
import sys, json
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image
from sotano import Floor, A, cells, OUT
import montacargas as mc

INSTALL = "--install" in sys.argv
PIC = "game/Graphics/Pictures/" if INSTALL else "work/capturas/"
EMPTY = "Montacargas pozo"                                              # (autotile vacio: por el se ve la pared que pasa)
Image.new("RGBA", (96, 128), (0, 0, 0, 0)).save(OUT + EMPTY + ".png")

def rail_swaps(build, lifts):
    """el mapa con las barandillas como estan al llegar (build(states)) y, de cada ascensor, sus baldosas con su barandilla subida
    ("l<k>_up_x_y") y bajada ("l<k>_dn_x_y"): las casillas que cambian, de la capa de objetos y (fswaps, "l<k>f_...") de la delantera"""
    base = build({})
    swaps, fswaps = {}, {}
    for k in lifts:
        up = build({k: None})
        for layer, out, tag in (("obj", swaps, ""), ("front", fswaps, "f")):
            a, b = np.asarray(getattr(base, layer)), np.asarray(getattr(up, layer))
            for y in range(base.H):
                for x in range(base.W):
                    sa, sb = a[y * A:(y + 1) * A, x * A:(x + 1) * A], b[y * A:(y + 1) * A, x * A:(x + 1) * A]
                    if not np.array_equal(sa, sb):
                        out[f"l{k}{tag}_up_{x}_{y}"] = (x, y, sb.copy()); out[f"l{k}{tag}_dn_{x}_{y}"] = (x, y, sa.copy())
    return base, swaps, fswaps

def flat(F): return mc.flat(F).resize((F.W * A * 2, F.H * A * 2), Image.NEAREST)
points = {}

# ------------------------------- piso 1 (117) -------------------------------
def p1(st):
    F = Floor(25, 19); mc.u_room(F, 1, rail=st.get(1, "front")); F.caps([(0, 0, 0, 17), (24, 24, 0, 17)]); return F
F, sw, fsw = rail_swaps(p1, [1])
walk = (cells(1, 4, 3, 14) | cells(21, 4, 23, 14) | cells(1, 15, 23, 17) | cells(5, 5, 19, 14)) - F.blocked
n = F.save("montacargas1", "Shadow Moses Cargo Elevator", walk, swaps=sw, fswaps=fsw)
flat(F).save("work/capturas/montacargas1_mapa.png")
points["p1"] = {"plat": [5, 5], "console": [17, 7], "exit": [[x, 18] for x in range(10, 15)], "lift_cells": sorted(cells(5, 5, 19, 14))}
up = p1({1: None}); empty = Floor(25, 19); mc.u_room(empty, 1, lift=False); empty.caps([(0, 0, 0, 17), (24, 24, 0, 17)])
box = (4 * A * 2, 4 * A * 2, 21 * A * 2, 15 * A * 2)                    # (el pozo, de la fila 4 a la 14: en la llegada, montacargas.rb)
flat(empty).crop(box).save(PIC + "montacargas_vacio.png")
plat = flat(up).crop(box); m = Image.new("L", plat.size, 0)             # (la plataforma sola, con su barandilla subida: lo que sube)
m.paste(255, (A * 2 - 2, 0, plat.width - A * 2 + 2, plat.height)); plat.putalpha(m); plat.save(PIC + "montacargas_plataforma.png")
print(f"piso 1: {n} tiles")

# ------------------------------- la bajada (118) -------------------------------
F = Floor(19, 15); mc.ride(F)
F.autos = {c: (EMPTY, (15, 0, 0)) for c in cells(0, 0, 18, 14) - cells(2, 5, 16, 14)}   # (fuera de la plataforma, la pared que pasa)
walk = cells(2, 5, 16, 14) - F.blocked
n = F.save("montacargas_bajada", "Shadow Moses Cargo Elevator Shaft", walk)
mc.shaft_plane(19).resize((19 * A * 2, 128 * 2), Image.NEAREST).save(PIC + "montacargas_pozo.png")
prev = Image.new("RGBA", (19 * A, 15 * A)); pl = mc.shaft_plane(19)
for yy in range(0, 15 * A, 128): prev.paste(pl, (0, yy))
g = np.asarray(Image.fromarray(F.G).convert("RGBA")).copy()
for x, y in F.autos: g[y * A:(y + 1) * A, x * A:(x + 1) * A, 3] = 0
prev.alpha_composite(Image.fromarray(g)); prev.alpha_composite(F.obj); prev.alpha_composite(F.front)
prev.resize((19 * A * 2, 15 * A * 2), Image.NEAREST).save("work/capturas/montacargas_bajada_mapa.png")
points["ride"] = {"plat": [2, 5], "console": [13, 7]}
print(f"bajada: {n} tiles")

# ------------------------------- piso 2 (119) -------------------------------
def p2(st):
    F = Floor(46, 19); mc.floor2(F, left=st.get(1, "back"), right=st.get(2, "front")); return F
F, sw, fsw = rail_swaps(p2, [1, 2])
walk = (cells(1, 6, 17, 8) | cells(18, 6, 21, 7) | cells(2, 9, 16, 18) | cells(22, 4, 24, 14) | cells(42, 4, 44, 14) | cells(22, 15, 44, 17)
        | cells(26, 5, 40, 14)) - F.blocked
n = F.save("montacargas2", "Shadow Moses Cargo Elevator Stop", walk, swaps=sw, fswaps=fsw)
flat(F).save("work/capturas/montacargas2_mapa.png")
points["p2"] = {"plat1": [2, 9], "console1": [13, 11], "plat2": [26, 5], "console2": [38, 7]}
print(f"piso 2: {n} tiles")

# ------------------------------- piso 3 (120) -------------------------------
def p3(st):
    F = Floor(23, 21); mc.floor3(F, rail=st.get(2, "back")); return F
F, sw, fsw = rail_swaps(p3, [2])
walk = (cells(1, 4, 21, 10) | cells(4, 11, 18, 20)) - F.blocked
n = F.save("montacargas3", "Shadow Moses Cargo Elevator Ice", walk, swaps={**sw, **F.gate}, fswaps=fsw)   # (y los fotogramas de la puerta 6)
flat(F).save("work/capturas/montacargas3_mapa.png")
points["p3"] = {"plat": [4, 11], "console": [15, 13], "door": [[x, 3] for x in range(11, 11 + mc.GATE_W)], "tent": list(mc.TENT_DOOR),
                "gate_cells": sorted(cells(11, 1, 10 + mc.GATE_W, 3))}
print(f"piso 3: {n} tiles")

json.dump(points, open(OUT + "montacargas_points.json", "w"))
