#!/usr/bin/env python3
"""Las salas del ultraespacio (posjuego, los ultraentes: el autor; plano aprobado: work/planos/ultraespacio_plano.py, referencias de ambiente en
referencias/ultraespacio/, sin copiarlas): una losa de 17x15 casillas flotando en el vacio del ultraespacio (azul muy oscuro con estrellas
sueltas), con su borde de roca en 3/4 (acantilado.cliff_walls: lados y, abajo, su cara que cae al vacio), el ultraente al fondo (arriba, en el
centro: un evento, MGUltra de ultra.rb; vencido, huido o capturado, en su sitio se abre la grieta de salida: el autor). Lo que se pisa no llega al borde: 8 columnas y 6 filas de vacio.
  - cristales (Xurkitree, Pheromosa): suelo oscuro y racimos de cristal que brillan en cian (los de la hoja de cueva de Anil, bw_cave.crystals,
    como la obsidiana de los tuneles), con su halo en el suelo.
  - roca (Buzzwole, Celesteela, Stakataka, Blacephalon): un paso de 5 casillas que serpentea entre peñascos violaceos (las rocas de la hoja
    de cueva de Anil, las de los tuneles, recoloreadas), con el suelo y la cara de abajo tambien en violeta.
Las demas (agua, natural y veneno), por hacer. Salida en work/blocks/ultra_<sala>_* y work/capturas/ultra_<sala>.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/ultra_blocks.py [sala]"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT
from nieve import hexc
from acantilado import cliff_walls
import bw_cave

W, H = 33, 27
X0, Y0, RW, RH = 8, 6, 17, 15                                         # (la losa que se pisa)
CX = X0 + RW // 2
UB, ARRIVE = (CX, Y0 + 1), (CX, Y0 + RH - 2)                          # (el ultraente, donde despues se abre la salida, y donde aparece Snake)
ROCK = ("#0e1024", "#1a1e3c", "#2a2f56", "#3e4676", "#5a6496")       # (la roca del borde: azul noche, como el vacio)
ROOMS = {
    "cristales": dict(floor=("#20243a", "#272c46", "#2e3452"), glow="#5fd0e8", edge=ROCK, rim=("#8a94c8", "#5a6494"),
                      crystal=[(10, 30, 50), (20, 70, 100), (40, 140, 170), (110, 220, 235), (220, 250, 255)],
                      pieces=[("grande", 9, 8), ("grande", 22, 9), ("mediano", 10, 14), ("mediano", 23, 15), ("pequeno", 12, 18), ("pequeno", 13, 18),
                              ("pequeno", 20, 18), ("pequeno", 21, 18), ("pequeno", 14, 9), ("pequeno", 19, 10)]),
    "roca": dict(floor=("#2a2436", "#322b40", "#3a3249"), edge=("#160f22", "#261a38", "#3a2a52", "#55407a", "#7a62a4"),
                 rim=("#a690d0", "#6e5c96"), rock=("#1a1226", "#2e2244", "#4a3870", "#6e5698", "#a088c8"),
                 path=[0, 1, 2, 2, 1, 0, -1, -2, -2, -1, 0, 1, 1, 0, 0]),   # (el centro del paso en cada fila, desde arriba)
}
SHEET = np.asarray(Image.open(bw_cave.SHEET).convert("RGBA"))[::2, ::2]   # (la hoja de cueva de Anil, a pixeles de arte)


def recolor(x, y, w, h, stops):                                       # una pieza de la hoja, por su luz, a los colores stops
    a = SHEET[y:y + h, x:x + w].astype(float).copy(); L = a[..., :3] @ [0.3, 0.59, 0.11]; vis = a[..., 3] > 0
    lo, hi = np.percentile(L[vis], 3), np.percentile(L[vis], 99)
    st = np.array([hexc(c) for c in stops], float)
    q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(st) - 1); i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]
    a[..., :3] = st[i] * (1 - f) + st[i + 1] * f
    return Image.fromarray(a.astype(np.uint8))


def crystals(F, v, glow_ok, yy, xx):                                  # los cristales, con su halo en el suelo
    G = F.G; crys = bw_cave.crystals(v["crystal"]); glow = np.zeros((F.AH, F.AW))
    for kind, x, yb in v["pieces"]:
        w_ = 2 if kind == "grande" else 1; h_ = 2 if kind in ("grande", "mediano") else 1
        cx_, cy_ = (x + w_ / 2) * A, (yb + 1) * A - 4
        glow += np.exp(-(((xx - cx_) / (14 * w_)) ** 2 + ((yy - cy_) / 9.0) ** 2)) * 0.45
        F.blocked |= {(x + i, yb) for i in range(w_)}
        for j in range(1, h_): F.high |= {(x + i, yb - j) for i in range(w_)}
    g_ = np.clip(glow, 0, 0.6)[..., None] * glow_ok[..., None]
    G[:] = (G * (1 - g_) + hexc(v["glow"]) * g_).astype(np.uint8)
    for kind, x, yb in sorted(v["pieces"], key=lambda p: p[2]):        # (de atras adelante)
        im = crys[kind]; w_ = 2 if kind == "grande" else 1
        F.obj.alpha_composite(im, (x * A + (w_ * A - im.width) // 2, (yb + 1) * A - im.height))


def rocks(F, v, glow_ok, yy, xx):                                     # los peñascos a los lados del paso que serpentea
    boulder = recolor(6 * A, (302 + 16) * A, 2 * A, 3 * A, v["rock"]); pebble = recolor(5 * A, (302 + 17) * A, A, 2 * A, v["rock"])
    area = {(x, y) for y in range(Y0, Y0 + RH) for x in range(X0, X0 + RW) if abs(x - (CX + v["path"][y - Y0])) > 2}
    F.blocked |= area
    big, small, covered = [], [], set()
    for yb in range(Y0 + 1, Y0 + RH, 2):                               # (en filas de dos, al tresbolillo: las de detras asoman por encima)
        for x in range(X0 + (yb // 2) % 2, X0 + RW - 1, 2):
            cells = {(x, yb), (x + 1, yb), (x, yb - 1), (x + 1, yb - 1)}
            if cells <= area and not cells & covered: big.append((x, yb)); covered |= cells
    for c in sorted(area - covered): small.append(c)
    for x, yb in big: F.shadow(x * A + 2, (yb + 1) * A - 4, (x + 2) * A - 2)
    for x, y in small: F.shadow(x * A + 3, (y + 1) * A - 4, (x + 1) * A - 3)
    pieces = [(yb, "b", x) for x, yb in big] + [(y, "p", x) for x, y in small]
    rng = np.random.default_rng(21)                                    # (variedad: unas al reves y unas mas claras u oscuras que otras)
    def vary(im):
        if rng.random() < 0.5: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        a = np.asarray(im).astype(float).copy(); a[..., :3] *= rng.uniform(0.86, 1.1)
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    for yb, k, x in sorted(pieces):                                    # (de atras adelante; lo que sube, tapa a quien pasa por detras)
        im = vary(boulder if k == "b" else pebble); w_ = 2 if k == "b" else 1
        F.obj.alpha_composite(im, (x * A + (w_ * A - im.width) // 2, (yb + 1) * A - im.height))
        for j in range(1, (im.height + A - 1) // A):
            for i in range(w_): F.pri[(x + i, yb - j)] = max(F.pri.get((x + i, yb - j), 0), j)


DECO = {"cristales": crystals, "roca": rocks}


def build(name, v):
    F = Floor(W, H); G = F.G; yy, xx = np.mgrid[0:F.AH, 0:F.AW]
    rng = np.random.default_rng(11)
    G[:] = hexc("#070a1c")                                             # el vacio: azul muy oscuro, con estrellas sueltas
    for _ in range(140):
        x, y = rng.integers(0, F.AW), rng.integers(0, F.AH)
        G[y, x] = hexc(("#3a4670", "#6e7cb0", "#c8d4ff", "#fff6d8")[rng.integers(0, 4)])
    space = G.copy()
    room = np.zeros((F.AH, F.AW), bool)                                # la losa: lo que se pisa, una columna mas a cada lado (sus paredes) y su
    room[(Y0 - 1) * A:(Y0 + RH + 3) * A, (X0 - 1) * A:(X0 + RW + 1) * A] = True   #   cara de abajo (3 filas), redondeada
    valley = ndimage.gaussian_filter((~room).astype(float), 5.0) > 0.5
    noise = ndimage.gaussian_filter(rng.random((F.AH, F.AW)), 6.0); noise = (noise - noise.min()) / (noise.max() - noise.min())
    fl = [hexc(c) for c in v["floor"]]                                  # el suelo: tres tonos, en manchas suaves
    lvl = np.digitize(noise, [0.42, 0.62])
    for k in range(3): G[~valley & (lvl == k)] = fl[k]
    face, side = cliff_walls(G, valley, v["edge"], rim=v["rim"], foot="#0a0c1e", seed=12)
    face = face.astype(bool)
    sides = (side > 0) & ~face                                          # sin la roca de los lados (el autor): el vacio; su canto clarito sigue
    G[sides | valley] = space[sides | valley]                           #   subiendo desde las esquinas redondas de la roca de abajo
    valley = valley | sides                                             # (y el halo de los cristales, solo sobre la losa)
    DECO[name](F, v, ~valley, yy, xx)
    walk = {(x, y) for x in range(X0, X0 + RW) for y in range(Y0, Y0 + RH)} - F.blocked - {UB}
    F.blocked |= {(x, y) for x in range(W) for y in range(H)} - walk - {UB}
    seen, todo = set(), [ARRIVE]                                        # (se llega a todo: al ultraente y a la grieta de vuelta)
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    assert (UB[0], UB[1] + 1) in seen and walk <= seen, "hay casillas sueltas"
    assert all(X0 >= 8 and X0 + RW <= W - 8 for _ in [0]) and Y0 >= 6 and Y0 + RH <= H - 6, "lo que se pisa llega al margen"
    n = F.save(f"ultra_{name}", f"Ultra Space {name.capitalize()}", walk)
    json.dump({"ub": UB, "arrive": ARRIVE}, open(OUT + f"ultra_{name}_points.json", "w"))
    g = Image.fromarray(F.G).convert("RGBA")
    for layer in (F.obj, F.up, F.air, F.front): g.alpha_composite(layer)
    g.resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(f"work/capturas/ultra_{name}.png")
    print(f"ultra_{name}: {n} baldosas; {len(walk)} casillas transitables")


for name in (sys.argv[1:] or ROOMS):
    build(name, ROOMS[name])
