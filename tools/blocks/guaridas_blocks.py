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
    "hielo": dict(floor=("#c2cee0", "#cfd9e8", "#dbe3ef"), edge=("#14203a", "#2c4870", "#4e78a2", "#80a8cc", "#bcdcf2"),
                  rim=("#f2f8ff", "#b8d0e8"), glow="#d8f0ff", sky="aurora", legend=(8 + 17 // 2, 6)),
    "santuario": dict(floor=("#8a8070", "#948a78", "#7e7566"), edge=("#1c1814", "#332d26", "#524a3e", "#7a705e", "#a69a80"),
                      rim=("#e8cc78", "#a8883e"), sky="atardecer"),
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
    "lava": dict(floor=("#3a3032", "#40363a", "#463b3e"), edge=("#120c0c", "#241614", "#3e2620", "#5e3a2c", "#86563e"), rim=("#c88a5a", "#8a5634"),
                 glow="#e86420", sky="ceniza", fumaroles=[(11, 17), (21, 16)], vapor=[206, 198, 190],
                 ),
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


rect = lambda x0, y0, x1, y1: {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
X1, Y1 = X0 + RW - 1, Y0 + RH - 1


def pmask(F, cells, soft=0):                                          # las casillas, en px (soft: con las esquinas redondeadas)
    m = np.zeros((F.AH, F.AW), bool)
    for x, y in cells: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return ndimage.gaussian_filter(m.astype(float), soft) > 0.5 if soft else m


def floor_px(F, v, glow_ok):                                          # (el suelo de la losa: no su canto ni su cara)
    return glow_ok & np.isin(F.G.astype(np.int32) @ [65536, 256, 1], [int(c.lstrip("#"), 16) for c in v["floor"]])


def halo(F, cx, cy, rx, ry, color, k, glow_ok):                       # una luz en el suelo: px de arte, su color y cuanto
    yy, xx = np.mgrid[0:F.AH, 0:F.AW]
    g = (np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * k * glow_ok)[..., None]
    F.G[:] = (F.G * (1 - g) + np.array(hexc(color)) * g).clip(0, 255).astype(np.uint8)


# =============================== LOS CIELOS (el vacio de cada guarida) ===============================
def sky_aurora(G, yy, xx, rng):                                       # Articuno: la noche, con la aurora (cortinas verdes y azules) y estrellas
    AH, AW = G.shape[:2]
    G[:] = (np.array(hexc("#060a18")) * (1 - yy[..., None] / AH * 0.4) + np.array(hexc("#0c1a2a")) * (yy[..., None] / AH * 0.4)).astype(np.uint8)
    for _ in range(120):
        x, y = rng.integers(0, AW), rng.integers(0, AH); G[y, x] = hexc(("#4a5a80", "#8a9ac8", "#d8e4ff")[rng.integers(0, 3)])
    for cy, amp, ph, col, k in ((46, 12, 0.0, "#5ef0b4", 0.45), (66, 9, 2.1, "#68c4f0", 0.3)):   # (cortinas: el borde de abajo, nitido y
        yc = cy + amp * np.sin(xx / 61.0 + ph) + 4 * np.sin(xx / 23.0 + ph * 2)                       #   claro; hacia arriba se difuminan)
        streak = 1.0                                                  # (cintas suaves)
        a = np.where(yy <= yc, np.exp(-((yc - yy) / 12.0) ** 2), np.exp(-((yy - yc) / 3.0) ** 2))
        a = np.round(a * streak * k * 6) / 6
        G[:] = (G * (1 - a[..., None]) + np.array(hexc(col)) * a[..., None]).astype(np.uint8)


def sky_atardecer(G, yy, xx, rng):                                    # Ho-Oh: el atardecer, del anil arriba al dorado abajo, con nubes
    AH, AW = G.shape[:2]
    stops = np.array([hexc(c) for c in ("#1c1230", "#4a2244", "#9a3c3a", "#d8742e", "#f0b050")], float)
    t = np.clip(yy / AH * 1.15, 0, 1) * (len(stops) - 1); i = np.minimum(t.astype(int), len(stops) - 2); f = (t - i)[..., None]
    G[:] = np.round((stops[i] * (1 - f) + stops[i + 1] * f) / 6) * 6               # (en escalones, como en B/N)
    for _ in range(50):
        x, y = rng.integers(0, AW), rng.integers(0, AH // 4); G[y, x] = hexc(("#8a7ab0", "#f0e0ff")[rng.integers(0, 2)])
    for cy, ph in ((60, 0.4), (150, 2.0), (370, 3.3)):                    # nubes alargadas y sueltas, con el borde de abajo encendido
        bump = np.maximum(0, np.sin(xx / 19.0 + ph)) * 5 + np.maximum(0, np.sin(xx / 11.0 + ph * 2)) * 3
        top = cy - bump; bot = cy + 9
        on = (yy > top) & (yy < bot) & (np.sin(xx / 71.0 + ph) > 0.1)
        G[on] = (G[on] * 0.45 + np.array(hexc("#c87890")) * 0.55).astype(np.uint8)
        lit = on & (yy > bot - 3); G[lit] = (G[lit] * 0.3 + np.array(hexc("#ffd080")) * 0.7).astype(np.uint8)
        dark = on & (yy < top + 2); G[dark] = (G[dark] * 0.85).astype(np.uint8)


def sky_ceniza(G, yy, xx, rng):                                       # Moltres: rojo oscuro, mas encendido abajo, con ceniza suspendida
    AH, AW = G.shape[:2]
    stops = np.array([hexc(c) for c in ("#0e0606", "#220a08", "#3e120a", "#6a2210")], float)
    t = np.clip(yy / AH, 0, 1) * (len(stops) - 1); i = np.minimum(t.astype(int), len(stops) - 2); f = (t - i)[..., None]
    G[:] = np.round((stops[i] * (1 - f) + stops[i + 1] * f) / 5) * 5
    for _ in range(170):
        x, y = rng.integers(0, AW - 1), rng.integers(0, AH)
        G[y, x] = hexc(("#4a4040", "#6a5e5a", "#8a7c74")[rng.integers(0, 3)])
        if rng.random() < 0.15: G[y, x + 1] = hexc("#ff8a3a")           # (alguna ascua)


SKY = {"aurora": sky_aurora, "atardecer": sky_atardecer, "ceniza": sky_ceniza}


# =============================== HIELO: ARTICUNO ===============================
# (el boceto, work/planos/guaridas_plano.py): nieve en polvo abajo y ante Articuno; en medio, la placa de hielo que hace resbalar, con sus
# bloques (el puzle: ICE_SLIDES resbaladas como minimo); a los lados, columnas de hielo altas (no se rodea); carambanos bajo el borde
ICE_LEGEND = (CX, Y0)                                                  # (todo, una fila mas arriba que en el boceto: el autor; Articuno, en la de
ICE_TOP = {ICE_LEGEND}                                                #   arriba, y abajo, mas nieve)
ICE_GUARD = {(15, 6), (17, 6)}                                        # (a sus lados, un cristal pequeno: se le habla solo desde abajo, al acabar el puzle)
ICE = rect(10, 6, 22, 15) - ICE_TOP - ICE_GUARD                                 # (hasta el borde de arriba: los cristales, encima, asomando: el autor)
ICE_SNOW = ICE_TOP | rect(X0, 16, X1, Y1)
ICE_SIDES = rect(X0, Y0, 9, 15) | rect(23, Y0, X1, 15)
ICE_RIM = rect(X0, Y0 - 1, 14, Y0 - 1) | rect(18, Y0 - 1, X1, Y0 - 1)    # (los cristales de arriba: con el pie en el borde, fuera de la losa)
ICE_BLOCKS = [(10, 11), (10, 15), (11, 13), (12, 6), (15, 7), (15, 10), (16, 14), (17, 12), (18, 10), (20, 9), (21, 12), (22, 7)]
ICE_SLIDES = 5


def ice_slides(block):                                                # resbaladas minimas de la llegada a una casilla junto a Articuno (desde
  #                                                                       cualquier lado se le habla; como en el juego: se
    from collections import deque                                     #   resbala hasta chocar o hasta pisar la nieve)
    ok = ICE | ICE_SNOW
    def slide(p, d):
        x, y = p
        while True:
            n = (x + d[0], y + d[1])
            if n in block or n not in ok: return (x, y)
            x, y = n
            if n in ICE_SNOW: return n
    best, q = {ARRIVE: 0}, deque([ARRIVE])
    while q:
        p = q.popleft()
        for d in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            n = (p[0] + d[0], p[1] + d[1])
            if n in block or n not in ok: continue
            t, c = (n, 0) if p in ICE_SNOW and n in ICE_SNOW else ((slide(p, d) if n in ICE else n), 1)
            if t not in best or best[p] + c < best[t]: best[t] = best[p] + c; (q.appendleft if c == 0 else q.append)(t)
    near = [best[(ICE_LEGEND[0] + dx, ICE_LEGEND[1] + dy)] for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if (ICE_LEGEND[0] + dx, ICE_LEGEND[1] + dy) in best]
    return min(near) if near else None


VITRO = "referencias/GS Vitro[1.2.3]/Pokemon GS Vitro/Graphics/Tilesets/"
_VITRO = {}
def vitro(sheet, x, y, w, h):                                         # un trozo de una hoja de Pokemon GS Vitro, en px de arte (la hoja esta a
    if sheet not in _VITRO: _VITRO[sheet] = np.asarray(Image.open(VITRO + sheet).convert("RGBA"))[::2, ::2]   #   x2), apagado como los de MGS
    return Image.fromarray(bw_cave.desat(_VITRO[sheet][y:y + h, x:x + w]))
# los cristales de hielo de la cueva de hielo de Vitro (V-Cueva Hielo): el grande (2x2), los altos (1x2) y los pequenos (1x1), en px de arte
ICE_CRYSTALS = {"grande": (96, 288, 32, 32), "alto": (64, 288, 16, 32), "alto2": (64, 320, 16, 32), "pequeno": (48, 304, 16, 16),
                "pequeno2": (80, 304, 16, 16), "cupula": (80, 288, 16, 16), "cupula2": (112, 336, 16, 16)}
ICY = 194 * 8                                                         # (la Cueva Glaciada de Anil: la hoja de cueva, 194 filas mas abajo)
ICE_B = [[2320, 2321, 2322], [2328, 2329, 2330], [2336, 2337, 2338]]  # (su hielo, como el lago de la Cueva: tools/blocks/cueva_blocks.py)
ICE_IN = {"se": 2323, "sw": 2324, "ne": 2331, "nw": 2332}
SNOW_ROCK = (1693, 1701)                                              # (su roca nevada pequena: la copa y la base)


def put_sprite(F, im, x, y, w):                                       # un adorno de w casillas de ancho con el pie en la fila y (desde la columna x):
    F.shadow(x * A + 2, (y + 1) * A - 4, (x + w) * A - 1, 5)            #   en la capa de objetos, con su sombra; su base no se pisa y lo que sube,
    F.obj.alpha_composite(im, (x * A + (w * A - im.width) // 2, (y + 1) * A - im.height))   #   tapa a quien pasa por detras
    for i in range(w):
        F.blocked.add((x + i, y))
        for j in range(1, (im.height + A - 1) // A): F.pri[(x + i, y - j)] = max(F.pri.get((x + i, y - j), 0), j)


def hielo(F, v, glow_ok, yy, xx):
    assert ice_slides(set(ICE_BLOCKS) | ICE_GUARD | {ICE_LEGEND}) == ICE_SLIDES, "el puzle del hielo ha cambiado"
    fl = floor_px(F, v, glow_ok)
    g = Image.fromarray(F.G).convert("RGBA")                            # el suelo, el de la cueva de hielo de Vitro; encima, el hielo que resbala
    flo = [vitro("V-Cueva Hielo.png", 48, 96 + 16 * k, 16, 16) for k in (0, 1)]   #   de la Cueva Glaciada de Anil (como su lago)
    for x in range(X0 - 1, X1 + 2):
        for y in range(Y0 - 1, Y1 + 2): g.alpha_composite(flo[(x * 3 + y) % 2], (x * A, y * A))
    for x, y in ICE: g.alpha_composite(Image.fromarray(bw_cave.desat(np.asarray(bw_cave.blob(ICE, ICE_B, ICE_IN, x, y)))), (x * A, y * A))
    F.G[fl] = np.asarray(g.convert("RGB"))[fl]
    F.ice = set(ICE) - set(ICE_BLOCKS)
    halo(F, ICE_LEGEND[0] * A + 8, ICE_LEGEND[1] * A + 10, 30, 18, "#ffffff", 0.3, glow_ok)   # (la luz de la aurora, ante Articuno)
    rng = np.random.default_rng(31)                                    # a los lados y arriba, racimos de cristales de hielo de Vitro: arriba del todo,
    left = set(ICE_SIDES)                                              #   los grandes en el borde de la losa, asomando por encima (el autor); a los
    big = []                                                           #   lados, al tresbolillo; y en lo que queda, los altos y los pequenos
    rim = set(ICE_RIM); left |= rim | ICE_GUARD
    for x in range(X0, X1, 2):
        if {(x, Y0 - 1), (x + 1, Y0 - 1)} <= rim: big.append((x, Y0 - 1)); left -= {(x, Y0 - 1), (x + 1, Y0 - 1)}
    for y in range(Y0 + 1, 16, 2):                                     # (los de los lados, de dos en dos filas)
        for x in (X0, X1 - 1):
            if {(x, y), (x + 1, y), (x, y - 1), (x + 1, y - 1)} <= left: big.append((x, y)); left -= {(x, y), (x + 1, y), (x, y - 1), (x + 1, y - 1)}
    small = sorted(left, key=lambda c: c[1])
    F.blocked |= ICE_SIDES | ICE_GUARD                                 # (no se rodea la placa: ni por detras de los cristales)
    for y_, kind, x in sorted([(y, "g", x) for x, y in big] + [(y, "s", x) for x, y in small]):
        if kind == "g": put_sprite(F, vitro("V-Cueva Hielo.png", *ICE_CRYSTALS["grande"]), x, y_, 2); continue
        k = ("alto", "alto2", "pequeno", "pequeno2", "cupula", "cupula2")[int(rng.integers(0, 6))] if (x, y_ - 1) not in small else ("pequeno", "pequeno2", "cupula", "cupula2")[int(rng.integers(0, 4))]
        if (x, y_) in ICE_GUARD: k = "cupula"                          # (los dos de junto a Articuno, iguales)
        put_sprite(F, vitro("V-Cueva Hielo.png", *ICE_CRYSTALS[k]), x, y_, 1)
    for x, y in sorted(ICE_BLOCKS, key=lambda c: c[1]):               # los bloques del puzle: las rocas nevadas de la Cueva Glaciada
        top, base = (Image.fromarray(bw_cave.desat(bw_cave.piece(i))) for i in SNOW_ROCK)
        F.obj.alpha_composite(top, (x * A, (y - 1) * A)); F.pri[(x, y - 1)] = max(F.pri.get((x, y - 1), 0), 1)
        F.obj.alpha_composite(base, (x * A, y * A)); F.blocked.add((x, y))
    face = F.face_mask                                                 # carambanos: cuelgan del pie de la cara de la losa, sobre el vacio
    for X in range(F.AW):
        ys = np.nonzero(face[:, X])[0]
        if not len(ys) or rng.random() < 0.45: continue
        yb, L = ys.max() + 1, int(rng.integers(2, 10))
        for j in range(L):
            if yb + j < F.AH: F.G[yb + j, X] = hexc("#e8f6ff" if j < L - 2 else "#a8d0ee")


# =============================== SANTUARIO: HO-OH ===============================
# (el boceto) con las piezas de la torre de Vitro (V-Torres, la de las campanas): el suelo de tablas, el pasillo de esterilla clara entre
# dos filas de tres postes con su remate, braseros encendidos y, al fondo, el altar de piedra con su escalinata y, detras de
# Ho-Oh, el remate dorado de la torre; hojas de otono por el suelo
ALTAR, STAIRS = rect(12, 6, 20, 7), rect(15, 8, 17, 10)
COLUMNS = [(x, y) for x in (12, 20) for y in (11, 14, 17)]           # (tres postes a cada lado del pasillo: el autor; separados, que no se junten)
BRAZIERS = [(13, 9), (19, 9), (13, 19), (19, 19)]
GOLD, GOLD_L = "#c8a048", "#f0d880"
TORRE = "V-Torres.PNG"                                                # (sus piezas, en px de arte: las tablas (4x4), la piedra (2x2), la esterilla
WOOD, STONE_T, MAT = (0, 272, 64, 64), (32, 624, 32, 32), (64, 640, 64, 48)   #   (4x3), el poste con su remate y el remate de la torre)
POST, PAGODA = (99, 394, 10, 44), (66, 1792, 46, 160)


def tiled_px(F, m, im, ox=0, oy=0):                                  # el dibujo im repetido por la mascara m (px), desde ox, oy
    t = np.asarray(im.convert("RGB")); th, tw = t.shape[:2]
    big = np.tile(t, (F.AH // th + 2, F.AW // tw + 2, 1)); big = np.roll(np.roll(big, oy, 0), ox, 1)[:F.AH, :F.AW]
    F.G[m] = big[m]


def brazier(F, x, y, glow_ok):                                        # un brasero de bronce en su tripode, con la llama y su luz en el suelo
    cx, yb = x * A + 8, (y + 1) * A - 2
    halo(F, cx, yb - 4, 40, 26, "#ffb050", 0.32, glow_ok)
    F.shadow(cx - 6, yb - 2, cx + 9, 4)
    for lx in (cx - 5, cx, cx + 4): F.R(lx, yb - 7, lx + 1, yb, "#4a3420")
    F.R(cx - 7, yb - 12, cx + 7, yb - 7, "#7a5630"); F.R(cx - 6, yb - 8, cx + 6, yb - 7, "#5a3e22")
    F.R(cx - 7, yb - 13, cx + 7, yb - 11, GOLD); F.R(cx - 7, yb - 13, cx + 7, yb - 12, GOLD_L)
    for pts, c in (([(-6, -13), (-4, -22), (-1, -17), (1, -27), (3, -18), (5, -23), (6, -13)], "#c8401a"),
                   ([(-4, -13), (-2, -19), (0, -16), (1, -23), (3, -16), (4, -13)], "#f08a2a"),
                   ([(-2, -13), (0, -17), (1, -20), (2, -14)], "#ffd860")):
        F.d.polygon([(cx + a, yb + b) for a, b in pts], fill=F.C(c))
    F.pri[(x, y - 1)] = max(F.pri.get((x, y - 1), 0), 1); F.blocked.add((x, y))


def santuario(F, v, glow_ok, yy, xx):
    rng = np.random.default_rng(23)
    fl = floor_px(F, v, glow_ok)
    tiled_px(F, fl, vitro(TORRE, *WOOD))                               # el suelo de tablas de la torre
    tiled_px(F, pmask(F, rect(14, 11, 18, Y1)) & fl, vitro(TORRE, *MAT).crop((0, 16, 64, 48)), 14 * A, 11 * A)   # el pasillo: la esterilla
    for gx in (14 * A, 19 * A - 2):                                    #   (su franja de en medio) con su cenefa de oro
        F.G[11 * A:(Y1 + 1) * A, gx:gx + 2] = hexc(GOLD); F.G[11 * A:(Y1 + 1) * A, gx:gx + 1] = hexc(GOLD_L)
    ax0, ax1, ay0, ay1 = 12 * A, 21 * A, 6 * A - 4, 8 * A             # el altar: la piedra de la torre, con su borde de oro; el frente,
    am = np.zeros_like(fl); am[ay0:ay1, ax0:ax1] = True                #   sillares en sombra con la banda de oro; la escalinata en medio
    tiled_px(F, am, vitro(TORRE, *STONE_T))
    F.G[ay0:ay0 + 2, ax0:ax1] = hexc(GOLD_L); F.G[ay1 - 2:ay1, ax0:ax1] = hexc(GOLD)
    F.G[ay0:ay1, ax0:ax0 + 2] = hexc("#8a6a2a"); F.G[ay0:ay1, ax1 - 2:ax1] = hexc("#8a6a2a")
    fy0, fy1 = 8 * A, 9 * A
    for X in range(ax0, ax1, 16):
        F.R(X, fy0, X + 16, fy1, "#6a604e"); F.R(X, fy0 + 9, X + 16, fy1, "#544a3c"); F.R(X + 15, fy0, X + 16, fy1, "#3e362c")
    F.R(ax0, fy0, ax1, fy0 + 2, GOLD); F.shadow(ax0, fy1, ax1, 6)
    F.blocked |= rect(12, 8, 20, 8) - STAIRS
    sx0, sx1 = 15 * A, 18 * A
    for Y in range(fy0 - 2, 11 * A - 2, 6):
        F.R(sx0, Y, sx1, Y + 4, "#c2b8a2"); F.R(sx0, Y + 4, sx1, Y + 6, "#7a705e")
    for X, c in ((sx0 - 3, "#9a907c"), (sx1, "#5e564a")):
        F.R(X, fy0 - 2, X + 3, 11 * A - 2, c); F.R(X, fy0 - 3, X + 3, fy0 - 1, GOLD_L)
    F.stairs |= STAIRS
    pg = np.asarray(vitro(TORRE, *PAGODA)).copy()                      # el remate dorado de la torre, detras de Ho-Oh (sin prioridad: Ho-Oh,
    salmon = (pg[..., 0] > 210) & (pg[..., 1] < 120) & (pg[..., 2] < 110)   #   delante), entero: sin el relleno de la hoja ni las piezas de al lado
    lab_, _ = ndimage.label((pg[..., 3] > 0) & ~salmon); keep = lab_ == np.bincount(lab_[lab_ > 0]).argmax()
    pg[~keep, 3] = 0; pg = Image.fromarray(pg)
    mx = int(np.nonzero(np.asarray(pg)[..., 3].any(0))[0].mean())      # (centrado en la sala, por su eje)
    F.obj.alpha_composite(pg, (LEGEND[0] * A + 8 - mx, (LEGEND[1] + 1) * A - pg.height))
    F.blocked |= {(LEGEND[0] - 1, LEGEND[1]), (LEGEND[0] + 1, LEGEND[1])} | rect(LEGEND[0] - 1, Y0, LEGEND[0] + 1, LEGEND[1] - 1)
    for x, y in BRAZIERS: brazier(F, x, y, glow_ok)
    post = vitro(TORRE, *POST)
    pa = np.asarray(post); post = Image.fromarray(np.concatenate([pa[:16], pa[24:]]))   # (algo mas bajos: que entre uno y otro se vea el suelo)
    for x, y in sorted(COLUMNS, key=lambda c: c[1]): put_sprite(F, post, x, y, 1)   # los postes con su remate
    for _ in range(70):                                                # hojas de otono: rojas, naranjas y doradas
        x, y = int(rng.integers(X0 * A, (X1 + 1) * A - 3)), int(rng.integers(9 * A, (Y1 + 1) * A - 2))
        if not fl[y, x]: continue
        c = hexc(("#b8402a", "#d8742e", "#e0a840", "#9a3a22")[rng.integers(0, 4)])
        F.G[y, x:x + 2] = c; F.G[y + 1, x + 1:x + 3] = np.array(c) * 0.75
    S = 2 * A                                                           # (el humo de los braseros: MGVents, en px de pantalla)
    F.vents = [[x * S + S // 2, y * S - 14, 4, 3, [96, 88, 84]] for x, y in BRAZIERS]


# =============================== LAVA: MOLTRES ===============================
# (el boceto) con las piezas de los tuneles de lava: el suelo volcanico de la hoja de cueva de Anil; arriba, el lago de su lava (el
# autotile "Lava isla", con su borde de roca) con el islote de Moltres y su paso, de suelo; el rio sale del lago por la derecha, cruza la
# sala bajo el puente de madera (orilla.bridge, como en los tuneles) y cae al vacio por la izquierda (su cascada de lava); en las esquinas,
# las rocas volcanicas y la obsidiana de los tuneles, y fumarolas. Las ascuas suben de la lava (MGHeat, calor_horno.rb)
ISLET, CAUSEWAY, BRIDGE = {(16, 7), (15, 8), (16, 8), (17, 8)}, rect(16, 9, 16, 10), rect(15, 12, 17, 15)   # (el islote, con la lava por arriba)
LAKE = rect(11, 6, 21, 10) - {(11, 6), (11, 10), (12, 10)} - ISLET - CAUSEWAY
RIVER = rect(20, 11, 21, 12) | rect(X0 - 1, 13, 21, 14)            # (sale del lago: su brazo, una casilla a la izquierda, el autor)
LAVAFALL = {(X0 - 1, y) for y in range(15, H)}                        # (por donde cae al vacio: la lava sigue por debajo de la cascada)
OPEN_LEFT = sorted([(X0 - 2, y) for y in range(13, H)] + [(X0 - 1, 12)])   # (a la izquierda del rio y de su caida, y encima de su punta, sin el
#                                                                     borde de roca de la lava;
#                                                                     no hay pared y se ve que cae: el autor; autotile_same de blocks_map.rb)
CURVE = (X0 - 1, 13)                                                  # (y ahi, donde la lava se asoma al vacio, la esquina en curva: el autor)
VOL = 302 * 8                                                         # (la variante volcanica de la hoja de cueva de Anil)
OBS = [(12, 9, 18), (24, 18, 34), (40, 34, 58), (72, 66, 102), (150, 146, 186)]   # (la obsidiana de los tuneles)


def lava_fall():                                                      # la cascada de lava de los tuneles, en los colores de su lava (por su luz) y
    a = np.asarray(Image.open(OUT + "Cascada de lava.png").convert("RGBA")).astype(float)   #   algo transparente: se ve la lava de debajo
    lv = np.asarray(Image.open(OUT + "Lava isla.png").convert("RGBA")).astype(float)        #   (la misma, que sigue sin borde): una sola lava
    hot = lv[(lv[..., 3] > 0) & (lv[..., 0] > lv[..., 1] + 40)][:, :3]
    hot = hot[np.argsort(hot @ [0.3, 0.59, 0.11])]; ramp_ = hot[np.linspace(0, len(hot) - 1, 6).astype(int)]
    vis = a[..., 3] > 0; L = a[..., :3] @ [0.3, 0.59, 0.11]; lo, hi = np.percentile(L[vis], 2), np.percentile(L[vis], 99)
    q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(ramp_) - 1); i = np.minimum(q.astype(int), len(ramp_) - 2); f = (q - i)[..., None]
    a[..., :3] = ramp_[i] * (1 - f) + ramp_[i + 1] * f; a[..., 3] *= 0.7
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(OUT + "Cascada de lava guarida.png")
    return "Cascada de lava guarida"


def lava(F, v, glow_ok, yy, xx):
    from orilla import bridge
    from nieve import fumarole
    fl = floor_px(F, v, glow_ok)
    g = Image.fromarray(F.G).convert("RGBA")                            # el suelo volcanico de Anil
    for x in range(X0 - 1, X1 + 2):
        for y in range(Y0 - 1, Y1 + 2): g.alpha_composite(Image.fromarray(bw_cave.desat(bw_cave.piece(bw_cave.FLOOR[y % 3][x % 3] + VOL))), (x * A, y * A))
    F.G[fl] = np.asarray(g.convert("RGB"))[fl]
    lava_c = LAKE | RIVER | LAVAFALL
    halo_m = ndimage.gaussian_filter(pmask(F, lava_c).astype(float), 10) * 0.55   # (su luz en el suelo de alrededor)
    g_ = (halo_m * glow_ok)[..., None]
    F.G[:] = (F.G * (1 - g_) + np.array(hexc(v["glow"])) * g_).astype(np.uint8)
    F.autos.update({c: ("Lava isla", (15, 0, 0)) for c in lava_c})    # (el autotile de los tuneles: tools/blocks/tuneles_blocks.py)
    F.blocked |= lava_c
    bridge(F.R, 15 * A, 18 * A, 12 * A - 4, 16 * A + 4)
    F.blocked -= BRIDGE
    fall = lava_fall()
    F.autos_top = {c: (fall, (15, 0, 0)) for c in LAVAFALL}            # (al vacio: encima de la lava, que sigue sin borde, como en los tuneles)
    F.same = {"Lava isla": OPEN_LEFT}
    cx, cy = (CURVE[0] + 1) * A, (CURVE[1] + 1) * A                   # (la esquina de arriba a la izquierda de la punta, redondeada: encima de la
    corner = (np.hypot(xx - cx, yy - cy) > A) & (xx >= CURVE[0] * A) & (xx < cx) & (yy >= CURVE[1] * A) & (yy < cy)   #   lava, el cielo de detras)
    over = np.zeros((F.AH, F.AW, 4), np.uint8); over[corner, :3] = F.G[corner]; over[corner, 3] = 255
    F.obj.alpha_composite(Image.fromarray(over))
    F.preview_under = [lay(F, "Lava isla", lava_c, OPEN_LEFT), lay(F, fall, LAVAFALL)]
    cut = lambda x, y, w, h: Image.fromarray(bw_cave.desat(np.asarray(Image.open(bw_cave.SHEET).convert("RGBA"))[::2, ::2][y:y + h, x:x + w]))
    boulder, pebble = cut(6 * A, (302 + 16) * A, 2 * A, 3 * A), cut(5 * A, (302 + 17) * A, A, 2 * A)   # (las rocas volcanicas de los tuneles)
    crys = bw_cave.crystals(OBS)
    for im, x, y, w in ((boulder, X0, 8, 2), (boulder, 23, 8, 2), (pebble, 22, 6, 1), (crys["grande"], X0, Y1, 2), (crys["mediano"], X1, 19, 1),
                        (crys["pequeno"], 23, Y1, 1), (pebble, X1, Y1, 1)):
        put_sprite(F, im, x, y, w)
    F.blocked |= rect(X0, 6, 9, 8) | rect(23, 6, X1, 8) | {(X0, 19), (X1, 18)}
    for x, y in v["fumaroles"]: fumarole(F, x, y)
    S = 2 * A
    F.vents = [[x * S + S // 2, y * S + 20, 8, 6, v["vapor"]] for x, y in v["fumaroles"]]


DECO = {"cristales": crystals, "hielo": hielo, "santuario": santuario, "agua": pool, "natural": wilds, "lava": lava}


def build(name, v):
    F = Floor(W, H); G = F.G; yy, xx = np.mgrid[0:F.AH, 0:F.AW]
    rng = np.random.default_rng(11)
    G[:] = hexc("#070a1c")                                             # el vacio: azul muy oscuro, con estrellas sueltas (o su cielo: SKY)
    if v.get("sky"): SKY[v["sky"]](G, yy, xx, rng)
    else:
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
    leg = v.get("legend", LEGEND)                                       # (el legendario: el de cada sala, si lo tiene)
    walk = {(x, y) for x in range(X0, X0 + RW) for y in range(Y0, Y0 + RH)} - F.blocked - {leg}
    F.blocked |= {(x, y) for x in range(W) for y in range(H)} - walk - {leg}
    seen, todo = set(), [ARRIVE]                                        # (se llega a todo: al legendario y a la grieta de vuelta)
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    assert (leg[0], leg[1] + 1) in seen and walk <= seen, f"hay casillas sueltas: {sorted(walk - seen)}"
    assert all(X0 >= 8 and X0 + RW <= W - 8 for _ in [0]) and Y0 >= 6 and Y0 + RH <= H - 6, "lo que se pisa llega al margen"
    n = F.save(f"guarida_{name}", f"Lair {name.capitalize()}", walk)
    if getattr(F, "join", None) or getattr(F, "same", None):            # (la poza, sin borde bajo la cascada; el rio de lava, sin el de su
        j = json.load(open(OUT + f"guarida_{name}_blocks.json"))        #   izquierda: blocks_map.rb)
        if getattr(F, "join", None): j["autotile_join"] = F.join
        if getattr(F, "same", None): j["autotile_same"] = F.same
        json.dump(j, open(OUT + f"guarida_{name}_blocks.json", "w"))
    json.dump({"legend": leg, "arrive": ARRIVE, "vents": getattr(F, "vents", [])}, open(OUT + f"guarida_{name}_points.json", "w"))
    g = Image.fromarray(F.G).convert("RGBA")
    for im in getattr(F, "preview_under", []): g.alpha_composite(im.resize((F.AW, F.AH), Image.NEAREST) if im.size != (F.AW, F.AH) else im)
    for (x, y), t in F.grass.items(): g.alpha_composite(Image.fromarray(t), (x * A, y * A))   # (la hierba alta)
    for layer in (F.obj, F.up, F.air, F.front): g.alpha_composite(layer)
    g.resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(f"work/capturas/guarida_{name}.png")
    print(f"guarida_{name}: {n} baldosas; {len(walk)} casillas transitables")


for name in (sys.argv[1:] or ROOMS):
    build(name, ROOMS[name])
