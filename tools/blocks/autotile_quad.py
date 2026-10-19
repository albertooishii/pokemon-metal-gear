#!/usr/bin/env python3
"""Paredes por cuartos, como los autotiles de RPG Maker: cada casilla de pared se compone de 4 cuartos (8x8 px de arte) elegidos
segun sus vecinos (pared o no), a partir de un bloque de 3x3 casillas (esquinas exteriores, bordes, centro) y de las esquinas
interiores. Asi toda esquina, exterior o interior, sale rematada, en cualquier forma de mapa.
Uso: from autotile_quad import QuadSet; qs = QuadSet(hoja, x, y, inner_top=(x, y), inner_bot=(x, y)); img = qs.render(mask)
  mask: matriz de bool (True = pared), en casillas; devuelve una imagen RGBA de mask.w*16 x mask.h*16 px de arte."""
import numpy as np
from PIL import Image

T, Q = 16, 8                                                                  # casilla y cuarto, en px de arte

class QuadSet:
    KEY = [(255, 242, 0), (0, 183, 239)]                                       # (el fondo de cuadros de la hoja: transparente)

    def __init__(self, sheet, x, y, inner_top=None, inner_bot=None, scale=1, flip=(False, False)):
        """sheet: imagen de la hoja; (x, y): esquina del bloque 3x3 en px de la hoja; inner_top/inner_bot: la fila de 3 casillas con las
        esquinas interiores (la de arriba: las que dan al suelo de arriba; la de abajo: las del suelo de abajo); scale: px de hoja por px de arte"""
        s = scale
        def tile(tx, ty):
            a = np.asarray(sheet.crop((tx, ty, tx + T * s, ty + T * s)).resize((T, T), Image.NEAREST).convert("RGBA")).copy()
            for k in self.KEY: a[(a[..., 0] == k[0]) & (a[..., 1] == k[1]) & (a[..., 2] == k[2])] = 0
            return Image.fromarray(a)
        self.flip = flip
        self.b = [[tile(x + c * T * s, y + r * T * s) for c in range(3)] for r in range(3)]    # b[fila][col]
        self.it = [tile(inner_top[0] + c * T * s, inner_top[1]) for c in (0, 2)] if inner_top else None
        self.ib = [tile(inner_bot[0] + c * T * s, inner_bot[1]) for c in (0, 2)] if inner_bot else None

    def quad(self, img, qx, qy): return img.crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q))

    def cell(self, n, s, w, e, nw, ne, sw, se):
        """los 4 cuartos de una casilla de pared; n, s, w, e, nw...: si el vecino es pared. La casilla que da al suelo de abajo usa la
        fila de abajo del bloque entera (la cara); la que da al de arriba, la de arriba (el borde redondeado)"""
        out = Image.new("RGBA", (T, T))
        fx, fy = self.flip
        for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            horz = w if qx == 0 else e
            diag = (nw if qx == 0 else ne) if qy == 0 else (sw if qx == 0 else se)
            row = 2 if not s else 0 if not n else 1
            col = (0 if not w else 2 if not e else 1) if (w or e) else (0 if qx == 0 else 2)  # (tile de borde entero; en un paso de 1, por cuartos)
            lo = sw if qx == 0 else se; hi = nw if qx == 0 else ne                            # (el suelo en diagonal, abajo o arriba, de esa mitad)
            if row == 1 and col == 1 and not lo:                                              # rincon con el suelo abajo: la columna de rocas del
                src = self.b[1][2 if qx == 1 else 0]                                          #   lateral sube hasta el rincon (la cara queda detras)
            elif row == 1 and col == 1 and not hi and qy == 0:                                # rincon con el suelo arriba: su borde redondeado
                src = self.b[0][1]
            else:
                src = self.b[row][col]
            out.alpha_composite(self.quad(src, qx, qy), (qx * Q, qy * Q))
        return out

    def render(self, mask):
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
        im = Image.open(path).convert("RGBA")
        self.im = im.crop((frame * 96, 0, frame * 96 + 96, 128)).resize((96 // scale, 128 // scale), Image.NEAREST)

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

if __name__ == "__main__":                                                    # el ejemplo: sala con lago, hielo, parches de suelo y rocas sueltas
    sh = Image.open("referencias/cuevas_thatssowitty/public_cave_tileset_by_thatssowitty.png").convert("RGB")
    def piece(x, y, w=T, h=T):
        a = np.asarray(sh.crop((x, y, x + w, y + h)).convert("RGBA")).copy()
        for k in QuadSet.KEY: a[(a[..., 0] == k[0]) & (a[..., 1] == k[1]) & (a[..., 2] == k[2])] = 0
        return Image.fromarray(a)
    shape = ["######################",
             "#....................#",
             "#..~~~~~.......sss...#",
             "#..~~~~~~.....sssss..#",
             "#...~~~~......sssss..#",
             "#.............sss....#",
             "##..................##",
             "##...iiiiiiii.......##",
             "#....iiiiiiiiii.....##",
             "#....iiiiiiiiii......#",
             "#.....iiiiiii........#",
             "#..........###.......#",
             "#..........###.......#",
             "######################"]
    H_, W_ = len(shape), len(shape[0])
    lay = lambda ch: [[r[x] == ch for x in range(W_)] for r in shape]
    AU = "referencias/essentials_bw/repo/Graphics/Autotiles/"
    BWT = Image.open("referencias/essentials_bw/repo/Graphics/Tilesets/Caves.png").convert("RGBA")
    rock = QuadSet(sh, 0, 352, flip=(True, True))
    water, ice, patch = RMXPAuto(AU + "Still water.png"), RMXPAuto(AU + "Snow cave ice border.png"), RMXPAuto(AU + "Dirt cave highlight.png")
    base = BWT.crop((192, 4768, 224, 4800)).resize((T, T), Image.NEAREST)
    out = Image.new("RGBA", (W_ * T, H_ * T))
    for y in range(H_):
        for x in range(W_): out.alpha_composite(base, (x * T, y * T))
    out.alpha_composite(patch.render(lay("s")))
    out.alpha_composite(ice.render(lay("i")))
    out.alpha_composite(water.render(lay("~")))
    out.alpha_composite(rock.render(lay("#")))
    for (x, y, px, py) in ((7, 9, 32, 688), (3, 10, 0, 688), (18, 9, 16, 688)):              # rocas sueltas, enteras
        out.alpha_composite(piece(px, py), (x * T, y * T))
    a_ = np.asarray(out).astype(float); g_ = a_[..., :3].mean(2, keepdims=True)
    a_[..., :3] = a_[..., :3] * 0.72 + g_ * 0.28                                  # (los colores apagados de MGS)
    out = Image.fromarray(a_.clip(0, 255).astype(np.uint8))
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save("work/capturas/autotile_quad_prueba.png"); print("prueba lista")
