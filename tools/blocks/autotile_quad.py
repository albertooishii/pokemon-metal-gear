#!/usr/bin/env python3
"""El estanque de la hoja de cueva de ThatsSoWitty por cuartos (como los autotiles de RPG Maker), de agua o helado: el lago helado de la
Cueva (Pool.FROZEN). Cada casilla se compone segun sus vecinos a partir de la muestra en cruz de la hoja, asi sale cualquier forma.
Uso: from autotile_quad import Pool; img = Pool(hoja, 0, 1410, **Pool.FROZEN).render(mask)  (mask: bool por casilla; px de arte)"""
import numpy as np
from PIL import Image

T, Q = 16, 8                                                                  # casilla y cuarto, en px de arte

KEY = [(255, 242, 0), (0, 183, 239)]                                           # (el fondo de cuadros de la hoja de ThatsSoWitty: transparente)

def _tile(sheet, x, y, w=T, h=T, s=1):
    a = np.asarray(sheet.crop((x, y, x + w * s, y + h * s)).resize((w, h), Image.NEAREST).convert("RGBA")).copy()
    for k in KEY: a[(a[..., 0] == k[0]) & (a[..., 1] == k[1]) & (a[..., 2] == k[2])] = 0
    return Image.fromarray(a)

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

if __name__ == "__main__":                                                    # comprobacion: la muestra en cruz de la hoja sale igual
    sh = Image.open("referencias/cuevas_thatssowitty/public_cave_tileset_by_thatssowitty.png").convert("RGB")
    water = Pool(sh, 0, 1410)
    pool = [".~~~~.", ".~~~~.", "~~~~~~", "~~~~~~", ".~~~~."]
    pm = np.array([[c == "~" for c in r] for r in pool])
    got, ref = np.asarray(water.render(pm.tolist())), np.asarray(_tile(sh, 0, 1410, 96, 80))
    assert ((got == ref).all(2) | ~pm.repeat(T, 0).repeat(T, 1)).all(), "el estanque no casa con la muestra"
    print("estanque bien")
