#!/usr/bin/env python3
"""Paredes por cuartos, como los autotiles de RPG Maker: cada casilla de pared se compone de 4 cuartos (8x8 px de arte) elegidos
segun sus vecinos (pared o no), a partir de un bloque de 3x3 casillas (esquinas exteriores, bordes, centro) y de las esquinas
interiores. Asi toda esquina, exterior o interior, sale rematada, en cualquier forma de mapa.
Uso: from autotile_quad import QuadSet; qs = QuadSet(hoja, x, y, inner_top=(x, y), inner_bot=(x, y)); img = qs.render(mask)
  mask: matriz de bool (True = pared), en casillas; devuelve una imagen RGBA de mask.w*16 x mask.h*16 px de arte."""
import numpy as np
from PIL import Image

T, Q = 16, 8                                                                  # casilla y cuarto, en px de arte

KEY = [(255, 242, 0), (0, 183, 239)]                                           # (el fondo de cuadros de la hoja de ThatsSoWitty: transparente)

def _tile(sheet, x, y, w=T, h=T, s=1):
    a = np.asarray(sheet.crop((x, y, x + w * s, y + h * s)).resize((w, h), Image.NEAREST).convert("RGBA")).copy()
    for k in KEY: a[(a[..., 0] == k[0]) & (a[..., 1] == k[1]) & (a[..., 2] == k[2])] = 0
    return Image.fromarray(a)

class QuadSet:

    def __init__(self, sheet, x, y, inner_top=None, inner_bot=None, scale=1):
        """sheet: imagen de la hoja; (x, y): esquina del bloque 3x3 en px de la hoja; inner_top/inner_bot: la fila de 3 casillas con las
        esquinas interiores (la de arriba: las que dan al suelo de arriba; la de abajo: las del suelo de abajo); scale: px de hoja por px de arte"""
        s = scale
        tile = lambda tx, ty: _tile(sheet, tx, ty, s=s)
        self.b = [[tile(x + c * T * s, y + r * T * s) for c in range(3)] for r in range(3)]    # b[fila][col]
        self.it = [tile(inner_top[0] + c * T * s, inner_top[1]) for c in (0, 2)] if inner_top else None
        self.ib = [tile(inner_bot[0] + c * T * s, inner_bot[1]) for c in (0, 2)] if inner_bot else None

    def patch(self):
        """el bloque como parche de suelo (arena, tierra): autotile por cuartos con las mismas piezas"""
        b = self.b
        return RMXPAuto.from_tiles(b[0][0], b[0][2], b[2][0], b[2][2], b[0][1], b[2][1], b[1][0], b[1][2], b[1][1],
                                   self.ib[1], self.ib[0], self.it[1], self.it[0])

    def quad(self, img, qx, qy): return img.crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q))

    def cell(self, n, s, w, e, nw, ne, sw, se):
        """los 4 cuartos de una casilla de pared; n, s, w, e, nw...: si el vecino es pared. La casilla que da al suelo de abajo usa la
        fila de abajo del bloque entera (la cara); la que da al de arriba, la de arriba (el borde redondeado). Las esquinas interiores
        (todo pared alrededor menos una diagonal) son casillas enteras de la hoja: la fila de encima del bloque para el suelo de abajo
        (izq: suelo abajo a la derecha) y la de debajo para el de arriba"""
        inner = {"se": self.it[0], "sw": self.it[1], "ne": self.ib[0], "nw": self.ib[1]} if self.it and self.ib else {}
        out = Image.new("RGBA", (T, T))
        open_d = [k for k, v in (("nw", nw), ("ne", ne), ("sw", sw), ("se", se)) if not v]
        if n and s and w and e and len(open_d) == 1 and inner:
            out.alpha_composite(inner[open_d[0]]); return out
        for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            dk = ("n" if qy == 0 else "s") + ("w" if qx == 0 else "e")
            row = 2 if not s else 0 if not n else 1
            col = (0 if not w else 2 if not e else 1) if (w or e) else (0 if qx == 0 else 2)  # (tile de borde entero; en un paso de 1, por cuartos)
            src = inner[dk] if row == 1 and col == 1 and dk in open_d and inner else self.b[row][col]   # (varias diagonales: por cuartos)
            out.alpha_composite(self.quad(src, qx, qy), (qx * Q, qy * Q))
        return out

    def render(self, mask, rings=1):
        """rings: grueso de la pared en anillos (2: paredes de dos de alto, como las de Pokemon). Cada anillo es la pared de la hoja alrededor
        del suelo ensanchado una casilla mas (en las 8 direcciones), uno dentro de otro: la cara y los costados salen de dos, con las esquinas
        de la hoja anidadas en diagonal; el canto de arriba, de uno (los costados de dentro llegan hasta el)"""
        if rings > 1:
            h, w = len(mask), len(mask[0])
            img = self.render(mask, rings - 1)
            inner = [[not mask[y][x] or not all(mask[yy][xx] for yy in range(max(0, y - 1), min(h, y + 2)) for xx in range(max(0, x - 1), min(w, x + 2)))
                      for x in range(w)] for y in range(h)]                       # (el suelo y su anillo de al lado)
            fl = lambda x, y: 0 <= x < w and 0 <= y < h and not mask[y][x]
            rim = lambda x, y: mask[y][x] and y > 0 and (fl(x, y - 1) or any(fl(x + d, y - 1) and not fl(x + d, y) for d in (-1, 1)))
            wall2 = [[not inner[y][x] or rim(x, y) for x in range(w)] for y in range(h)]   # (el canto de arriba no lleva borde detras: el
            out = self.render(wall2)                                              #  anillo de dentro solo rodea costados y cara, y sus
            #                                                                        columnas llegan hasta el canto)
            for y in range(h):
                for x in range(w):
                    if inner[y][x] and mask[y][x]: out.paste(img.crop((x * T, y * T, x * T + T, y * T + T)), (x * T, y * T))
            for y in range(1, h):                                                 # (la columna de dentro sube tambien a la fila del canto y
                for x in range(1, w - 1):                                          #  remata con la esquina del canto de la hoja, sobre la tapa)
                    if mask[y][x] and not inner[y][x] and rim(x, y - 1) and inner[y - 1][x] and \
                       any(inner[y][x + d] and mask[y][x + d] and not rim(x + d, y) for d in (-1, 1)):
                        d = -1 if inner[y][x - 1] and mask[y][x - 1] and not rim(x - 1, y) else 1
                        t = self.b[1][1].copy(); t.alpha_composite(self.b[0][0 if d == -1 else 2])
                        out.paste(t, (x * T, (y - 1) * T))
            return out
        h, w = len(mask), len(mask[0])
        m = lambda x, y: mask[y][x] if 0 <= x < w and 0 <= y < h else True              # (fuera del mapa: pared)
        img = Image.new("RGBA", (w * T, h * T))
        for y in range(h):
            for x in range(w):
                if not mask[y][x]: continue
                if not any(m(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue   # (sueltas: rocas enteras de la hoja, aparte)
                img.alpha_composite(self.cell(m(x, y - 1), m(x, y + 1), m(x - 1, y), m(x + 1, y),
                                              m(x - 1, y - 1), m(x + 1, y - 1), m(x - 1, y + 1), m(x + 1, y + 1)), (x * T, y * T))
        return img

class RMXPAuto:
    """un autotile de RPG Maker XP (hoja de 3x4 casillas; las del kit, a 32 px: se pasan a px de arte), compuesto por cuartos"""
    def __init__(self, path, scale=2, frame=0):
        im = path if isinstance(path, Image.Image) else Image.open(path).convert("RGBA")
        self.im = im.crop((frame * 96, 0, frame * 96 + 96, 128)).resize((96 // scale, 128 // scale), Image.NEAREST)

    @classmethod
    def from_tiles(cls, tl, tr, bl, br, top, bot, left, right, center, nw, ne, sw, se):
        """el autotile a partir de casillas sueltas de una hoja (las 4 esquinas exteriores, los 4 bordes, el centro y las 4 esquinas
        interiores, nombradas por el lado donde queda lo de fuera): se monta la hoja de RPG Maker con sus cuartos"""
        im = Image.new("RGBA", (6 * Q, 8 * Q))
        put = lambda t, qx, qy, dx, dy: im.alpha_composite(t.crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q)), (dx * Q, dy * Q))
        for qx in (0, 1):
            for qy in (0, 1):
                put(center, qx, qy, 2 + qx, 4 + qy)
                put({(0, 0): nw, (1, 0): ne, (0, 1): sw, (1, 1): se}[qx, qy], qx, qy, 4 + qx, qy)
                put(left if qx == 0 else right, qx, qy, 0 if qx == 0 else 5, 4 + qy)
                put(top if qy == 0 else bot, qx, qy, 2 + qx, 2 if qy == 0 else 7)
                put({(0, 0): tl, (1, 0): tr, (0, 1): bl, (1, 1): br}[qx, qy], qx, qy, 0 if qx == 0 else 5, 2 if qy == 0 else 7)
        return cls(im, scale=1)

    def q(self, qx, qy): return self.im.crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q))

    def cell(self, n, s, w, e, nw, ne, sw, se):
        out = Image.new("RGBA", (T, T))
        for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            vert = n if qy == 0 else s; horz = w if qx == 0 else e
            diag = (nw if qx == 0 else ne) if qy == 0 else (sw if qx == 0 else se)
            if vert and horz and diag: src = (2 + qx, 4 + qy)                         # centro
            elif vert and horz: src = (4 + qx, qy)                                    # esquina interior
            elif vert: src = (0 if qx == 0 else 5, 4 + qy)                            # costado
            elif horz: src = (2 + qx, 2 if qy == 0 else 7)                            # borde de arriba o de abajo
            else: src = (0 if qx == 0 else 5, 2 if qy == 0 else 7)                    # esquina exterior
            out.alpha_composite(self.q(*src), (qx * Q, qy * Q))
        return out

    def render(self, mask):
        h, w = len(mask), len(mask[0])
        m = lambda x, y: mask[y][x] if 0 <= x < w and 0 <= y < h else True
        img = Image.new("RGBA", (w * T, h * T))
        for y in range(h):
            for x in range(w):
                if mask[y][x]: img.alpha_composite(self.cell(m(x, y - 1), m(x, y + 1), m(x - 1, y), m(x + 1, y), m(x - 1, y - 1),
                                                              m(x + 1, y - 1), m(x - 1, y + 1), m(x + 1, y + 1)), (x * T, y * T))
        return img

class Pool:
    """el estanque de la hoja (muestra en cruz de 6x5 casillas): borde de tierra con espuma y la orilla de arriba de dos filas (el borde
    y su sombra en el agua), como en B/N; se compone por casillas y cuartos segun los vecinos.
    ponytail: solo trae piezas para ensanches de una casilla por lado (como la muestra); uno mas ancho no casa: hacer la forma asi"""
    ICE = [(69, 151, 229), (100, 167, 234), (125, 182, 238), (109, 203, 247), (168, 229, 247), (203, 247, 247), (225, 251, 251)]  # (el hielo de la hoja)

    FROST_ROCK = [(54, 62, 70), (74, 84, 94), (96, 108, 118), (120, 134, 146), (150, 170, 186), (186, 208, 222)]  # (orilla de roca escarchada)
    FROZEN = dict(frozen=(2, 6), rim=FROST_ROCK)                                   # (el lago helado aprobado: hielo B, orilla A)

    def __init__(self, sheet, x, y, frozen=None, rim=None):
        """frozen: (desde, hasta) del tramo de la paleta de hielo de la hoja al que se pasa el agua (lago helado); None: agua.
        rim: paleta (de oscuro a claro) a la que se pasa la orilla de tierra; None: tierra"""
        self.frozen, self.rim = frozen, rim
        self.t = lambda c, r: self.freeze(_tile(sheet, x + c * T, y + r * T))

    def freeze(self, im):
        if not self.frozen and not self.rim: return im
        a = np.asarray(im).copy()
        lum = a[..., :3].astype(int) @ [3, 6, 1] / 10
        if self.rim:
            dirt = (a[..., 3] > 0) & (a[..., 0].astype(int) > a[..., 2].astype(int) + 10)
            k = np.clip(((lum - 55) / (135 - 55) * (len(self.rim) - 1)).round().astype(int), 0, len(self.rim) - 1)
            a[dirt, :3] = np.array(self.rim)[k[dirt]]
            foam = (a[..., 3] > 0) & ~dirt & (np.abs(a[..., 0].astype(int) - a[..., 2].astype(int)) < 16) & (lum > 120)
            a[foam, :3] = self.ICE[-1]                                                  # (la espuma: el canto del hielo, claro)
        if not self.frozen: return Image.fromarray(a)
        wat = (a[..., 3] > 0) & (a[..., 2].astype(int) > a[..., 0].astype(int) + 25) & (a[..., 0] < 120)   # (el agua; la espuma, no)
        lo, hi = self.frozen
        idx = np.clip(((lum - 55) / (125 - 55) * (hi - lo) + lo).round().astype(int), lo, hi)       # (oscuro del agua -> hielo de la sombra)
        a[wat, :3] = np.array(self.ICE)[idx[wat]]
        return Image.fromarray(a)

    def cell(self, n, nn, s, w, e, nw, ne, sw, se, alt):
        t, out = self.t, Image.new("RGBA", (T, T))
        if n and s and w and e and [nw, ne, sw, se].count(False) == 1:                  # esquinas interiores, enteras
            return t(*{0: (1, 2), 1: (4, 2), 2: (1, 3), 3: (4, 3)}[[nw, ne, sw, se].index(False)])
        d = 0 if not n else 1 if not nn else 2                                          # (filas desde la orilla de arriba)
        for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            k = (qx if not (w or e) else 0 if not w else 1 if not e else None)            # (la orilla de que lado: en las casillas de
            L = k == 0                                                                    #   orilla, los dos cuartos son de su pieza)
            if d == 0 and (nw if qx == 0 else ne) and k is None: src, q = (5, 2) if qx == 0 else (0, 2), (qx, qy)   # (sigue la curva de
            elif d == 0 and (w and nw and not e or e and ne and not w): src, q = (5, 2) if w else (0, 2), (qx, qy)  #   una esquina interior)
            elif d == 0: src, q = ((1, 0) if L else (4, 0)) if k is not None else (2 + alt, 0), (qx, qy)
            elif d == 1 and k is not None and not s: src, q = (0, 3) if L else (5, 3), (qx, qy)
            elif not s and k is not None and not (nw if L else ne) and qy == 0: src, q = (0, 3) if L else (5, 3), (qx, 0)  # (esquina de abajo sin
            elif not s: src, q = ((1, 4) if L else (4, 4)) if k is not None else (2 + alt, 4), (qx, qy)                     #   ensanche encima)
            elif d == 1: src, q = ((1, 1) if L else (4, 1)) if k is not None else (2 + alt, 1), (qx, qy)
            elif k is not None: src, q = (0, 3) if L else (5, 3), (qx, 0)                 # (orilla de un lado: la del ensanche, sin su borde)
            else: src, q = (2 + alt, 2 + qy % 2), (qx, qy)                             # (alt: la de al lado de una esquina interior casa con ella)
            out.alpha_composite(t(*src).crop((q[0] * Q, q[1] * Q, q[0] * Q + Q, q[1] * Q + Q)), (qx * Q, qy * Q))
        return out

    def render(self, mask):
        h, w = len(mask), len(mask[0])
        m = lambda x, y: mask[y][x] if 0 <= x < w and 0 <= y < h else False
        img = Image.new("RGBA", (w * T, h * T))
        for y in range(h):
            for x in range(w):
                if mask[y][x]: img.alpha_composite(self.cell(m(x, y - 1), m(x, y - 2), m(x, y + 1), m(x - 1, y), m(x + 1, y), m(x - 1, y - 1),
                                                              m(x + 1, y - 1), m(x - 1, y + 1), m(x + 1, y + 1),
                                                              self.alt(m, x, y)), (x * T, y * T))
        return img

    @staticmethod
    def alt(m, x, y):
        """la columna de la muestra (2 o 3): junto a una esquina interior, la que la toca en la muestra; si no, alternas"""
        if m(x, y - 1) and m(x + 1, y) and not m(x + 1, y - 1): return 1
        if m(x, y - 1) and m(x - 1, y) and not m(x - 1, y - 1): return 0
        return x % 2

if __name__ == "__main__":                                                    # el ejemplo: sala con lago, hielo, parches de suelo y rocas sueltas
    sh = Image.open("referencias/cuevas_thatssowitty/public_cave_tileset_by_thatssowitty.png").convert("RGB")
    piece = lambda x, y: _tile(sh, x, y)
    shape = ["######################",
             "#...~~~~.............#",
             "#...~~~~.......sss...#",
             "#..~~~~~~.....sssss..#",
             "#..~~~~~~.....sssss..#",
             "#...~~~~......sss....#",
             "##..................##",
             "##...iiiiiiii.......##",
             "#....iiiiiiiii......##",
             "#....iiiiiiiii.......#",
             "#.....iiiiiii........#",
             "#..........###.......#",
             "#..........###.......#",
             "######################"]
    H_, W_ = len(shape), len(shape[0])
    lay = lambda ch: [[r[x] == ch for x in range(W_)] for r in shape]
    rock = QuadSet(sh, 0, 352, inner_top=(0, 336), inner_bot=(0, 400))
    sand = QuadSet(sh, 0, 1344, inner_top=(0, 1328), inner_bot=(0, 1392)).patch()
    water = Pool(sh, 0, 1410)                                                     # el estanque de muestra (cuadricula de 16 desde y=1410)
    ice = Pool(sh, 0, 1410, **Pool.FROZEN)
    base = piece(0, 1104)                                                         # el suelo gris verdoso de la hoja
    out = Image.new("RGBA", (W_ * T, H_ * T))
    for y in range(H_):
        for x in range(W_): out.alpha_composite(base, (x * T, y * T))
    out.alpha_composite(sand.render(lay("s")))
    out.alpha_composite(ice.render(lay("i")))
    out.alpha_composite(water.render(lay("~")))
    out.alpha_composite(rock.render(lay("#")))
    for (x, y, px, py) in ((7, 9, 32, 688), (3, 10, 0, 688), (18, 9, 16, 688)):              # rocas sueltas, enteras
        out.alpha_composite(piece(px, py), (x * T, y * T))
    a_ = np.asarray(out).astype(float); g_ = a_[..., :3].mean(2, keepdims=True)
    a_[..., :3] = a_[..., :3] * 0.72 + g_ * 0.28                                  # (los colores apagados de MGS)
    out = Image.fromarray(a_.clip(0, 255).astype(np.uint8))
    pool = [".~~~~.", ".~~~~.", "~~~~~~", "~~~~~~", ".~~~~."]                 # (comprobacion: la muestra en cruz sale igual que en la hoja)
    pm = np.array([[c == "~" for c in r] for r in pool])
    got, ref = np.asarray(water.render(pm.tolist())), np.asarray(_tile(sh, 0, 1410, 96, 80))
    assert ((got == ref).all(2) | ~pm.repeat(T, 0).repeat(T, 1)).all(), "el estanque no casa con la muestra"
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save("work/capturas/autotile_quad_prueba.png"); print("prueba lista")
