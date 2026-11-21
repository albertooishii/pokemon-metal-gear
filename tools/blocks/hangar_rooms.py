#!/usr/bin/env python3
"""Almacenes del Hangar de tanques (MGS1), con BLOQUES y la luz de B/N:
  - almacen oeste (puerta 1, mapa 84): pilas de cajas de madera, taquillas de acero y estanterias; en el suelo, cajas
    de municion verde oliva. Alli estan la Caja de carton A y la chaff.
  - almacen este (puerta 2, mapa 85): oficina (ordenador, archivadores, libreria, mesas con impresoras; el detector de
    minas) y, mas abajo, estanterias de municion y cajas de madera (las gafas termicas).
Se entra por arriba del Hangar y se sale como en Pokemon: felpudo de dos de ancho en la ultima fila (centrado).
Salida en work/blocks/: <nombre>_blocks.json, tileset y vista previa. Uso: python3 tools/blocks/hangar_rooms.py"""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng

OUT = "work/blocks/"; A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

# suelo: rejilla de acero del 2F (la misma familia que las pasarelas del Hangar), en baldosas de 4x4 casillas
GRATE = ramp("#4e5763", "#535c68", "#58616d")[dither_levels(0.3 + periodic(64, 121, ((8, 1.0), (2, 0.3))) * 0.4, 3, 0.25)].copy()
for g in (0, 32): GRATE[g, :] = hexc("#3a414b"); GRATE[g + 1, :] = hexc("#67707c")
for xx in range(1, 62, 3):                                                       # ranuras huecas: oscuras, con su canto de la derecha con luz
    for g in (0, 32):                                                            #   (luz de arriba a la izquierda); acaban antes de las juntas:
        GRATE[g + 3:g + 31, xx] = hexc("#2e353e"); GRATE[g + 3, xx] = hexc("#262c34")   #   arriba, la punta en sombra; abajo, el borde con luz
        GRATE[g + 3:g + 31, xx + 1] = np.minimum(GRATE[g + 3:g + 31, xx + 1].astype(int) + 16, 255)
        GRATE[g + 31, xx] = np.minimum(GRATE[g + 31, xx].astype(int) + 6, 255)
GRATE[:, 63] = hexc("#3a414b"); GRATE[:, 0] = hexc("#67707c")                    # junta vertical entre placas (64 no es multiplo de 3)

class Room:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.AW, self.AH = W * A, H * A
        self.G = np.zeros((self.AH, self.AW, 3), np.uint8); self.G[:] = hexc("#0b0e14")
        self.obj = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.obj)
        self.blocked = set(); self.walk = set(); self.high = set()
    def R(self, x0, y0, x1, y1, c):
        c = (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
        if x1 <= x0 or y1 <= y0: return
        if c[3] == 255: self.d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: self.obj.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    def O(self, x0, y0, x1, y1, c): self.d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=hexc(c) + (255,))
    def floor(self, x0, y0, x1, y1, tex=GRATE):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = tex[(y % 4) * A:(y % 4 + 1) * A, (x % 4) * A:(x % 4 + 1) * A]
                self.walk.add((x, y))
    def block(self, x, y, w, h): self.blocked |= {(x + i, y + j) for i in range(w) for j in range(h)}
    def shadow(self, X0, Y, X1, h=5): self.R(X0 + 1, Y, X1 + 1, Y + h, (8, 12, 22, 105)); self.R(X0 + 1, Y + h, X1 + 1, Y + h + 2, (8, 12, 22, 50))
    # paredes: la del fondo (2 filas, paneles de acero como el Hangar), laterales vistas desde arriba y la de abajo fina
    def shell(self, fx0, fy0, fx1, fy1, mat=None):                               # mat=None: sin muro de abajo (da al muro del Hangar)
        R = self.R; W = self.W
        X0, X1 = fx0 * A, (fx1 + 1) * A
        for k, yy in enumerate(range(0, fy0 * A)): R(X0, yy, X1, yy + 1, lerp("#5a6770", "#3e4950", k / (fy0 * A - 1)))
        for xx in range(X0, X1, 48):
            R(xx, 0, xx + 5, fy0 * A, "#47525a"); R(xx, 0, xx + 1, fy0 * A, "#75818a"); R(xx + 4, 0, xx + 5, fy0 * A, "#333c42")
        R(X0, 0, X1, 3, "#7a868e"); R(X0, fy0 * A - 3, X1, fy0 * A, "#262d33")
        R(X0, fy0 * A, X1, fy0 * A + 5, (8, 12, 22, 110))                               # sombra del muro en el suelo
        for xs in (fx0 - 1, fx1 + 1):                                                  # muros laterales (tapa en sombra, canto)
            yb = (fy1 + 1) * A + (8 if mat else 0)
            R(xs * A, 0, (xs + 1) * A, yb, "#2c343a" if mat else "#232a30")      # (en el Hangar, del color de sus muros: continuan)
            R(xs * A + (A - 3 if xs < fx0 else 0), fy0 * A, xs * A + (A if xs < fx0 else 3), yb, "#4a555c")
            self.block(xs, 0, 1, fy1 + 2)
        self.block(fx0, 0, fx1 - fx0 + 1, fy0)
        if not mat: return
        mx0, mx1 = mat                                                                 # muro de abajo, fino; la salida (felpudo) en medio
        for a_, b_ in ((fx0 * A, mx0 * A), ((mx1 + 1) * A, X1)):
            R(a_, (fy1 + 1) * A, b_, (fy1 + 1) * A + 8, "#3e4950"); R(a_, (fy1 + 1) * A, b_, (fy1 + 1) * A + 2, "#5a6770")
            R(a_, (fy1 + 1) * A + 7, b_, (fy1 + 1) * A + 8, "#262d33")
        R(mx0 * A - 2, (fy1 + 1) * A, mx0 * A, (fy1 + 1) * A + 8, "#262d33"); R((mx1 + 1) * A, (fy1 + 1) * A, (mx1 + 1) * A + 2, (fy1 + 1) * A + 8, "#262d33")
        self.block(fx0, fy1 + 1, fx1 - fx0 + 1, 1)
        MX0, MY0, MX1, MY1 = mx0 * A + 1, fy1 * A + 8, (mx1 + 1) * A - 1, (fy1 + 1) * A + 8   # felpudo: mitad dentro, mitad en el hueco
        self.mat(MX0, MY0, MX1, MY1)
    def mat(self, X0, Y0, X1, Y1, vertical=False):                                    # felpudo de salida, con las rayas a lo largo
        R = self.R
        R(X0, Y0, X1, Y1, "#7d8483"); R(X0 + 2, Y0 + 2, X1 - 2, Y1 - 2, "#959c9a")
        if vertical:
            for xx in range(X0 + 4, X1 - 3, 3): R(xx, Y0 + 3, xx + 1, Y1 - 3, "#838a88")
        else:
            for yy in range(Y0 + 4, Y1 - 3, 3): R(X0 + 3, yy, X1 - 3, yy + 1, "#838a88")
        R(X0, Y1 - 2, X1, Y1, "#5b615f")
    # muebles (todos en 3/4: tapa con luz, canto, frente en sombra que se oscurece hacia abajo, sombra al suelo)
    def box3q(self, X0, Y0, X1, Y1, top, lid, front0, front1, edge, outline):
        R = self.R; fr = Y0 + top
        R(X0, Y0, X1, fr, lid); R(X0, fr, X1, fr + 2, edge)
        for k, yy in enumerate(range(fr + 2, Y1)): R(X0, yy, X1, yy + 1, lerp(front0, front1, k / max(1, Y1 - fr - 3)))
        self.O(X0, Y0, X1, Y1, outline); self.shadow(X0, Y1, X1)
        return fr + 2
    def wood_crates(self, x, y, cols, rows, stack=2, dx=0, cs=22):                  # dx: desfase en px (columnas que no caen en casilla); cs: ancho de cada caja   # cajas de madera de listones (MGS1), como la pila
        CS = cs; X0 = x * A + 1 + dx; X1 = X0 + cols * CS; Y1 = (y + rows) * A - 1; FT = Y1 - stack * CS; Y0 = FT - 12   # del Hangar:
        R = self.R; d = self.d                                                                       # tapas de tablas con rotulo y
        for c in range(cols):                                                                        # frentes de listones con aspa
            cx0, cx1 = X0 + c * CS, X0 + (c + 1) * CS
            R(cx0, Y0, cx1, FT, "#c4a06c")
            for yy in range(Y0 + 2, FT - 1, 3): R(cx0 + 1, yy, cx1 - 1, yy + 1, "#a4844f")              # tablas
            R(cx0 + 6, Y0 + 4, cx1 - 6, Y0 + 6, "#4a3820"); R(cx0 + 8, Y0 + 7, cx1 - 8, Y0 + 8, "#5e4729")   # rotulo
            if c: R(cx0 - 1, Y0, cx0 + 1, FT, "#8a6a42")
        R(X0, FT, X1, FT + 2, "#e0c08a")                                                             # canto iluminado
        for r_ in range(stack):
            for c_ in range(cols):
                bx0, by0 = X0 + c_ * CS, FT + 2 + r_ * CS - (2 if r_ else 0); bx1, by1 = bx0 + CS, FT + (r_ + 1) * CS
                R(bx0, by0, bx1, by1, "#3a3226")                                                     # dentro, en sombra
                for k, yy in enumerate(range(by0, by1)):                                             # listones (mas oscuros abajo)
                    col = lerp("#b48d55", "#8c6a3c", k / max(1, by1 - by0 - 1))
                    for sx in range(bx0 + 2, bx1 - 3, 6): R(sx, yy, sx + 4, yy + 1, col)
                d.line((bx0 + 3, by1 - 3, bx1 - 4, by0 + 2), fill=hexc("#c49a5a") + (255,), width=2)   # aspa
                R(bx0, by0, bx1, by0 + 2, "#c49a5a"); R(bx0, by1 - 2, bx1, by1, "#7a5d39")              # marco
                R(bx0, by0, bx0 + 2, by1, "#b08a52"); R(bx1 - 2, by0, bx1, by1, "#7a5d39")
        self.O(X0, Y0, X1, Y1, "#3e2f1b"); self.shadow(X0, Y1, X1)
        wc = (cols * CS + A - 5) // A; self.block(x, y, wc, rows)                # (si solo asoma 3-4 px a la casilla siguiente, no la bloquea)
        for yy in range(Y0 // A, y): self.high |= {(x + i, yy) for i in range(wc)}
    def steel_boxes(self, x, y, w, cols=2):                                             # cajas de acero (MGS1): columnas de dos, apiladas
        R = self.R; X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 1; CW = (X1 - X0 - 2 * (cols - 1)) // cols
        FH = 17; FT = Y1 - 2 * FH; Y0 = FT - 9
        for c in range(cols):
            bx0 = X0 + c * (CW + 2); bx1 = bx0 + CW
            R(bx0, Y0, bx1, FT, "#7f9a9c"); R(bx0, Y0, bx1, Y0 + 1, "#a9c0c1"); R(bx0 + 2, Y0 + 3, bx1 - 2, Y0 + 4, "#6a8486")   # tapa
            R(bx0, FT, bx1, FT + 2, "#b4cbcc")                                                       # canto iluminado
            for r_ in range(2):
                by0, by1 = FT + 2 + r_ * FH - (2 if r_ else 0), FT + (r_ + 1) * FH
                for k, yy in enumerate(range(by0, by1)): R(bx0, yy, bx1, yy + 1, lerp("#5d7a7d" if r_ == 0 else "#52696b", "#3e5658", k / max(1, by1 - by0 - 1)))
                for sx in range(bx0 + 3, bx1 - 2, 4): R(sx, by0 + 2, sx + 1, by1 - 2, "#46605f")    # nervios de la chapa
                R(bx0, by1 - 1, bx1, by1, "#263537"); R(bx0 + 2, by0 + 3, bx0 + 5, by0 + 5, "#93adae")   # junta y cierre
            self.O(bx0, Y0, bx1, Y1, "#263537")
        self.shadow(X0, Y1, X1)
        self.block(x, y, w, 2); self.high |= {(x + i, y - 1) for i in range(w)}   # (la tapa sube 12 px sobre su casilla: solo esa fila)
    def cardboard(self, x, y, w, cols=2):                                              # cajas de carton (MGS1), como las de acero: columnas de dos,
        R = self.R; X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 1; CW = (X1 - X0 - 2 * (cols - 1)) // cols   #   apiladas, con su cinta y
        FH = 17; FT = Y1 - 2 * FH; Y0 = FT - 9                                                      #   un sello en el frente
        for c in range(cols):
            bx0 = X0 + c * (CW + 2); bx1 = bx0 + CW; mx = (bx0 + bx1) // 2
            R(bx0, Y0, bx1, FT, "#c49a62"); R(bx0, Y0, bx1, Y0 + 1, "#dcb882"); R(mx - 2, Y0, mx + 2, FT, "#d8c8a2")   # tapa, con la cinta
            R(bx0, FT, bx1, FT + 2, "#e2c290")                                                       # canto iluminado
            for r_ in range(2):
                by0, by1 = FT + 2 + r_ * FH - (2 if r_ else 0), FT + (r_ + 1) * FH
                for k, yy in enumerate(range(by0, by1)): R(bx0, yy, bx1, yy + 1, lerp("#a57b49" if r_ == 0 else "#97703f", "#7a5733", k / max(1, by1 - by0 - 1)))
                R(mx - 2, by0, mx + 2, by0 + 6, "#c9b88f")                                           # la cinta, que baja por el frente
                R(bx0 + 3, by1 - 8, bx0 + 9, by1 - 4, "#5e4326")                                     # el sello
                R(bx0, by1 - 1, bx1, by1, "#4d341d")                                                 # junta
            self.O(bx0, Y0, bx1, Y1, "#4d341d")
        self.shadow(X0, Y1, X1)
        self.block(x, y, w, 2); self.high |= {(x + i, y - 1) for i in range(w)}   # (la tapa sube 12 px sobre su casilla: solo esa fila)
    def sprite(self, x, y, w, img):                                                     # mueble ya dibujado (px de arte), de pie en el suelo: ocupa w x 2 casillas
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 1
        self.obj.alpha_composite(img, (X0 + (X1 - X0 - img.width) // 2, Y1 - img.height))
        self.shadow(X0, Y1, X1)
        self.block(x, y, w, 2); self.high |= {(x + i, y - 1) for i in range(w)}
    def shelf(self, x, y, w, rows=2, goods="ammo", rise=16):                            # estanteria metalica en 3/4 con baldas y mercancia
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + rows) * A - 1; Y0 = y * A - rise   # (rise: lo que sube sobre su casilla de arriba)
        R = self.R
        R(X0, Y0, X1, Y0 + 7, "#8a949c"); R(X0, Y0, X1, Y0 + 1, "#b3bdc5"); R(X0, Y0 + 7, X1, Y0 + 9, "#c3ccd3")   # tapa (con luz) y canto
        for k, yy in enumerate(range(Y0 + 9, Y1)): R(X0, yy, X1, yy + 1, lerp("#2c343a", "#1c2227", k / max(1, Y1 - Y0 - 10)))   # fondo en sombra
        nb = 3; step = (Y1 - Y0 - 9) // nb
        for b in range(nb):
            by = Y0 + 9 + (b + 1) * step                                                       # balda: tablero visto un poco desde arriba
            R(X0 + 3, by - 4, X1 - 3, by - 1, "#6b757d"); R(X0 + 3, by - 4, X1 - 3, by - 3, "#9aa4ac"); R(X0 + 3, by - 1, X1 - 3, by, "#3a434a")
            for k, xx in enumerate(range(X0 + 5, X1 - 8, 9)):
                if goods == "shells":                                                     # proyectiles de pie: tapa redonda con luz
                    for cx_ in (xx, xx + 4):
                        R(cx_, by - 14, cx_ + 3, by - 4, ("#8c8a6a", "#76745a")[(k + b) % 2]); R(cx_, by - 14, cx_ + 3, by - 13, "#c2bf98")
                        R(cx_ + 2, by - 13, cx_ + 3, by - 4, "#55543f")
                else:                                                                     # cajas de municion: tapa clara, frente en sombra
                    c0, c1 = (("#6a7146", "#4f5636"), ("#5c6340", "#454b2e"))[(k + b) % 2]
                    R(xx, by - 12, xx + 7, by - 9, c0); R(xx, by - 12, xx + 7, by - 11, "#8a9160"); R(xx, by - 9, xx + 7, by - 4, c1)
                    R(xx + 2, by - 7, xx + 5, by - 6, "#c9c08a")
        for X, lite in ((X0, True), (X1 - 3, False)):                                         # montantes (el de la izquierda con luz)
            R(X, Y0, X + 3, Y1, "#7b858d" if lite else "#4f585f"); R(X + (0 if lite else 2), Y0, X + 1 + (0 if lite else 2), Y1, "#a3adb5" if lite else "#323a40")
        self.O(X0, Y0, X1, Y1, "#20262b"); self.shadow(X0, Y1, X1)
        self.block(x, y, w, rows); self.high |= {(x + i, yy) for i in range(w) for yy in range(Y0 // A, y)}   # (todas las filas por las que sube)
    def ammo_boxes(self, x, y, w, n=2):                                                # cajas largas de municion (MGS1), una al lado de otra
        R = self.R; Y1 = (y + 1) * A - 1; Y0 = y * A - 6; top = Y0 + 9
        bw = (w * A - 2 - (n - 1) * 2) // n
        for i in range(n):
            X0 = x * A + 1 + i * (bw + 2); X1 = X0 + bw
            R(X0, Y0, X1, top, "#717850"); R(X0, Y0, X1, Y0 + 1, "#949b6c"); R(X0 + 1, Y0 + 3, X1 - 1, Y0 + 4, "#5d643f")   # tapa (con luz) y su junta
            for cx_ in (X0 + 4, X1 - 7): R(cx_, Y0 + 2, cx_ + 3, Y0 + 6, "#3f442a"); R(cx_, Y0 + 2, cx_ + 3, Y0 + 3, "#a9a77a")   # cierres
            R(X0, top, X1, top + 2, "#9aa170")                                                 # canto iluminado
            for k, yy in enumerate(range(top + 2, Y1)): R(X0, yy, X1, yy + 1, lerp("#525936", "#3a3f26", k / max(1, Y1 - top - 3)))
            R((X0 + X1) // 2 - 6, top + 4, (X0 + X1) // 2 + 6, top + 6, "#c9c08a")             # rotulo
            for hx in (X0 - 1, X1 - 1): R(hx, top + 3, hx + 2, top + 7, "#2a2d1c")             # asas
            self.O(X0, Y0, X1, Y1, "#2a2d1c")
        self.shadow(x * A + 1, Y1, (x + w) * A - 1)
        self.block(x, y, w, 1); self.high |= {(x + i, y - 1) for i in range(w)}
    GLYPHS = {"P": ("111", "101", "111", "100", "100"), "R": ("110", "101", "110", "101", "101"), "O": ("111", "101", "101", "101", "111"),
              "H": ("101", "101", "111", "101", "101"), "I": ("111", "010", "010", "010", "111"), "B": ("110", "101", "110", "101", "110"),
              "D": ("110", "101", "101", "101", "110"), "F": ("111", "100", "110", "100", "100"), "U": ("101", "101", "101", "101", "111"),
              "M": ("101", "111", "111", "101", "101"), "A": ("010", "101", "111", "101", "101"), " ": ("000",) * 5,
              "0": ("111", "101", "101", "101", "111"), "3": ("111", "001", "011", "001", "111"), "-": ("000", "000", "111", "000", "000"),
              "1": ("010", "110", "010", "010", "111"), "2": ("110", "001", "010", "100", "111"), "3": ("110", "001", "010", "001", "110"),
              "4": ("101", "101", "111", "001", "001"), "5": ("111", "100", "110", "001", "110"), "6": ("011", "100", "110", "101", "010"), "7": ("111", "001", "010", "010", "010")}
    def sign(self, X, Y, text):                                                         # rotulo de plantilla en el muro (letra de 3x5)
        w = len(text) * 4 - 1
        self.R(X - 3, Y, X + w + 3, Y + 9, "#3e4950"); self.R(X - 3, Y + 8, X + w + 3, Y + 9, "#2c353b"); self.R(X - 3, Y, X + w + 3, Y + 1, "#56636b")
        for k, ch in enumerate(text):
            for r, row in enumerate(self.GLYPHS[ch]):
                for c, bit in enumerate(row):
                    if bit == "1": self.R(X + k * 4 + c, Y + 2 + r, X + k * 4 + c + 1, Y + 3 + r, "#c9c3a8")
    def plaque(self, X, Y, lv):                                                         # placa amarilla con el nivel de la tarjeta (como en MGS1)
        R = self.R
        R(X - 1, Y - 1, X + 9, Y + 9, "#2a3137"); R(X, Y, X + 8, Y + 8, "#c9b25a"); R(X, Y, X + 8, Y + 1, "#e6d48a"); R(X, Y + 7, X + 8, Y + 8, "#8f7e3c")
        for r_, row in enumerate(Room.GLYPHS[str(lv)]):
            for c_, bit in enumerate(row):
                if bit == "1": R(X + 3 + c_, Y + 2 + r_ - 1, X + 4 + c_, Y + 3 + r_ - 1, "#2a2a22")
    def desk(self, x, y, w, thing="pc"):                                                # mesa con patas (hueco en sombra debajo)
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 2; TOPY = y * A + 4
        R = self.R
        R(X0, TOPY, X1, TOPY + 12, "#8a8f86"); R(X0, TOPY, X1, TOPY + 1, "#a9aea4"); R(X0, TOPY + 12, X1, TOPY + 14, "#b5b9b0")   # tablero
        R(X0 + 2, TOPY + 14, X1 - 2, Y1 - 4, "#1f2428")                                       # hueco bajo la mesa (sombra)
        R(X0, TOPY + 14, X0 + 3, Y1, "#5e635b"); R(X1 - 3, TOPY + 14, X1, Y1, "#4a4f48")       # patas
        R(X0 + 3, TOPY + 14, X0 + 14, Y1 - 2, "#6a6f66"); R(X0 + 3, TOPY + 14, X0 + 14, TOPY + 15, "#848980")   # cajonera
        for yy in range(TOPY + 18, Y1 - 4, 6): R(X0 + 5, yy, X0 + 12, yy + 1, "#4a4f48")
        self.shadow(X0, Y1, X1, 4)
        if thing == "pc":                                                              # ordenador de Rojo Fuego (tubo y torre) y, en las mesas de 3, un portapapeles
            from fr_muebles import fr_pc, fr_clipboard
            self.obj.alpha_composite(fr_pc(), (X0 + (5 if w > 2 else 2), TOPY - 16))
            if w > 2: self.obj.alpha_composite(fr_clipboard(), (X0 + 33, TOPY - 3))
            self.high |= {(x + i, y - 1) for i in range(w)}
        elif thing == "printers":                                                       # impresoras y papeles
            for px in range(X0 + 6, X1 - 18, 26):
                R(px, TOPY - 6, px + 18, TOPY + 6, "#c9cbc0"); R(px, TOPY - 6, px + 18, TOPY - 5, "#e1e2d8"); R(px + 3, TOPY - 2, px + 15, TOPY, "#3a3f3c")
                R(px + 4, TOPY - 10, px + 14, TOPY - 6, "#f0eee4")
        self.block(x, y, w, 2)
    # consolas (como las de MGS1: pie de acero y panel inclinado con la pantalla verdeazulada). "down": contra el fondo, se ve
    # la pantalla; "up": contra la pared de abajo, se ve su trasera (y el brillo de la pantalla asomando por arriba)
    def console(self, x, y, w, facing, per=None, pad=(2, 2), no_buttons=()):           # per: casillas por pantalla (una mesa corrida con varias); pad: margen a
        X0, X1 = x * A + pad[0], (x + w) * A - pad[1]; R = self.R                         #   cada lado (0: empalma con otra); no_buttons: trozos sin botones
        if facing == "down":
            Y0, Y1 = y * A - 4, (y + 2) * A - 3
            R(X0 + 2, Y0, X1 - 2, Y0 + 14, "#5e6e6c"); R(X0 + 2, Y0, X1 - 2, Y0 + 1, "#8fa09e")          # panel inclinado
            for c0 in range(x, x + w, per or w):                                        # pantallas (y sus botones)
                S0, S1 = max(X0, c0 * A + 2), min(X1, (c0 + (per or w)) * A - 2)
                if S1 - S0 < (per or w) * A - 6: continue                               # (un trozo suelto al final, sin pantalla)
                R(S0 + 5, Y0 + 3, S1 - 5, Y0 + 12, "#2c4a4c"); R(S0 + 6, Y0 + 4, S1 - 6, Y0 + 6, "#7fe0d4")   # pantalla
                R(S0 + 6, Y0 + 8, S1 - 9, Y0 + 9, "#4fa39c"); R(S0 + 6, Y0 + 10, S1 - 12, Y0 + 11, "#4fa39c")
                R(S0 + 5, Y0 + 12, S1 - 5, Y0 + 13, "#9fb2b0"); R(S0 + 5, Y0 + 3, S0 + 6, Y0 + 12, "#1d3233")    # bisel de la pantalla
            R(X0, Y0 + 14, X1, Y0 + 19, "#8a9a98"); R(X0, Y0 + 14, X1, Y0 + 15, "#b3c3c1")                  # tablero con luz
            for c0 in range(x, x + w, per or w):
                S0 = max(X0, c0 * A + 2)
                if min(X1, (c0 + (per or w)) * A - 2) - S0 < (per or w) * A - 6 or c0 in no_buttons: continue
                for k in range(3): R(S0 + 4 + k * 6, Y0 + 16, S0 + 7 + k * 6, Y0 + 18, ("#e0953a", "#6fd0c4", "#d8dcd2")[k])   # botones
            for k, yy in enumerate(range(Y0 + 19, Y1)): R(X0 + 3, yy, X1 - 3, yy + 1, lerp("#4b5a58", "#2f3a39", k / max(1, Y1 - Y0 - 20)))   # pie
            R(X0 + 2, Y0 + 1, X0 + 4, Y0 + 14, "#788a88"); R(X1 - 4, Y0 + 1, X1 - 2, Y0 + 14, "#465452")   # costados del panel (luz / sombra)
            R(X0, Y0 + 19, X1, Y0 + 21, "#3a4746")                                                         # sombra del tablero sobre el pie
            R(X0 + 3, Y0 + 21, X0 + 5, Y1, "#5e6e6c"); R(X1 - 5, Y0 + 21, X1 - 3, Y1, "#293332")           # aristas del pie (luz / sombra)
            for yy in range(Y0 + 25, Y1 - 3, 4): R(X0 + 7, yy, X1 - 7, yy + 1, "#34413f")                  # rejilla del pie
            self.O(X0, Y0, X1, Y1, "#222c2b"); self.shadow(X0 + 2, Y1, X1 - 2)
            self.block(x, y, w, 2); self.high |= {(x + i, y - 1) for i in range(w)}
        else:
            Y0, Y1 = y * A - 6, (y + 1) * A + 6
            R(X0 + 2, Y0, X1 - 2, Y0 + 3, (110, 220, 205, 120))                                          # brillo de la pantalla
            R(X0, Y0 + 3, X1, Y0 + 10, "#7f8f8d"); R(X0, Y0 + 3, X1, Y0 + 4, "#a9b8b6")                    # tapa
            for k, yy in enumerate(range(Y0 + 10, Y1)): R(X0, yy, X1, yy + 1, lerp("#4b5a58", "#2f3a39", k / max(1, Y1 - Y0 - 11)))   # trasera
            for xx in range(X0 + 4, X1 - 3, 4): R(xx, Y0 + 13, xx + 2, Y0 + 14, "#26302f")                 # rejilla de ventilacion
            self.O(X0, Y0 + 3, X1, Y1, "#222c2b")
            for i in range(w):                                                                            # (es fina: se pasa por detras, tapado
                self.edge_bits[(x + i, y)] = self.edge_bits.get((x + i, y), 0) | 1                         #   por ella, y por delante, pegado a
                self.edge_bits[(x + i, y + 1)] = self.edge_bits.get((x + i, y + 1), 0) | 8                 #   ella; de una fila a la otra no se
            self.high |= {(x + i, y) for i in range(w)}                                                    #   pasa, que es la consola); su canto
            self.pri.update({(x + i, y - 1): 2 for i in range(w)})                                         #   de arriba tambien tapa a quien esta detras
    def save(self, name, tsname):
        tiles, attrs, index = [], [], {}
        def add(t, at):
            if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
            if not t[..., 3].any(): return -1
            k = (t.tobytes(), at)
            if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(at)
            return index[k]
        OBJ = np.asarray(self.obj)
        layers = [[[-1] * self.W for _ in range(self.H)] for _ in range(3)]
        for y in range(self.H):
            for x in range(self.W):
                walk = (x, y) in self.walk and (x, y) not in self.blocked
                at = (0, 0, 0) if walk else (15, 0, 0)
                layers[0][y][x] = add(self.G[y * A:(y + 1) * A, x * A:(x + 1) * A], at)
                t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if t[..., 3].any(): layers[2][y][x] = add(t, (at[0], 1 if (x, y) in self.high and walk else 0, 0))
        cols = 8; rows = (len(tiles) + cols - 1) // cols
        ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
        for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
        ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + tsname + ".png")
        json.dump({"w": self.W, "h": self.H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": tsname},
                  open(OUT + f"{name}_blocks.json", "w"))
        prev = np.zeros((self.AH, self.AW, 3), np.uint8)
        for li in range(3):
            for y in range(self.H):
                for x in range(self.W):
                    v = layers[li][y][x]
                    if v < 0: continue
                    t = tiles[v]; al = t[..., 3:4] / 255.0; dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]
                    dst[:] = (t[..., :3] * al + dst * (1 - al)).astype(np.uint8)
        Image.fromarray(prev).resize((self.AW * 2, self.AH * 2), Image.NEAREST).save(OUT + f"{name}_preview.png")
        print(f"{name}: {len(tiles)} tiles")

if __name__ == "__main__":                                                       # (Room se reutiliza: tortura_blocks.py)
    # =============================== ALMACEN OESTE (puerta 1) ===============================
    # 12x10, en el mismo mapa que el Hangar (tools/blocks/hangar_full.py): su suelo (x1..10, filas 2..9) llega hasta el muro
    # norte del Hangar, por cuya puerta 1 se entra andando (columna 3). Fondo: cajas de madera (izquierda), cajas de acero
    # (centro), estanteria de proyectiles (derecha); en el suelo, la caja de municion (cofre: Caja de carton A; las chaff, al lado en Poke Ball).
    w = Room(12, 11)                                                                 # (la ultima fila es la de encima del muro del Hangar)
    w.floor(1, 2, 10, 10); w.shell(1, 2, 10, 10)
    w.wood_crates(1, 2, 2, 2); w.wood_crates(1, 5, 1, 1, stack=1)                     # pegadas a la pared del fondo; la suelta, con paso por detras
    w.steel_boxes(5, 2, 3)                                                           # cajas de acero (no taquillas)
    w.shelf(8, 2, 3, goods="shells")
    w.block(5, 6, 2, 1); w.shadow(5 * A + 1, 7 * A - 1, 7 * A - 1)                  # la caja de municion es un cofre (evento chest_ammo), centrada
    w.save("hangar_store_w", "Shadow Moses Hangar Store W")

    # =============================== ALMACEN (puerta 2) ===============================
    # 14x11, la parte de abajo de la sala de la puerta 2 de MGS1 (la de arriba, la de los ordenadores, aun no se ve): estanterias
    # al fondo a los dos lados de un pilar, cajas de listones contra la pared de abajo (el muro del Hangar) y el cofre de las
    # gafas termicas entre las estanterias del fondo. Suelo x1..11; se entra andando por la puerta 2 (columna 9).
    # Las cajas van pegadas al pie del muro del Hangar (filas 13-14 del mapa, detras de su cara): como caen en las casillas del
    # muro, se dibujan aparte (hangar_store_e_wallcrates.png) y las pone tools/blocks/hangar_full.py. De izquierda a derecha,
    # cada posicion con una pila al pie del muro y otra delante: A, B (2 y 2), C (2 y 1), D vacia, E, F (2 y 2).
    # (El diseno anterior, con "Prohibido fumar" y pilas de cajas en medio, es el del almacen de municion 1F: work/backup_sprites.)
    e = Room(14, 12)
    e.floor(1, 2, 12, 11); e.shell(1, 2, 12, 11)
    e.shelf(1, 2, 3, goods="shells"); e.shelf(4, 2, 2, goods="ammo"); e.shelf(8, 2, 2, goods="ammo"); e.shelf(10, 2, 3, goods="shells")
    e.block(6, 2, 2, 1); e.shadow(6 * A + 1, 3 * A - 1, 8 * A - 1)                  # caja-cofre de las gafas termicas (evento), contra la pared del fondo
    e.save("hangar_store_e", "Shadow Moses Hangar Store E")
    wc = Room(14, 16)                                                                 # cajas pegadas al muro del Hangar (coordenadas del almacen)
    wc.wood_crates(1, 14, 3, 1); wc.wood_crates(6, 14, 2, 1)                          # al pie del muro: A B C, E F (2 de alto)
    wc.wood_crates(1, 13, 2, 1); wc.wood_crates(1, 13, 1, 1, stack=1, dx=44); wc.wood_crates(6, 13, 2, 1)   # delante: A B (2), C (1), E F (2)
    wc.obj.resize((wc.AW * 2, wc.AH * 2), Image.NEAREST).save(OUT + "hangar_store_e_wallcrates.png")
    json.dump({"block": sorted([x, y] for x in list(range(1, 5)) + list(range(6, 9)) for y in (13, 14))}, open(OUT + "hangar_store_e_wallcrates.json", "w"))
