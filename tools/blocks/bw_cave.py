#!/usr/bin/env python3
"""Paredes de cueva de Blanco/Negro con la hoja de cueva de Pokemon Anil (Graphics/Tilesets/Cueva1.png: las piezas sacadas de B/N
por DegelAlex, en varios colores), compuestas como en los mapas de Anil (Monte Moon): cada sala es el hueco de un bloque de roca que
se estira, y alrededor, negro.
  - el bloque de roca con hueco (MASS, 8x7 casillas: filas 19-25 de la hoja): por encima del suelo, la pared de 4 filas (la de abajo,
    con el reborde de tierra); a los lados, 3 columnas (la de junto al suelo, con su reborde); por debajo, 1 fila. Por fuera se funde
    con el negro. Las columnas 3-4 y las filas 23-24 (las del hueco) se repiten alternas
  - la isla de roca (ISLE, 6x5: filas 26-30): roca rodeada de suelo, con reborde por todos los lados; sus esquinas, donde la pared
    hace esquina hacia fuera (el suelo la rodea por un lado y por abajo o por arriba)
Reglas, por casilla de roca y segun el suelo en linea recta (abajo hasta 4, arriba 1, a los lados hasta 3) o, si no, en diagonal
(las esquinas del marco). El plano tiene que dejar entre dos suelos al menos 5 filas de roca (1 de abajo + 4 de arriba) y 6 columnas
(3 + 3); si hay mas, en medio, negro. Uso: python3 tools/blocks/bw_cave.py (sala de prueba en work/capturas/bw_cueva_prueba.png)"""
from PIL import Image

SHEET = "referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/Cueva1.png"
_ART = None
def piece(i, A=16):                                                   # la pieza i de la hoja, a sus pixeles de arte (la hoja esta a x2)
    import numpy as np
    global _ART
    if _ART is None: _ART = np.asarray(Image.open(SHEET).convert("RGBA"))[::2, ::2]
    return _ART[i // 8 * A:(i // 8 + 1) * A, i % 8 * A:(i % 8 + 1) * A].copy()
DESAT = 0.28                                                          # (los colores apagados de MGS)
def desat(a):
    a = a.copy(); g_ = a[..., :3].astype(float).mean(2, keepdims=True)
    a[..., :3] = (a[..., :3] * (1 - DESAT) + g_ * DESAT).clip(0, 255); return a
VOID = 19                                                             # (casilla negra)
FLOOR = [[0, 1, 2], [8, 9, 10], [16, 17, 18]]                         # (la tierra: un dibujo de 3x3 que se repite)
MASS = lambda r, c: 152 + (r - 19) * 8 + c                            # (filas 19-25, columnas 0-7)
ISLE = lambda r, c: 208 + (r - 26) * 8 + c                            # (filas 26-30, columnas 0-5)

# una casilla de una mancha (cells) de piezas de 3x3 con esquinas de dentro (B, IN: sus numeros en la hoja), como un autotile: la pieza
# entera, como en Anil; por cuartos, solo donde no hay pieza (el hielo, la nieve y el suelo helado de la Cueva Glaciada)
def _T(i): return Image.fromarray(piece(i))
def blob(cells, B, IN, x, y, A=16):
    Q = A // 2
    on = lambda a, b: (x + a, y + b) in cells
    n, s_, w, e = on(0, -1), on(0, 1), on(-1, 0), on(1, 0)
    if (n or s_) and (w or e):
        row, col = (0 if not n else 2 if not s_ else 1), (0 if not w else 2 if not e else 1)
        miss = [k for k, (a, b) in (("nw", (-1, -1)), ("ne", (1, -1)), ("sw", (-1, 1)), ("se", (1, 1))) if not on(a, b)]
        if (row, col) != (1, 1):
            if all(on(a, b) for a, b in {(0, 0): [(1, 1)], (0, 2): [(-1, 1)], (2, 0): [(1, -1)], (2, 2): [(-1, -1)]}.get((row, col), [])) and \
               not (row == 1 and any(not on(sx, sy) for sx in ((1,) if col == 0 else (-1,)) for sy in (-1, 1))) and \
               not (col == 1 and any(not on(sx, sy) for sy in ((1,) if row == 0 else (-1,)) for sx in (-1, 1))):
                return _T(B[row][col])
        elif not miss: return _T(B[1][1])
        elif len(miss) == 1: return _T(IN[miss[0]])
    out = Image.new("RGBA", (A, A))
    for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        sx, sy = (-1 if qx == 0 else 1), (-1 if qy == 0 else 1)
        v, h, d = on(0, sy), on(sx, 0), on(sx, sy)
        if v and h: src = B[1][1] if d else IN[("n" if sy < 0 else "s") + ("w" if sx < 0 else "e")]
        elif v: src = B[1][0 if sx < 0 else 2]
        elif h: src = B[0 if sy < 0 else 2][1]
        else: src = B[0 if sy < 0 else 2][0 if sx < 0 else 2]
        out.alpha_composite(_T(src).crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q)), (qx * Q, qy * Q))
    return out


def layout(mask):
    """mask[y][x]: True = suelo. Devuelve {(x, y): (fondo, pieza)}: el fondo, suelo (indice de FLOOR) o negro; la pieza encima, o None"""
    H, W = len(mask), len(mask[0])
    fl = lambda x, y: 0 <= x < W and 0 <= y < H and mask[y][x]
    def ray(x, y, dx, dy, n):                                         # (a cuantas casillas en linea recta hay suelo; 0: no hay)
        return next((k for k in range(1, n + 1) if fl(x + dx * k, y + dy * k)), 0)
    def run_start(x, y, same):                                        # (el principio del tramo, para alternar las columnas que se repiten
        while same(x - 1, y): x -= 1                                  #  empezando por la de la izquierda)
        return x
    out = {}
    for y in range(H):
        for x in range(W):
            ground = FLOOR[y % 3][x % 3]
            if fl(x, y): out[(x, y)] = (ground, None); continue
            sb, sa, sl, sr = ray(x, y, 0, 1, 4), ray(x, y, 0, -1, 1), ray(x, y, -1, 0, 3), ray(x, y, 1, 0, 3)
            under, piece = VOID, None
            diag = next(((k, i, j) for k in range(1, 5) for i, j in [(next((i for i in range(1, 4) if fl(x + i, y + k)), 0),
                                                                       next((i for i in range(1, 4) if fl(x - i, y + k)), 0))] if i or j), None)
            if sb and diag and diag[0] < sb and not (sl or sr):       # (la esquina del marco de una sala que esta mas cerca que el suelo de
                k, i, j = diag                                        #  debajo: manda ella, como en Anil)
                piece = MASS(23 - k, 3 - i if i else 4 + j); under = ground if k == 1 else VOID
            elif sb:                                                  # pared de arriba de una sala (el suelo, debajo)
                if sr or sl:                                          #   y suelo al lado: la isla (con reborde en ese lado)
                    piece = ISLE(31 - sb, 6 - sr if sr else sl - 1); under = ground
                else:
                    x0 = run_start(x, y, lambda a, b: ray(a, b, 0, 1, 4) == sb and not ray(a, b, 1, 0, 3) and not ray(a, b, -1, 0, 3))
                    piece = MASS(23 - sb, 3 + (x - x0) % 2); under = ground if sb == 1 else VOID
            elif sa:                                                  # pared de abajo (el suelo, encima)
                if sl or sr:
                    piece = ISLE(26, sl - 1 if sl else 6 - sr); under = ground
                else:
                    x0 = run_start(x, y, lambda a, b: fl(a, b - 1) and not ray(a, b, 0, 1, 4) and not ray(a, b, 1, 0, 3) and not ray(a, b, -1, 0, 3))
                    piece = MASS(25, 3 + (x - x0) % 2)
            elif sr or sl:                                            # a un lado del suelo
                y0 = y
                while not fl(x, y0 - 1) and (ray(x, y0 - 1, 1, 0, 3) == sr and ray(x, y0 - 1, -1, 0, 3) == sl) and not ray(x, y0 - 1, 0, 1, 4): y0 -= 1
                piece = MASS(23 + (y - y0) % 2, 3 - sr if sr else 4 + sl); under = ground if (sr == 1 or sl == 1) else VOID
            else:                                                     # en diagonal: las esquinas del marco
                for k in range(1, 5):                                 #   suelo abajo a un lado (la pared de arriba, en su esquina)
                    i = next((i for i in range(1, 4) if fl(x + i, y + k)), 0)
                    j = next((i for i in range(1, 4) if fl(x - i, y + k)), 0)
                    if i or j:
                        piece = MASS(23 - k, 3 - i if i else 4 + j); under = ground if k == 1 else VOID; break
                else:
                    i = next((i for i in range(1, 4) if fl(x + i, y - 1)), 0)   # suelo arriba a un lado (la de abajo)
                    j = next((i for i in range(1, 4) if fl(x - i, y - 1)), 0)
                    if i or j: piece = MASS(25, 3 - i if i else 4 + j)
            out[(x, y)] = (under, piece)
    # el bloque se funde con el negro por fuera (su columna 0 o 7, su fila 19); si por ese lado hay otra roca que no se funde hacia aqui,
    # la de dentro (la 1 o la 6, la 20): si no, entre las dos queda un hueco negro de bordes rectos (si las dos se funden, la grieta negra
    # entre ellas es la de B/N y se deja)
    def fades(p, side):                                               # (si esa pieza se funde con el negro por ese lado)
        if p is None or not 152 <= p <= 207: return False
        r, c = 19 + (p - 152) // 8, (p - 152) % 8
        return {"l": c == 0, "r": c == 7, "u": r == 19, "d": r == 25}[side]
    orig = {c: p for c, (_, p) in out.items()}
    solid = lambda c, side: orig.get(c) is not None and not fades(orig[c], side)
    for (x, y), (under, p) in list(out.items()):
        if p is None or not 152 <= p <= 207: continue
        r, c = 19 + (p - 152) // 8, (p - 152) % 8
        if c == 0 and solid((x - 1, y), "r"): c = 1
        if c == 7 and solid((x + 1, y), "l"): c = 6
        if r == 19 and solid((x, y - 1), "d"): r = 20
        out[(x, y)] = (under, MASS(r, c))
    return out


def render(mask, sheet=None):
    sh = sheet or Image.open(SHEET).convert("RGBA")
    t = lambda i: sh.crop((i % 8 * 32, i // 8 * 32, i % 8 * 32 + 32, i // 8 * 32 + 32))
    H, W = len(mask), len(mask[0])
    im = Image.new("RGBA", (W * 32, H * 32), (0, 0, 0, 255))
    for (x, y), (under, piece) in layout(mask).items():
        im.alpha_composite(t(under), (x * 32, y * 32))
        if piece is not None: im.alpha_composite(t(piece), (x * 32, y * 32))
    return im


if __name__ == "__main__":                                            # sala de prueba: rectangular, en L, pasillos y salas separadas
    room = ["                                        ",
            "                                        ",
            "                                        ",
            "                                        ",
            "     ..........                         ",
            "     ..........          ......         ",
            "     ..........          ......         ",
            "     ..............................     ",
            "     ..............................     ",
            "     ..........          ......         ",
            "     ..........          ......         ",
            "        ....             ......         ",
            "        ....                            ",
            "        ....                            ",
            "        ....                            ",
            "        ....                            ",
            "        ....                            ",
            "     ..........................         ",
            "     ..........................         ",
            "     ..........................         ",
            "                        ......          ",
            "                        ......          ",
            "                                        ",
            "                                        "]
    mask = [[c == "." for c in r] for r in room]
    lay = layout(mask)
    H, W = len(mask), len(mask[0])
    assert all(lay[(x, y)][1] is not None for y in range(H) for x in range(W)
               if not mask[y][x] and any(0 <= x + a < W and 0 <= y + b < H and mask[y + b][x + a] for a in (-1, 0, 1) for b in (-1, 0, 1))), \
        "casilla de roca junto al suelo sin pieza"
    im = render(mask)
    im.save("work/capturas/bw_cueva_prueba.png"); print("prueba:", im.size)

def crystals(stops, scale=1.0, offset=0.0, A=16):
    """los cristales turquesa de la hoja (el grande de 2x2, el mediano de 1x2 y el pequeno), por su luz, a los colores stops (hex o RGB): la
    obsidiana de los tuneles de lava, el hielo de las laderas... (scale y offset: cuanto de la rampa cogen sus luces)"""
    import numpy as np
    sheet = np.asarray(Image.open(SHEET).convert("RGBA"))[::2, ::2]
    st = np.array([tuple(int(c.lstrip("#")[k:k + 2], 16) for k in (0, 2, 4)) if isinstance(c, str) else c for c in stops], float)
    def one(x, y, w, h):
        a = sheet[y:y + h, x:x + w].astype(float).copy(); L = a[..., :3] @ [0.3, 0.59, 0.11]; vis = a[..., 3] > 0
        lo, hi = np.percentile(L[vis], 3), np.percentile(L[vis], 99)
        q = np.clip((L - lo) / max(1, hi - lo) * scale + offset, 0, 1) * (len(st) - 1); i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]
        a[..., :3] = st[i] * (1 - f) + st[i + 1] * f
        return Image.fromarray(a.astype(np.uint8))
    return {"grande": one(2 * A, 599 * A, 2 * A, 2 * A), "mediano": one(A, 599 * A, A, 2 * A), "pequeno": one(0, 600 * A, A, A)}



def lava_cracks(gi, cm, noise_, pick_rng):
    """la costra de lava enfriada (los tuneles de lava, la guarida de Moltres): en gi (px, RGB o RGBA), dentro de la mascara cm, placas (una
    por cada ~130 px, al azar de pick_rng) con el canto en sombra y el borde de arriba con luz, partidas por grietas en las que aun brilla la
    lava (las mas claras donde noise_ > 0.7). Devuelve la mascara de las grietas"""
    import numpy as np
    AH, AW = cm.shape; yy, xx = np.mgrid[0:AH, 0:AW]
    pys, pxs = np.nonzero(cm); pick = pick_rng.choice(len(pys), max(6, len(pys) // 130), replace=False)
    d1 = np.full((AH, AW), 1e9); d2 = np.full((AH, AW), 1e9)
    for k in pick:
        dd = np.hypot(xx - pxs[k], yy - pys[k]); d2 = np.where(dd < d1, d1, np.minimum(d2, dd)); d1 = np.minimum(d1, dd)
    crack = cm & (d2 - d1 < 1.1)
    edge_ = cm & (d2 - d1 < 2.6) & ~crack
    gi[edge_, :3] = (gi[edge_, :3] * 0.78).astype(np.uint8)
    lit = cm & ~crack & np.roll(crack, 1, 0); gi[lit, :3] = (gi[lit, :3] * 1.3).clip(0, 255).astype(np.uint8)
    gi[crack, :3] = np.array([150, 58, 30]); gi[crack & (noise_ > 0.7), :3] = np.array([222, 128, 56])
    return crack
