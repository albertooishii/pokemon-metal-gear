#!/usr/bin/env python3
"""Las guaridas de los legendarios (posjuego, la isla Akun: el autor; antes, las salas del ultraespacio: su plano aprobado,
work/planos/ultraespacio_plano.py): una losa de 17x15 casillas flotando en el vacio (azul muy oscuro con estrellas sueltas), con su borde de
roca en 3/4 (acantilado.cliff_walls: lados y, abajo, su cara que cae al vacio), el legendario al fondo (arriba, en el centro: un evento,
MGGuarida de guarida.rb; vencido, huido o capturado, en su sitio se abre la grieta de salida: el autor). Lo que se pisa no llega al borde: 8
columnas y 6 filas de vacio.
  - cristales (Zapdos): suelo oscuro y racimos de cristal que brillan en cian (los de la hoja de cueva de Anil, bw_cave.crystals, como la
    obsidiana de los tuneles), con su halo en el suelo.
  - hielo (Articuno): la de cristales, en hielo: el suelo helado y los cristales de hielo, con su halo blanco.
  - roca (Ho-Oh): un paso de 5 casillas que serpentea entre peñascos de piedra antigua con los cantos dorados (las rocas de la hoja de cueva
    de Anil, las de los tuneles, recoloreadas).
  - agua (Lugia): una poza verdosa (el agua del Pasaje subterraneo) con un paso de roca que serpentea hasta el islote del legendario, y
    detras de el una cascada que cae del vacio; el agua llega al borde de la losa y, por todo el de delante, rebosa y cae al vacio.
  - natural (Celebi): hierba alta rara de un verde palido, plantas finas y tiesas como de papel y algun arbol a los lados.
  - lava (Moltres): charcos de lava que burbujean, con su costra oscura en la orilla, y fumarolas. Salida en work/blocks/guarida_<sala>_* y
    work/capturas/guarida_<sala>.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/guaridas_blocks.py [sala]"""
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
LEGEND, ARRIVE = (CX, Y0 + 1), (CX, Y0 + RH - 2)                      # (el legendario, donde despues se abre la salida, y donde aparece Snake)
ROCK = ("#0e1024", "#1a1e3c", "#2a2f56", "#3e4676", "#5a6496")       # (la roca del borde: azul noche, como el vacio)
ROOMS = {
    "cristales": dict(floor=("#20243a", "#272c46", "#2e3452"), glow="#5fd0e8", edge=ROCK, rim=("#8a94c8", "#5a6494"),
                      crystal=[(10, 30, 50), (20, 70, 100), (40, 140, 170), (110, 220, 235), (220, 250, 255)],
                      pieces=[("grande", 9, 8), ("grande", 22, 9), ("mediano", 10, 14), ("mediano", 23, 15), ("pequeno", 12, 18), ("pequeno", 13, 18),
                              ("pequeno", 20, 18), ("pequeno", 21, 18), ("pequeno", 14, 9), ("pequeno", 19, 10)]),
    "hielo": dict(floor=("#8ea4bc", "#98aec6", "#a2b8d0"), glow="#d8f0ff", edge=("#14203a", "#2c4870", "#4e78a2", "#80a8cc", "#bcdcf2"),
                  rim=("#f2f8ff", "#b8d0e8"), crystal=[(40, 70, 110), (90, 130, 175), (150, 195, 230), (210, 238, 252), (255, 255, 255)],
                  pieces=[("grande", 9, 8), ("grande", 22, 9), ("mediano", 10, 14), ("mediano", 23, 15), ("pequeno", 12, 18), ("pequeno", 13, 18),
                          ("pequeno", 20, 18), ("pequeno", 21, 18), ("pequeno", 14, 9), ("pequeno", 19, 10)]),
    "roca": dict(floor=("#34302c", "#3c3732", "#443e38"), edge=("#141210", "#26221e", "#3e3832", "#5e564c", "#867c6e"),
                 rim=("#e8cc78", "#a8883e"), rock=("#1c1916", "#36312b", "#5a5248", "#8a8070", "#e2c470"),
                 path=[0, 1, 2, 2, 1, 0, -1, -2, -2, -1, 0, 1, 1, 0, 0]),   # (el centro del paso en cada fila, desde arriba)
    "agua": dict(floor=("#1e2a34", "#24323c", "#2a3a44"), glow="#43765b", edge=ROCK, rim=("#8a94c8", "#5a6494"), foam=("#cfe6d6", "#a6ccb4"),
                 water=("#152c26", "#20443a", "#2d5a49", "#43765b", "#679879", "#a0c69d"), shallow=("#6fa88a", "#5e9a7c", "#548e72"),
                 stone=("#1c2238", "#3a4262", "#566084", "#7a84aa", "#a8b0d4"), kerb=(6, 5), fall=(CX - 1, CX, CX + 1),
                 path=[0, 0, 1, 1, 1, 1, 0, 0, 0]),                  # (el paso de roca por la poza, de la fila Y0+3 a la Y0+11)
    "natural": dict(floor=("#1c2a26", "#22322c", "#283a32"), edge=ROCK, rim=("#8a94c8", "#5a6494"),
                    grass=("#16302a", "#2e5248", "#4f7e6c", "#86b49c", "#b8dcc6"),
                    grass_ovals=[(12, 11, 3.2, 3.4), (20.5, 13, 3, 3.6), (15.5, 17.2, 3.2, 1.6)],
                    paper=("#4a4a44", "#7c7a6e", "#b8b4a0", "#e4e0cc", "#fffdf2"),
                    plants=[("mediano", 11, 7), ("pequeno", 17, 10), ("mediano", 21, 8), ("pequeno", 16, 14), ("mediano", 12, 19), ("pequeno", 10, 16),
                            ("mediano", 21, 19), ("pequeno", 19, 6)],
                    trees=[(X0, Y0 + 1), (X0, Y0 + 6), (X0 + RW - 2, Y0 + 2), (X0 + RW - 2, Y0 + 9), (X0, Y0 + 12)]),
    "lava": dict(floor=("#2c2422", "#332a27", "#3a302c"), edge=("#120c0c", "#241614", "#3e2620", "#5e3a2c", "#86563e"), rim=("#c88a5a", "#8a5634"),
                   mud=("#8a1c04", "#c03208", "#e45c10", "#f88c22", "#fcbc44", "#ffe888"), shallow=("#fcbc44", "#f8a032", "#f08024"),
                   foam=("#3a2018", "#5a3020"),
                   puddles=[(11.0, 9.0, 2.1, 1.5), (21.6, 9.2, 1.8, 1.6), (12.0, 15.2, 1.6, 1.3), (22.2, 16.1, 2.1, 1.3), (17.8, 12.2, 1.5, 1.2)],
                   glow="#e86420", grass_ovals=[],
                   fumaroles=[(12, 11), (19, 8), (22, 18)],
                   vapor=[206, 198, 190], bubbles=[244, 150, 70]),
}
SHEET = np.asarray(Image.open(bw_cave.SHEET).convert("RGBA"))[::2, ::2]   # (la hoja de cueva de Anil, a pixeles de arte)


def lay(F, name, cells, join=()):                                     # (para la vista previa: un autotile en su primer fotograma, como en RMXP;
    from foso_metal import compose                                     #   fuera del mapa sigue, como en el juego: blocks_map.rb)
    fr = np.array(Image.open(OUT + name + ".png").convert("RGBA"))[::2, ::2][:, :48]
    cs = {(x + 1, y + 1) for x, y in cells | set(join)}
    cs |= {(x + dx, y + dy) for x, y in cs for dx in (-1, 0, 1) for dy in (-1, 0, 1) if not (1 <= x + dx <= W and 1 <= y + dy <= H)}
    img = compose(cs, fr, W + 2, H + 2)[A:-A, A:-A].copy()
    for x, y in join: img[y * A:(y + 1) * A, x * A:(x + 1) * A] = 0
    return Image.fromarray(img)


def tint(a, stops, m):                                                 # los pixeles m de a (RGBA, float), por su luz, a los colores stops
    L = a[..., :3] @ [0.3, 0.59, 0.11]; lo, hi = np.percentile(L[m], 3), np.percentile(L[m], 99)
    st = np.array([hexc(c) for c in stops], float)
    q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(st) - 1); i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]
    a[..., :3][m] = (st[i] * (1 - f) + st[i + 1] * f)[m]


def recolor(x, y, w, h, stops):                                       # una pieza de la hoja, por su luz, a los colores stops
    a = SHEET[y:y + h, x:x + w].astype(float).copy(); tint(a, stops, a[..., 3] > 0)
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


ROCK_TEX = np.asarray(Image.open("referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/Exterior1.png").convert("RGBA"))[480:544:2, 160:224:2][7:23, 8:24]
def stone(F, x, y, rng, v):                                           # una piedra plana del paso, ancha y de borde irregular: la tapa con las facetas
    yy_, xx_ = np.mgrid[0:A, 0:A] + 0.5                                 #   de la roca en el agua de Anil (B/N), con luz arriba a la izquierda; su canto,
    cx, cy, rx, ry = A / 2 + rng.uniform(-0.5, 0.5), A / 2 - 1, rng.uniform(6.6, 7.4), rng.uniform(4.2, 4.8)   # en sombra; la raya mojada y la espuma
    ph = rng.uniform(0, 6.3, 2)
    def shape(dy=0, grow=0):
        th = np.arctan2(yy_ - cy - dy, xx_ - cx); k = 1 + 0.09 * np.sin(3 * th + ph[0]) + 0.05 * np.sin(5 * th + ph[1])
        return ((xx_ - cx) / (rx * k + grow)) ** 2 + ((yy_ - cy - dy) / (ry * k + grow)) ** 2 <= 1
    c = {n: hexc(h) for n, h in zip(("out", "face", "top", "hi"), v["stone"][:4])} | {"wet": hexc(v["stone"][0])}
    G = np.zeros((A, A, 4), float)
    top, side = shape(), shape(2) & ~shape()
    foam = shape(2, 1.7) & ~shape(2, 0.5) & ((yy_ > cy + 1) | (np.abs(xx_ - cx) > rx - 1))
    gap = np.sin(np.arctan2(yy_ - cy, xx_ - cx) * 4 + ph[0]) > 0.8   # (rota a trozos)
    G[foam & ~gap] = (*hexc(v["foam"][0]), 190); G[foam & gap] = (*hexc(v["foam"][1]), 90)
    out = shape(2, 0.9) & ~top & ~side
    G[out] = (*c["out"], 255); G[side] = (*c["face"], 255)
    G[side & ~shape(1)] = (*c["wet"], 255)                              # (la raya mojada, abajo)
    t = ROCK_TEX.astype(float).copy(); tint(t, v["stone"][1:], t[..., 3] > 0)
    G[top] = t[top]; G[top, 3] = 255
    rim = top & ~shape(1, -0.2) & (yy_ < cy + 1)                        # (el canto de arriba, con luz)
    G[rim & (xx_ < cx + rx * 0.6)] = (*c["hi"], 255)
    G[..., :3] *= rng.uniform(0.94, 1.06)
    F.obj.alpha_composite(Image.fromarray(G.clip(0, 255).astype(np.uint8), "RGBA"), (x * A, y * A))


def curb(F, v, surf):                                                  # el bordillo de la losa (el autor: pequeñito, de la roca de la sala, como de
    K, Hf = v["kerb"]                                                   #   hormigon), arriba y a los lados (por delante, el agua rebosa): su tapa con
    ftop = int(np.nonzero(F.face_mask[:, CX * A + A // 2])[0].min())   #   luz, con sus juntas, y, en el de arriba, su cara en sombra, que mira hacia
    ext = surf.copy(); r0 = ftop - 2 * A; ext[r0:] |= surf[r0][None, :]   # abajo; en los de los lados, su canto de dentro en sombra
    kerb = surf & (ndimage.distance_transform_edt(ext) <= K); kerb[ftop:] = False   # (hasta el borde de delante, donde empieza la cara)
    kface = np.zeros_like(kerb)
    for k in range(1, Hf + 1): kface |= np.roll(kerb, k, 0)
    kface &= surf & ~kerb; kface[ftop:] = False
    e = [np.array(hexc(c), float) for c in v["edge"]]
    G = F.G; nz = ndimage.gaussian_filter(np.random.default_rng(15).random(G.shape[:2]), 1.2)
    G[kerb] = np.where((nz > np.percentile(nz[kerb], 70))[..., None], e[4] * 0.9 + e[3] * 0.1, e[3])[kerb].astype(np.uint8)
    G[kerb & ~ndimage.binary_erosion(ext, iterations=1)] = e[2].astype(np.uint8)        # (su borde de fuera, sobre el vacio)
    inner = kerb & ~ndimage.binary_erosion(kerb | ~surf, iterations=1) & ~kface         # (su canto de dentro, en los lados)
    G[inner & (np.roll(kface, -1, 0) == 0)] = e[2].astype(np.uint8)
    rows = np.nonzero(kface.any(1))[0]
    for y in rows:                                                      # (la cara: de la luz de arriba a la sombra de abajo)
        t = (y - rows.min()) / max(1, len(rows) - 1); G[y][kface[y]] = (e[2] * (1 - t) + e[1] * t).astype(np.uint8)
    G[kface & ~np.roll(kface, -1, 0)] = e[0].astype(np.uint8)          # (la raya mojada, al pie)
    yy_, xx_ = np.nonzero(kerb | kface)                                  # (las juntas del hormigon, cada dos casillas)
    j = ((xx_ % (2 * A)) == 0) & (kerb | kface)[yy_, np.minimum(xx_ + 1, G.shape[1] - 1)] & (kerb | kface)[yy_, np.maximum(xx_ - 1, 0)]
    G[yy_[j], xx_[j]] = e[1].astype(np.uint8)
    jy = ((yy_ % (2 * A)) == 0) & ~kface[yy_, xx_] & (np.abs(xx_ - CX * A) > (RW // 2 - 1) * A)
    G[yy_[jy], xx_[jy]] = e[1].astype(np.uint8)
    lo = np.nonzero(kerb.any(1))[0].max()                               # el final de los de los lados, en 3/4 (el autor): su tapa acaba redondeada y,
    for x0, x1 in ((0, CX * A), (CX * A, G.shape[1])):                  #   debajo, su cara en sombra que mira hacia abajo, como la del de arriba
        m = kerb.copy(); m[:, :x0] = False; m[:, x1:] = False
        cols = np.nonzero(m[lo - Hf - 2:lo + 1].any(0))[0]
        if not len(cols): continue
        c0, c1 = cols.min(), cols.max()
        for k, y in enumerate(range(lo - Hf + 1, lo + 1)):             # (la cara: de la luz a la sombra; al pie, la raya mojada)
            t = k / max(1, Hf - 1); G[y, c0:c1 + 1] = (e[2] * (1 - t) + e[1] * t).astype(np.uint8)
            kface[y, c0:c1 + 1] = True; kerb[y, c0:c1 + 1] = False
        G[lo, c0:c1 + 1] = e[0].astype(np.uint8)
        yc = lo - Hf                                                    # (la tapa, con sus esquinas de abajo redondeadas y su canto con luz)
        G[yc, c0 + 1:c1] = (e[4] * 0.9 + e[3] * 0.1).astype(np.uint8)
        G[yc, c0] = G[yc, c1] = e[2].astype(np.uint8)
        G[yc + 1:lo + 1, c0] = G[yc + 1:lo + 1, c1] = e[1].astype(np.uint8)
    return kerb, kface


def pool(F, v, glow_ok, yy, xx):                                      # la poza verdosa (el agua de B/N, con su orilla: orilla.water, en los verdes
    from orilla import water, kit_water, pond                          #   del agua del Pasaje subterraneo), con piedras planas por las que se pasa
    from subterraneo import recolor                                    #   hasta el islote del legendario, y la cascada que cae del vacio detras de el
    from foso_metal import compose
    sea = kit_water("Sea without shore", "Guarida poza", v["water"]); fall = recolor("catarataCueva", "Pasaje cascada", rim=False)
    islets = [(CX - 1, Y0 + 1, CX + 1, Y0 + 2), (CX - 1, Y0 + RH - 3, CX + 1, Y0 + RH - 2)]   # (el del legendario y, abajo, donde aparece Snake)
    path, prev = [], None                                               # (de abajo arriba: donde cambia de columna, la piedra de al lado)
    for k, o in enumerate(reversed(v["path"])):
        y = Y0 + 2 + len(v["path"]) - k
        if prev is not None and prev != o: path.append((CX + o, y + 1))
        path.append((CX + o, y)); prev = o
    kerb, kface = curb(F, v, glow_ok)
    isl = ndimage.binary_dilation(pond(F.AW, F.AH, islets, r=8), np.ones((9, 9), bool) & (np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.2))   # (su casilla entera, seca)
    wet = ~(~glow_ok | F.face_mask | kerb | kface) & ~isl                 # (el agua, hasta el bordillo y, por delante, hasta el borde de la losa)
    left = glow_ok & ~F.face_mask & ~kerb & ~kface & ~ndimage.binary_dilation(isl, iterations=3)
    left &= ~ndimage.binary_opening(wet, np.ones((3, 3), bool))          # (lo que no moja en los rincones: del bordillo)
    F.G[left] = hexc(v["edge"][3])
    nz = ndimage.gaussian_filter(np.random.default_rng(8).random((F.AH, F.AW)), 1.6)   # los islotes: losas de la roca de las piedras, en manchas
    lv = np.digitize(nz, np.percentile(nz[isl], [30, 80]))             #   suaves (se pisan), con su canto de arriba con luz y el de abajo en sombra
    for k, h in enumerate(("#4a5378", "#566084", "#606a8e")): F.G[isl & (lv == k)] = (np.array(hexc(h), float) * 0.9).astype(np.uint8)
    below = isl & ~np.vstack([isl[3:], np.zeros((3, F.AW), bool)])       # (las 3 filas de abajo de cada islote: su canto)
    F.G[below] = hexc(v["stone"][1]); F.G[isl & ~np.vstack([isl[1:], np.zeros((1, F.AW), bool)])] = hexc(v["stone"][0])
    top_edge = isl & ~np.vstack([np.zeros((1, F.AW), bool), isl[:-1]])
    F.G[top_edge & ~below] = hexc(v["stone"][3])
    g_ = (np.round(0.2 * np.exp(-ndimage.distance_transform_edt(~wet) / 14) * 8) / 8)[..., None] * glow_ok[..., None]   # (su luz verde, en
    F.G[:] = (F.G * (1 - g_) + hexc(v["glow"]) * g_).astype(np.uint8)  #   el suelo de la losa)
    POOL = water(F, wet, F.G.copy(), autotile=sea, foam=v["foam"], shallow=v["shallow"], tag=0)   # (sin la etiqueta de charco: en las
    #                                                                     piedras, Snake no se hunde hasta la cintura)
    rng = np.random.default_rng(5)
    for c in path:                                                      # (las piedras se pisan: su casilla, de paso)
        stone(F, *c, rng, v); F.autos[c] = (sea, (0, 0, 0))
    POOL -= set(path)
    FALL = ({(x, y) for x in v["fall"] for y in range(0, Y0 + 1)}       # (la que cae del vacio detras del legendario (en ella se abre la grieta de
    #                                                                     salida: el autor) y, por todo el
            | {(x, y) for x in range(X0, X0 + RW) for y in range(Y0 + RH - 1, H)})   # borde de delante, la poza que rebosa y cae al vacio: el autor)
    F.autos_top = {c: (fall, (15, 0, 0)) for c in FALL}
    F.blocked |= POOL | FALL
    F.join = {sea: [fall]}
    o = np.array(F.obj); yl = (Y0 + RH - 1) * A                         # (por el borde de delante, el agua pasa por encima del canto: sin la roca
    lip = ~wet[yl:yl + A, X0 * A:(X0 + RW) * A] & ~(kerb | kface)[yl:yl + A, X0 * A:(X0 + RW) * A]   # que la orilla pone en la ultima fila, se ve la
    o[yl:yl + A, X0 * A:(X0 + RW) * A][lip] = 0                         #   cascada que empieza; el final del bordillo de los lados, si)
    fx0, fx1 = min(v["fall"]) * A, (max(v["fall"]) + 1) * A             # (y la de detras pasa por delante del bordillo de arriba: en esas casillas,
    ky = slice((Y0 - 1) * A, Y0 * A)                                    #   el suelo es el bordillo, no el agua; lo que moja, del agua de la poza)
    seg = o[ky, fx0:fx1].astype(float); al = seg[..., 3:4] / 255       # (lo que moja: el agua de la poza con su espuma de la orilla, en el suelo)
    gw = F.G[ky, fx0:fx1]; m = wet[ky, fx0:fx1]
    gw[m] = (seg[..., :3] * al + np.array(hexc(v["water"][2]), float) * (1 - al))[m].astype(np.uint8)
    o[ky, fx0:fx1] = 0
    for x in v["fall"]: F.autos.pop((x, Y0 - 1), None); POOL.discard((x, Y0 - 1))
    F.obj.paste(Image.fromarray(o))
    y0 = (Y0 + RH + 3) * A                                              # (la caida de delante, que se pierde en la oscuridad del vacio, a escalones)
    for k, al in enumerate((60, 110, 160, 200, 230)):
        F.R(X0 * A, y0 + k * 6, (X0 + RW) * A, y0 + (k + 1) * 6 if k < 4 else F.AH, (*hexc("#070a1c"), al))
    ftop = int(np.nonzero(F.face_mask[:, CX * A + A // 2])[0].min())
    side = (F.face_mask | (yy >= ftop)) & ((xx < X0 * A + 8) | (xx >= (X0 + RW) * A - 8)) & ~kerb & ~kface   # (a los lados de la cascada grande,
    F.G[side] = hexc("#070a1c")                                         #   bordillo acaba donde empieza la cascada: el autor; en la fila del borde,
    o = np.array(F.obj); o[side & (yy < (Y0 + RH) * A)] = (*hexc("#070a1c"), 255); F.obj.paste(Image.fromarray(o))   # tapando el agua de debajo)
    F.preview_under = [lay(F, sea, POOL | set(path), FALL - POOL), lay(F, fall, FALL)]


def tall_patches(F, v, avoid=frozenset()):                            # hierba alta (la del kit de B/N, recoloreada por su luz a v["grass"]; se pisa)
    from nieve import tall_grass                                       #   en manchas redondeadas, algo irregulares (v["grass_ovals"]: nada de
    st = np.array([hexc(c) for c in v["grass"]], float)                 #   rectangulos), sin las casillas avoid
    def recolor_(a):
        L = a[..., :3] @ [0.3, 0.59, 0.11]; vis = a[..., 3] > 0; lo, hi = np.percentile(L[vis], 2), np.percentile(L[vis], 99)
        q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(st) - 1); i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]
        a = a.copy(); a[..., :3] = st[i] * (1 - f) + st[i + 1] * f; return a
    grass = set()
    for k, (cx, cy, rx, ry) in enumerate(v["grass_ovals"]):
        g = np.random.default_rng(40 + k).random(2)
        grass |= {(x, y) for x in range(int(cx - rx - 2), int(cx + rx + 3)) for y in range(int(cy - ry - 2), int(cy + ry + 3))
                  if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1 + 0.2 * np.sin(np.arctan2(y - cy, x - cx) * 3 + g[0] * 6)}
    grass -= set(avoid)
    grass = {(x, y) for x, y in grass if ((x, y - 1) in grass or (x, y + 1) in grass) and ((x - 1, y) in grass or (x + 1, y) in grass)}   # (la
    F.grass = tall_grass(grass, "referencias/essentials_bw/repo/Graphics/Tilesets/Outdoor_summer.png", recolor_)   # hierba del kit no tiene
    return grass                                                        #   pieza para una sola fila ni columna)


def wilds(F, v, glow_ok, yy, xx):                                     # la sala natural: hierba alta rara, de un verde palido (la del kit de B/N,
    #                                                                     recoloreada; se pisa), plantas finas y tiesas como de papel (los cristales
    from bosque import trees, lawn                                     #   de la hoja de Anil, en blanco papel; no se pisan) y algun arbol a los lados
    fl = glow_ok & np.isin(F.G.astype(np.int32) @ [65536, 256, 1], [int(c.lstrip("#"), 16) for c in v["floor"]])   # (el suelo, no su
    F.G[fl] = F.tiled(lawn(muted=True))[fl]                             #   canto ni su cara: el cesped de los demas mapas, el de la isla Akun: el autor)
    grass = tall_patches(F, v, {(x + i, y + j) for x, y in v["trees"] for i in (0, 1) for j in (-1, 0, 1)})   # (los arboles, los del bosque
    assert not {(x, y) for _, x, y in v["plants"]} & grass, "una planta de papel en la hierba"   #   de la isla Akun)
    paper = bw_cave.crystals(v["paper"])
    for kind, x, yb in sorted(v["plants"], key=lambda p: p[2]):         # (de atras adelante, con su sombra)
        im = paper[kind]; F.shadow(x * A + 3, (yb + 1) * A - 4, (x + 1) * A - 3)
        F.obj.alpha_composite(im, (x * A + (A - im.width) // 2, (yb + 1) * A - im.height))
        F.blocked.add((x, yb))
        for j in range(1, (im.height + A - 1) // A): F.high.add((x, yb - j))
    trees(F, v["trees"], np.random.default_rng(7), muted=True)
    for x, y in v["trees"]: F.high |= {(x + i, y - 1) for i in (0, 1)}  # (su copa, que sube una fila, tapa a quien pasa por detras)


def toxic(F, v, glow_ok, yy, xx):                                     # la sala de veneno: charcos de lodo morado (el agua de B/N con su orilla, en
    from orilla import water, kit_water                                #   morados; no se pisan; burbujean: su vapor, MGVents), hierba alta en violetas
    from nieve import fumarole                                         #   enfermizos (la de la sala natural, recoloreada; se pisa) y fumarolas de vapor
    #                                                                     toxico (las del crater, con su vapor en violeta)
    mud = kit_water("Sea without shore", "Guarida lava", v["mud"])
    wet = np.zeros((F.AH, F.AW), bool)                                  # (en manchas redondeadas, algo irregulares)
    for k, (cx, cy, rx, ry) in enumerate(v["puddles"]):
        ph = np.random.default_rng(50 + k).uniform(0, 6.3, 2); th = np.arctan2(yy - cy * A, xx - cx * A)
        wet |= ((xx - cx * A) / (rx * A)) ** 2 + ((yy - cy * A) / (ry * A)) ** 2 < 1 + 0.16 * np.sin(3 * th + ph[0]) + 0.08 * np.sin(5 * th + ph[1])
    wet &= glow_ok
    g_ = (np.round(0.24 * np.exp(-ndimage.distance_transform_edt(~wet) / 7) * 6) / 6)[..., None] * glow_ok[..., None]   # (su brillo violeta
    F.G[:] = (F.G * (1 - g_) + hexc(v["glow"]) * g_).astype(np.uint8)  #   en el suelo)
    POOL = water(F, wet, F.G.copy(), autotile=mud, foam=v["foam"], shallow=v["shallow"], tag=0)
    F.blocked |= POOL
    F.preview_under = [lay(F, mud, POOL)]
    for x, y in v["fumaroles"]: fumarole(F, x, y)
    if v["grass_ovals"]: tall_patches(F, v, POOL | {(x + i, y + j) for x, y in v["fumaroles"] for i in (-1, 0, 1) for j in (-1, 0, 1)})
    S = 2 * A                                                           # (el vapor: en px de pantalla, como fumarolas.rb)
    F.vents = [[x * S + S // 2, y * S + 20, 8, 6, v["vapor"]] for x, y in v["fumaroles"]] + \
              [[int(cx * S), int(cy * S), int(rx * S * 0.6), int(ry * S * 0.6), v["bubbles"]] for cx, cy, rx, ry in v["puddles"]]


DECO = {"cristales": crystals, "hielo": crystals, "roca": rocks, "agua": pool, "natural": wilds, "lava": toxic}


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
    F.face_mask = face
    DECO[name](F, v, ~valley, yy, xx)
    walk = {(x, y) for x in range(X0, X0 + RW) for y in range(Y0, Y0 + RH)} - F.blocked - {LEGEND}
    F.blocked |= {(x, y) for x in range(W) for y in range(H)} - walk - {LEGEND}
    seen, todo = set(), [ARRIVE]                                        # (se llega a todo: al legendario y a la grieta de vuelta)
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    assert (LEGEND[0], LEGEND[1] + 1) in seen and walk <= seen, f"hay casillas sueltas: {sorted(walk - seen)}"
    assert all(X0 >= 8 and X0 + RW <= W - 8 for _ in [0]) and Y0 >= 6 and Y0 + RH <= H - 6, "lo que se pisa llega al margen"
    n = F.save(f"guarida_{name}", f"Lair {name.capitalize()}", walk)
    if getattr(F, "join", None):                                        # (la poza, sin borde bajo la cascada: blocks_map.rb)
        j = json.load(open(OUT + f"guarida_{name}_blocks.json")); j["autotile_join"] = F.join; json.dump(j, open(OUT + f"guarida_{name}_blocks.json", "w"))
    json.dump({"legend": LEGEND, "arrive": ARRIVE, "vents": getattr(F, "vents", [])}, open(OUT + f"guarida_{name}_points.json", "w"))
    g = Image.fromarray(F.G).convert("RGBA")
    for im in getattr(F, "preview_under", []): g.alpha_composite(im.resize((F.AW, F.AH), Image.NEAREST) if im.size != (F.AW, F.AH) else im)
    for (x, y), t in F.grass.items(): g.alpha_composite(Image.fromarray(t), (x * A, y * A))   # (la hierba alta)
    for layer in (F.obj, F.up, F.air, F.front): g.alpha_composite(layer)
    g.resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(f"work/capturas/guarida_{name}.png")
    print(f"guarida_{name}: {n} baldosas; {len(walk)} casillas transitables")


for name in (sys.argv[1:] or ROOMS):
    build(name, ROOMS[name])
