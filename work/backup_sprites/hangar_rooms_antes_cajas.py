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
for xx in range(1, 64, 3): GRATE[:, xx] = hexc("#414953")
for g in (0, 32): GRATE[g, :] = hexc("#3a414b"); GRATE[g + 1, :] = hexc("#67707c")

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
    def shell(self, fx0, fy0, fx1, fy1, mat):
        R = self.R; W = self.W
        X0, X1 = fx0 * A, (fx1 + 1) * A
        for k, yy in enumerate(range(0, fy0 * A)): R(X0, yy, X1, yy + 1, lerp("#5a6770", "#3e4950", k / (fy0 * A - 1)))
        for xx in range(X0, X1, 48):
            R(xx, 0, xx + 5, fy0 * A, "#47525a"); R(xx, 0, xx + 1, fy0 * A, "#75818a"); R(xx + 4, 0, xx + 5, fy0 * A, "#333c42")
        R(X0, 0, X1, 3, "#7a868e"); R(X0, fy0 * A - 3, X1, fy0 * A, "#262d33")
        R(X0, fy0 * A, X1, fy0 * A + 5, (8, 12, 22, 110))                               # sombra del muro en el suelo
        for xs in (fx0 - 1, fx1 + 1):                                                  # muros laterales (tapa en sombra, canto)
            R(xs * A, 0, (xs + 1) * A, (fy1 + 1) * A + 8, "#2c343a")
            R(xs * A + (A - 3 if xs < fx0 else 0), fy0 * A, xs * A + (A if xs < fx0 else 3), (fy1 + 1) * A + 8, "#4a555c")
            self.block(xs, 0, 1, fy1 + 2)
        self.block(fx0, 0, fx1 - fx0 + 1, fy0)
        mx0, mx1 = mat                                                                 # muro de abajo, fino; la salida (felpudo) en medio
        for a_, b_ in ((fx0 * A, mx0 * A), ((mx1 + 1) * A, X1)):
            R(a_, (fy1 + 1) * A, b_, (fy1 + 1) * A + 8, "#3e4950"); R(a_, (fy1 + 1) * A, b_, (fy1 + 1) * A + 2, "#5a6770")
            R(a_, (fy1 + 1) * A + 7, b_, (fy1 + 1) * A + 8, "#262d33")
        R(mx0 * A - 2, (fy1 + 1) * A, mx0 * A, (fy1 + 1) * A + 8, "#262d33"); R((mx1 + 1) * A, (fy1 + 1) * A, (mx1 + 1) * A + 2, (fy1 + 1) * A + 8, "#262d33")
        self.block(fx0, fy1 + 1, fx1 - fx0 + 1, 1)
        MX0, MY0, MX1, MY1 = mx0 * A + 1, fy1 * A + 8, (mx1 + 1) * A - 1, (fy1 + 1) * A + 8   # felpudo: mitad dentro, mitad en el hueco
        R(MX0, MY0, MX1, MY1, "#7d8483"); R(MX0 + 2, MY0 + 2, MX1 - 2, MY1 - 2, "#959c9a")
        for yy in range(MY0 + 4, MY1 - 3, 3): R(MX0 + 3, yy, MX1 - 3, yy + 1, "#838a88")
        R(MX0, MY1 - 2, MX1, MY1, "#5b615f")
    # muebles (todos en 3/4: tapa con luz, canto, frente en sombra que se oscurece hacia abajo, sombra al suelo)
    def box3q(self, X0, Y0, X1, Y1, top, lid, front0, front1, edge, outline):
        R = self.R; fr = Y0 + top
        R(X0, Y0, X1, fr, lid); R(X0, fr, X1, fr + 2, edge)
        for k, yy in enumerate(range(fr + 2, Y1)): R(X0, yy, X1, yy + 1, lerp(front0, front1, k / max(1, Y1 - fr - 3)))
        self.O(X0, Y0, X1, Y1, outline); self.shadow(X0, Y1, X1)
        return fr + 2
    def wood_crates(self, x, y, cols, rows, stack=2):                                  # cajas de madera (MGS1): cuadradas, apiladas
        CS = 22; X0 = x * A + 1; X1 = X0 + cols * CS; Y1 = (y + rows) * A - 1; FT = Y1 - stack * CS; Y0 = FT - 12
        R = self.R; d = self.d
        R(X0, Y0, X1, FT, "#b08f5f")
        for xx in range(X0 + 1, X1 - 4, 4): R(xx, Y0 + 1, xx + 3, FT - 1, "#bf9c6a"); R(xx + 3, Y0 + 1, xx + 4, FT - 1, "#9a7a4e")
        for c in range(1, cols): R(X0 + c * CS - 1, Y0, X0 + c * CS + 1, FT, "#8a6a42")
        R(X0, FT, X1, FT + 2, "#d6b57f")
        for r_ in range(stack):
            for c_ in range(cols):
                bx0, by0 = X0 + c_ * CS, FT + 2 + r_ * CS - (2 if r_ else 0); bx1, by1 = bx0 + CS, FT + (r_ + 1) * CS
                for k, yy in enumerate(range(by0, by1)): R(bx0, yy, bx1, yy + 1, lerp("#8a6a42" if r_ == 0 else "#7a5d39", "#6a5131" if r_ == 0 else "#5a4428", k / max(1, by1 - by0 - 1)))
                self.O(bx0, by0, bx1, by1, "#4a3820"); self.O(bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, "#9a7a4e")
                d.line((bx0 + 3, by0 + 3, bx1 - 4, by1 - 4), fill=hexc("#5e4729") + (255,), width=2); d.line((bx1 - 4, by0 + 3, bx0 + 3, by1 - 4), fill=hexc("#5e4729") + (255,), width=2)
        self.O(X0, Y0, X1, Y1, "#3e2f1b"); self.shadow(X0, Y1, X1)
        wc = (cols * CS + A - 1) // A; self.block(x, y, wc, rows)
        for yy in range(Y0 // A, y): self.high |= {(x + i, yy) for i in range(wc)}
    def lockers(self, x, y, w):                                                         # taquillas de acero verde azulado (MGS1)
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 1; Y0 = y * A - 18
        fr = self.box3q(X0, Y0, X1, Y1, 8, "#6e8a8c", "#5a7a7d", "#3e5658", "#93adae", "#263537")
        for xx in range(X0, X1, 16):
            self.R(xx, fr, xx + 1, Y1, "#2f4446"); self.R(xx + 1, fr, xx + 2, Y1, "#7f9a9c")
            for yy in (fr + 4, fr + 8): self.R(xx + 5, yy, xx + 11, yy + 1, "#2f4446")        # rejillas de ventilacion
            self.R(xx + 12, fr + 16, xx + 14, fr + 21, "#9ab3b4")                              # tirador
        self.block(x, y, w, 2); self.high |= {(x + i, y - 1) for i in range(w)} | {(x + i, y - 2) for i in range(w)}
    def shelf(self, x, y, w, rows=2, goods="ammo"):                                     # estanteria metalica en 3/4 con baldas y mercancia
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + rows) * A - 1; Y0 = y * A - 16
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
        self.block(x, y, w, rows); self.high |= {(x + i, y - 1) for i in range(w)}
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
              "M": ("101", "111", "111", "101", "101"), "A": ("010", "101", "111", "101", "101"), " ": ("000",) * 5}
    def sign(self, X, Y, text):                                                         # rotulo de plantilla en el muro (letra de 3x5)
        w = len(text) * 4 - 1
        self.R(X - 3, Y, X + w + 3, Y + 9, "#3e4950"); self.R(X - 3, Y + 8, X + w + 3, Y + 9, "#2c353b"); self.R(X - 3, Y, X + w + 3, Y + 1, "#56636b")
        for k, ch in enumerate(text):
            for r, row in enumerate(self.GLYPHS[ch]):
                for c, bit in enumerate(row):
                    if bit == "1": self.R(X + k * 4 + c, Y + 2 + r, X + k * 4 + c + 1, Y + 3 + r, "#c9c3a8")
    def desk(self, x, y, w, thing="pc"):                                                # mesa con patas (hueco en sombra debajo)
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 2; TOPY = y * A + 4
        R = self.R
        R(X0, TOPY, X1, TOPY + 12, "#8a8f86"); R(X0, TOPY, X1, TOPY + 1, "#a9aea4"); R(X0, TOPY + 12, X1, TOPY + 14, "#b5b9b0")   # tablero
        R(X0 + 2, TOPY + 14, X1 - 2, Y1 - 4, "#1f2428")                                       # hueco bajo la mesa (sombra)
        R(X0, TOPY + 14, X0 + 3, Y1, "#5e635b"); R(X1 - 3, TOPY + 14, X1, Y1, "#4a4f48")       # patas
        R(X0 + 3, TOPY + 14, X0 + 14, Y1 - 2, "#6a6f66"); R(X0 + 3, TOPY + 14, X0 + 14, TOPY + 15, "#848980")   # cajonera
        for yy in range(TOPY + 18, Y1 - 4, 6): R(X0 + 5, yy, X0 + 12, yy + 1, "#4a4f48")
        self.shadow(X0, Y1, X1, 4)
        if thing == "pc":                                                              # monitor CRT con pantalla verde azulada
            mx = X0 + 18; R(mx, TOPY - 14, mx + 18, TOPY + 4, "#bdbfb4"); R(mx + 2, TOPY - 12, mx + 16, TOPY - 2, "#2c4a4c")
            R(mx + 3, TOPY - 11, mx + 15, TOPY - 9, "#6fc3bc"); R(mx + 3, TOPY - 7, mx + 12, TOPY - 6, "#4fa39c")
            R(mx - 4, TOPY + 6, mx + 22, TOPY + 10, "#d2d3c8")                                 # teclado
            self.high |= {(x + i, y - 1) for i in range(w)}
        else:                                                                           # impresoras y papeles
            for px in range(X0 + 6, X1 - 18, 26):
                R(px, TOPY - 6, px + 18, TOPY + 6, "#c9cbc0"); R(px, TOPY - 6, px + 18, TOPY - 5, "#e1e2d8"); R(px + 3, TOPY - 2, px + 15, TOPY, "#3a3f3c")
                R(px + 4, TOPY - 10, px + 14, TOPY - 6, "#f0eee4")
        self.block(x, y, w, 2)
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

# =============================== ALMACEN OESTE (puerta 1, mapa 84) ===============================
# 12x10: suelo x1..10, filas 2..8; salida: felpudo en (5-6, 8). Fondo: cajas de madera (izquierda), taquillas (centro),
# estanteria de proyectiles (derecha); en el suelo, cajas de municion. Objetos (eventos): Caja de carton A (3, 7) y chaff (9, 6).
w = Room(12, 10)
w.floor(1, 2, 10, 8); w.shell(1, 2, 10, 8, (5, 6))
w.wood_crates(1, 3, 2, 2); w.wood_crates(1, 6, 1, 1, stack=1)
w.lockers(5, 2, 3)
w.shelf(8, 2, 3, goods="shells")
w.ammo_boxes(6, 6, 2, n=1)                                                       # la de la izquierda es un cofre (evento chest_ammo)
w.block(4, 6, 2, 1); w.shadow(4 * A + 1, 7 * A - 1, 6 * A - 1)
w.save("hangar_store_w", "Shadow Moses Hangar Store W")

# =============================== ALMACEN DE MUNICIONES (puerta 2, mapa 85) ===============================
# 14x11 (MGS1, "1F munitions storage"): estanterias al fondo (municion a la izquierda, proyectiles a la derecha), el
# cartel de "Prohibido fumar" y en medio pilas grandes de cajas de madera. Suelo x1..12, filas 2..9; salida: felpudo en
# (6-7, 9). Objeto (evento): el silenciador (12, 8).
e = Room(14, 11)
e.floor(1, 2, 12, 9); e.shell(1, 2, 12, 9, (6, 7))
e.sign(2 * A + 2, 7, "PROHIBIDO FUMAR"); e.sign(8 * A + 6, 7, "PROHIBIDO FUMAR")
e.shelf(1, 2, 3, goods="ammo"); e.shelf(10, 2, 3, goods="shells")
e.wood_crates(4, 3, 2, 2); e.wood_crates(7, 4, 2, 2)
e.wood_crates(4, 6, 1, 1, stack=1); e.wood_crates(10, 6, 1, 2, stack=2)
e.save("hangar_store_e", "Shadow Moses Hangar Store E")
