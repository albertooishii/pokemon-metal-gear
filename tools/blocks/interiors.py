#!/usr/bin/env python3
"""Interiores del Helipuerto con BLOQUES y la luz de B/N (luz de arriba, caras que miran hacia abajo en sombra,
sombras al suelo, nada negro, colores apagados de MGS):
  - camion (mapa 79): caja de carga con lona y costillas; se baja por la trasera abierta (abajo)
  - almacen (mapa 80): bloque de contenedores por dentro, con contenedores apilados, cajas, una papelera y una caja de
    carton (como en MGS1); se sale por abajo, alineado con la puerta de fuera
Salida en work/blocks/: <nombre>.json, tileset y vista previa. Uso: python3 tools/blocks/interiors.py"""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng
sys.path.insert(0, "tools/blocks")
from papelera import bw_bin

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

class Room:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.AW, self.AH = W * A, H * A
        self.G = np.zeros((self.AH, self.AW, 3), np.uint8); self.G[:] = hexc("#0b0e14")   # fuera: oscuridad (no negro puro)
        self.obj = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.obj)
        self.blocked = set(); self.walk = set()
    def R(self, x0, y0, x1, y1, c):
        c = (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
        if c[3] == 255: self.d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: self.obj.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    def floor(self, x0, y0, x1, y1, tex):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = tex[(y % 4) * A:(y % 4 + 1) * A, (x % 4) * A:(x % 4 + 1) * A]
                self.walk.add((x, y))
    def block(self, x, y, w, h): self.blocked |= {(x + i, y + j) for i in range(w) for j in range(h)}
    def shadow(self, x, y, w, h, off=(1, 6)):             # sombra del objeto en el suelo, hacia abajo
        X0, Y0, X1, Y1 = x * A + off[0], (y + h) * A, (x + w) * A + off[0], (y + h) * A + off[1]
        self.R(X0, Y0, X1, Y1, (8, 12, 22, 105)); self.R(X0, Y1, X1, Y1 + 2, (8, 12, 22, 50))
    def metal_crate(self, x, y, w, h):                   # caja metalica: tapa (techo, con luz) / canto / frente (pared, en sombra)
        R = self.R; px, py, pw, ph = x * A + 1, y * A + 1, x * A + w * A - 1, y * A + h * A - 1
        self.shadow(x, y, w, h)
        top = int((ph - py) * 0.45); fr = py + top
        R(px, py, pw, fr, "#98a4a2"); R(px + 2, py + 2, pw - 2, py + 3, "#b9c4c2")
        R(px, fr, pw, fr + 2, "#c7d1cf")
        for k, yy in enumerate(range(fr + 2, ph)):
            f = k / max(1, ph - fr - 3); R(px, yy, pw, yy + 1, tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc("#6b7674"), hexc("#454e4c"))))
        for xx in range(px + 3, pw - 2, 4): R(xx, fr + 3, xx + 1, ph - 3, (30, 36, 35, 70))
        cx = (px + pw) // 2; R(cx - 4, fr + 4, cx + 4, fr + 7, "#9aa5a3")
        R(px, ph - 2, pw, ph, "#2e3534"); self.d.rectangle((px, py, pw - 1, ph - 1), outline=hexc("#252b2a") + (255,))
        self.block(x, y, w, h)
    def save(self, name):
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
                at = (0, 0, 0) if (x, y) in self.walk and (x, y) not in self.blocked else (15, 0, 0)
                layers[0][y][x] = add(self.G[y * A:(y + 1) * A, x * A:(x + 1) * A], at)
                t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if t[..., 3].any(): layers[2][y][x] = add(t, at)
        cols = 8; rows = (len(tiles) + cols - 1) // cols
        ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
        for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
        tsname = f"Shadow Moses {name.capitalize()} Blocks"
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

# =============================== CAMIONES (mapas 79 y 93) ===============================
# 10x12: caja de carga (suelo de chapa x2..7, filas 2..9: seis de ancho para que la salida quede centrada), lona
# alrededor y la trasera abierta abajo. Como en Pokemon: el porton es fino (media casilla), debajo ya es negro, y la
# salida (dos de ancho, x4-5, centrada) es el borde de la rampa, mitad dentro mitad fuera; se sale pulsando abajo.
# El del helipuerto y el del almacen de cabezas nucleares son el mismo camion (truck_art.py; por dentro, el mismo mapa: camiones.rb)
def truck_shell():
    t = Room(10, 12); R = t.R
    PLATE = ramp("#545c63", "#5b636b", "#626b73")[dither_levels(0.3 + periodic(64, 81, ((8, 1.0), (2, 0.3))) * 0.4, 3, 0.25)].copy()
    for g in range(0, 64, 16): PLATE[:, g] = hexc("#454c53"); PLATE[:, g + 1] = hexc("#6f7880")      # chapa con juntas
    for yy in range(4, 64, 8):
        for xx in range(4, 64, 8): PLATE[yy, xx] = hexc("#79828a")                                # remaches
    t.floor(2, 2, 7, 9, PLATE)
    TARP, TARP_L, TARP_D = "#4c5545", "#626c58", "#363d31"
    AW, AH = t.AW, t.AH
    BOT = 10 * A + 8                                                                             # borde de abajo (porton fino)
    # lona del fondo (cabina detras): costillas verticales, se ve de frente; mas oscura abajo
    R(1 * A, 0, 9 * A, 2 * A, TARP)
    for xx in range(1 * A, 9 * A, 8): R(xx, 2, xx + 2, 2 * A - 4, TARP_L); R(xx + 2, 2, xx + 3, 2 * A - 4, TARP_D)
    R(1 * A, 0, 9 * A, 3, TARP_L); R(1 * A, 2 * A - 6, 9 * A, 2 * A, "#2c3228")
    R(5 * A - 20, 6, 5 * A + 20, 18, "#20262d"); R(5 * A - 20, 6, 5 * A + 20, 8, "#3a4652")       # ventanilla a la cabina (centrada)
    # lonas laterales: vistas desde arriba (costillas horizontales), cara interior en sombra; acaban en el borde fino
    for x0 in (1, 8):
        R(x0 * A, 2 * A, (x0 + 1) * A, BOT, TARP)
        for yy in range(2 * A + 4, BOT - 4, 12): R(x0 * A, yy, (x0 + 1) * A, yy + 2, TARP_L)
        if x0 == 1: R(2 * A - 3, 2 * A, 2 * A, BOT, "#2c3228")                                     # borde interior en sombra
        else: R(8 * A, 2 * A, 8 * A + 3, BOT, "#2c3228")
        R(x0 * A, BOT - 1, (x0 + 1) * A, BOT, "#2a3024")
        t.block(x0, 0, 1, 11)
    t.block(1, 0, 8, 2)
    R(2 * A, 2 * A, 8 * A, 2 * A + 5, (8, 12, 22, 110))                                          # sombra de la lona del fondo
    # porton de la trasera: fino, a los lados de la salida; lo que da fuera del mapa, negro
    for x0_, x1_ in ((2 * A, 4 * A), (6 * A, 8 * A)):
        R(x0_, 10 * A, x1_, BOT, "#3d4536"); R(x0_, 10 * A, x1_, 10 * A + 2, "#56604c"); R(x0_, BOT - 1, x1_, BOT, "#2a3024")
    R(4 * A - 2, 10 * A, 4 * A, BOT, "#2a3024"); R(6 * A, 10 * A, 6 * A + 2, BOT, "#2a3024")       # cantos del hueco
    t.block(2, 10, 6, 1)
    # rampa de acero (dos de ancho, centrada): mitad dentro, mitad en el hueco, como los felpudos
    RY0, RY1 = 9 * A + 8, BOT
    for k in range(RY1 - RY0): R(4 * A + 1, RY0 + k, 6 * A - 1, RY0 + k + 1, tuple(int(v * (1 - k / 40)) for v in hexc("#8d969e")))
    R(4 * A + 1, RY0, 6 * A - 1, RY0 + 1, "#b1b9c0"); R(4 * A + 1, RY0, 4 * A + 2, RY1, "#b1b9c0"); R(6 * A - 2, RY0, 6 * A - 1, RY1, "#5b636b")
    for yy in range(RY0 + 4, RY1 - 1, 4): R(4 * A + 3, yy, 6 * A - 3, yy + 1, "#737c84")      # estrias
    R(4 * A + 1, RY1 - 1, 6 * A - 1, RY1, "#3d444b")
    return t
def drums(t, cells):                                                                          # bidones de agua (gris verdoso)
    for (bx, by) in cells:
        X0, Y0 = bx * A + 3, by * A + 2; t.shadow(bx, by, 1, 1, (1, 4))
        t.d.ellipse((X0, Y0 + 8, X0 + 10, Y0 + 13), fill=hexc("#4a5650") + (255,)); t.R(X0, Y0 + 3, X0 + 11, Y0 + 11, "#5d6c64")
        t.d.ellipse((X0, Y0, X0 + 10, Y0 + 6), fill=hexc("#8fa198") + (255,), outline=hexc("#2e3632") + (255,))
        t.block(bx, by, 1, 1)
# cajas metalicas y bidones de agua; la SOCOM (Poke Balls, evento en (4, 2)) en el centro del fondo y la municion (Super Balls, en (7, 5))
t = truck_shell()
t.metal_crate(2, 2, 2, 2); t.metal_crate(7, 6, 1, 2); t.metal_crate(2, 7, 1, 2); drums(t, ((7, 2), (7, 3)))
t.save("truck")

# =============================== ALMACEN (mapa 80) ===============================
# 10x9: por dentro el mismo bloque de 8 de ancho que fuera (suelo x1..8, filas 2..7). Salida: felpudo de dos de ancho en
# (4-5, 7).
s = Room(10, 10); R = s.R                                  # salida: felpudo en (4-5, 7), se sale pulsando abajo
CONCF = ramp("#41474f", "#464d56", "#4b525c")[dither_levels(0.3 + periodic(64, 91, ((9, 1.0), (3, 0.3))) * 0.4, 3, 0.25)].copy()
for g in (0, 32): CONCF[:, g] = hexc("#363c44"); CONCF[g, :] = hexc("#363c44"); CONCF[1:, g + 1] = hexc("#525a64"); CONCF[g + 1, 1:] = hexc("#525a64")
s.floor(1, 2, 8, 7, CONCF)
def container_wall(X0, Y0, X1, Y1, lit):                   # pared de contenedores vista de frente (costillas), en sombra si no da la luz
    base, rib, hi = (("#46514b", "#3d4742", "#5f6c65") if lit else ("#3a433e", "#323a36", "#4c5751"))
    R(X0, Y0, X1, Y1, base)
    for xx in range(X0 + 2, X1 - 1, 3): R(xx, Y0 + 2, xx + 1, Y1 - 2, rib)
    for cx in range(X0, X1, 64): R(cx, Y0, cx + 1, Y1, "#232826")
    R(X0, Y0, X1, Y0 + 2, hi); R(X0, Y1 - 3, X1, Y1, "#262b29")
# pared del fondo: dos contenedores de alto (el de abajo mas en sombra)
container_wall(0, 0, 10 * A, A, True); container_wall(0, A, 10 * A, 2 * A, False)
R(A, 2 * A, 9 * A, 2 * A + 5, (8, 12, 22, 115))
# paredes laterales: contenedores vistos desde arriba (techo con chapa)
for x0 in (0, 9):
    R(x0 * A, 0, (x0 + 1) * A, 8 * A + 8, "#46514b")
    for yy in range(3, 8 * A + 8, 3): R(x0 * A, yy, (x0 + 1) * A, yy + 1, "#3d4742")
    R(x0 * A + (A - 3 if x0 == 0 else 0), 2 * A, x0 * A + (A if x0 == 0 else 3), 8 * A + 8, "#2c3330")
    R(x0 * A, 8 * A + 7, (x0 + 1) * A, 8 * A + 8, "#2c3330")
    s.block(x0, 0, 1, 9)
s.block(1, 0, 8, 2)
# pared de abajo: frente de contenedores desde dentro (solo se ve su canto). Como en Pokemon, la salida es el felpudo
# de la ultima fila de suelo; justo debajo ya se ve el negro de fuera (la pared lo rodea) y se sale pulsando abajo
# (pared fina: media casilla; lo que da fuera del mapa, negro)
for x0_, x1_ in ((A, 4 * A), (6 * A, 9 * A)):
    R(x0_, 8 * A, x1_, 8 * A + 8, "#46514b"); R(x0_, 8 * A, x1_, 8 * A + 2, "#5f6c65"); R(x0_, 8 * A + 7, x1_, 8 * A + 8, "#2c3330")
R(4 * A - 2, 8 * A, 4 * A, 8 * A + 8, "#2c3330"); R(6 * A, 8 * A, 6 * A + 2, 8 * A + 8, "#2c3330")   # cantos del hueco, en sombra
s.block(1, 8, 8, 1)
MX0, MY0, MX1, MY1 = 4 * A + 1, 7 * A + 8, 6 * A - 1, 8 * A + 8                    # felpudo de salida, dos de ancho: mitad dentro, mitad en el hueco
R(MX0, MY0, MX1, MY1, "#8a8f7e"); R(MX0 + 2, MY0 + 2, MX1 - 2, MY1 - 2, "#a3a893")
for yy in range(MY0 + 4, MY1 - 3, 3): R(MX0 + 3, yy, MX1 - 3, yy + 1, "#8e937f")
R(MX0, MY1 - 2, MX1, MY1, "#62675a")
# dentro: contenedores apilados a la izquierda y otro a la derecha (como en MGS1), cajas, una papelera y una caja de carton
def inner_container(x, y, w, h):
    X0, Y0, X1, Y1 = x * A, y * A, (x + w) * A, (y + h) * A; fr = Y1 - 14
    s.shadow(x, y, w, h)
    R(X0, Y0, X1, fr, "#46514b")
    for xx in range(X0 + 3, X1 - 2, 3): R(xx, Y0 + 3, xx + 1, fr - 2, "#3d4742")
    R(X0, Y0, X1, Y0 + 2, "#5f6c65"); R(X0, fr - 2, X1, fr, "#323a36")
    container_wall(X0, fr, X1, Y1, False)
    s.d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#1d211f") + (255,)); s.block(x, y, w, h)
inner_container(1, 2, 2, 3)
inner_container(7, 2, 2, 2)
s.metal_crate(7, 5, 2, 2)
# papelera (la de B/N, como las del Sotano B1: tools/blocks/papelera.py), contra el fondo
BIN = bw_bin(); bb = BIN.getbbox(); bx = 3 * A + (A - (bb[2] - bb[0])) // 2 - bb[0]; by = 3 * A - 1 - bb[3]
R(bx + bb[0], by + bb[3] - 2, bx + bb[2], by + bb[3] + 1, (8, 12, 22, 95))          # sombra justo debajo
s.obj.alpha_composite(BIN, (bx, by)); s.block(3, 2, 1, 1)
# caja de carton (la de Snake en MGS1)
X0, Y0 = 1 * A + 1, 6 * A + 1; s.shadow(1, 6, 1, 1, (1, 4))
R(X0, Y0, X0 + 14, Y0 + 6, "#c79a5e"); R(X0, Y0 + 6, X0 + 14, Y0 + 14, "#9c7444"); R(X0 + 6, Y0, X0 + 8, Y0 + 6, "#a8834e")
R(X0, Y0 + 12, X0 + 14, Y0 + 14, "#6f5030"); s.d.rectangle((X0, Y0, X0 + 13, Y0 + 13), outline=hexc("#4d341d") + (255,)); s.block(1, 6, 1, 1)
s.save("store")

# =============================== CARPA MEDICA (mapa 81) ===============================
# 9x10: lona por dentro, tarima de madera (suelo x1..7, filas 2..7). PC de Pokemon B/N (tileset Gen 5
# de Akizakura16, Shiney570 y UltimoSpriter, reducido a x1 sin perder pixeles), el catre donde se cura al equipo y el maletin del Vial.
# Salida: felpudo en (4-5, 7), se sale pulsando abajo. La misma carpa, en el +4 de la Torre B (mapa 107).
def bw_asset(name):                                         # el arte de B/N ya va a x2: se toma un pixel de cada bloque de 2x2
    return Image.fromarray(np.asarray(Image.open(f"referencias/bw_tilesets/{name}.png").convert("RGBA"))[::2, ::2].copy())
def tent(name, vial_case=True):                              # (vial_case: con el sitio del maletin del Vial; sin el, la de la Torre B,
                                                            #   con el Vial extra en una Poke Ball)
    c = Room(9, 10); R = c.R
    def foot_shadow(x0, y, x1, h=4):                             # sombra pegada a la base del objeto, de bordes suaves
        m = Image.new("RGBA", (x1 - x0 + 4, h + 2), (0, 0, 0, 0)); md = ImageDraw.Draw(m)
        md.rounded_rectangle((0, 0, x1 - x0 + 3, h + 1), 3, fill=(8, 12, 22, 50)); md.rounded_rectangle((1, 0, x1 - x0 + 2, h), 2, fill=(8, 12, 22, 105))
        c.obj.alpha_composite(m, (x0, y))
    PLANK = np.zeros((64, 64, 3), np.uint8)
    n = dither_levels(0.3 + periodic(64, 95, ((6, 1.0), (2, 0.3))) * 0.4, 3, 0.25)
    for yy in range(64):
        k = yy // 8; base = ramp("#6c6453", "#6f6757", "#736b5b") if k % 2 else ramp("#696251", "#6c6555", "#706858")
        PLANK[yy] = base[n[yy]]
        if yy % 8 == 7: PLANK[yy] = hexc("#575043")
        if yy % 8 == 0: PLANK[yy] = hexc("#7a7264")
    for k in range(0, 8, 2):                                    # alguna testa, al tresbolillo
        x = (k * 19 + 40) % 64; PLANK[k * 8 + 1:k * 8 + 7, x] = hexc("#5c5546")
    c.floor(1, 2, 7, 7, PLANK)
    CANVAS, CANVAS_L, CANVAS_D = "#5d6449", "#6c7356", "#454b35"
    # lona del fondo vista de frente: arriba el faldon del tejado por dentro (en sombra), abajo la pared; postes de madera
    for k, yy in enumerate(range(0, A)): R(0, yy, 9 * A, yy + 1, tuple(int(a * (1 - k / 16) + b * k / 16) for a, b in zip(hexc("#3a3f2d"), hexc("#4a503a"))))
    R(0, A - 2, 9 * A, A, "#2f3324"); R(0, A, 9 * A, 2 * A, CANVAS)
    for fx in range(8, 9 * A, 16): R(fx, A + 1, fx + 3, 2 * A - 3, CANVAS_L); R(fx + 3, A + 1, fx + 4, 2 * A - 3, CANVAS_D)   # pliegues
    R(0, 2 * A - 4, 9 * A, 2 * A, CANVAS_D)
    for px_ in (A + 2, 8 * A - 5):                              # postes de las esquinas
        R(px_, 0, px_ + 3, 2 * A, "#7a6a50"); R(px_, 0, px_ + 1, 2 * A, "#94836a"); R(px_ + 2, 0, px_ + 3, 2 * A, "#54483a")
    R(A, 2 * A, 8 * A, 2 * A + 5, (8, 12, 22, 110))                                            # sombra de la pared del fondo
    # bandera con la cruz roja en el fondo
    BX, BY = 4 * A + 1, 3
    R(BX - 1, BY - 1, BX + 15, BY + 14, "#8f9276"); R(BX, BY, BX + 14, BY + 13, "#d9d7c8"); R(BX, BY + 12, BX + 14, BY + 13, "#b9b7a6")
    R(BX + 6, BY + 2, BX + 9, BY + 11, "#a3423a"); R(BX + 2, BY + 5, BX + 13, BY + 8, "#a3423a"); R(BX + 6, BY + 10, BX + 9, BY + 11, "#7a2f2a")
    # lonas laterales vistas desde arriba (faldon por dentro), borde interior en sombra
    for x0 in (0, 8):
        R(x0 * A, 2 * A, (x0 + 1) * A, 8 * A + 8, CANVAS)
        for yy in range(2 * A + 6, 8 * A + 2, 14): R(x0 * A, yy, (x0 + 1) * A, yy + 2, CANVAS_L); R(x0 * A, yy + 2, (x0 + 1) * A, yy + 3, CANVAS_D)
        R(x0 * A + (A - 3 if x0 == 0 else 0), 2 * A, x0 * A + (A if x0 == 0 else 3), 8 * A + 8, "#363b2a")
        R(x0 * A, 8 * A + 7, (x0 + 1) * A, 8 * A + 8, CANVAS_D)
        c.block(x0, 0, 1, 10)
    c.block(1, 0, 7, 2)
    # lona de abajo (solo se ve su canto) con la entrada abierta y sus solapas recogidas a los lados. Como en Pokemon, la
    # salida es el felpudo de la ultima fila de suelo; justo debajo ya se ve el negro de fuera y se sale pulsando abajo
    # (lona fina: media casilla; lo que da fuera del mapa, negro)
    for x0_, x1_ in ((A, 4 * A), (6 * A, 8 * A)):
        R(x0_, 8 * A, x1_, 8 * A + 8, CANVAS); R(x0_, 8 * A, x1_, 8 * A + 2, CANVAS_L); R(x0_, 8 * A + 7, x1_, 8 * A + 8, CANVAS_D)
    for fx in (4 * A - 3, 6 * A): R(fx, 8 * A, fx + 3, 8 * A + 8, "#7e8664"); R(fx + (2 if fx < 4 * A else 0), 8 * A, fx + (3 if fx < 4 * A else 1), 8 * A + 8, "#4e543c")
    c.block(1, 8, 7, 1)
    MX0, MY0, MX1, MY1 = 4 * A + 1, 7 * A + 8, 6 * A - 1, 8 * A + 8                    # felpudo de salida, dos de ancho: mitad dentro, mitad en el hueco
    R(MX0, MY0, MX1, MY1, "#8a8f7e"); R(MX0 + 2, MY0 + 2, MX1 - 2, MY1 - 2, "#a3a893")
    for yy in range(MY0 + 4, MY1 - 3, 3): R(MX0 + 3, yy, MX1 - 3, yy + 1, "#8e937f")
    R(MX0, MY1 - 2, MX1, MY1, "#62675a")
    # PC (B/N) en (6, 2)
    pc = bw_asset("bw_pc"); px_, py_ = 6 * A + (A - pc.width) // 2, 3 * A - 1 - pc.height
    foot_shadow(px_ + 4, 3 * A - 3, px_ + 13, 3)
    c.obj.alpha_composite(pc, (px_, py_)); c.block(6, 2, 1, 1)
    # el maletin del Vial (evento chest_vial en (4, 2), la caja centrada bajo la cruz roja: asoma media casilla a cada lado)
    if vial_case: foot_shadow(4 * A - 7, 3 * A - 2, 5 * A + 6, 4); c.block(3, 2, 3, 1)
    # catre militar plegable (referencias/catre_militar.webp; aqui se cura al equipo), en horizontal y pegado a la esquina,
    # en 3/4: lona verde oliva (luz arriba, cede en el centro) cuyo costado en sombra envuelve el larguero, barras de aluminio
    # en los extremos, manta enrollada a los pies y tres aspas de patas vistas de lado (como de verdad: la pata de delante
    # entera y la de atras, mas corta, asomando detras), con el hueco en sombra y su sombra en el suelo.
    def camp_cot():
        W, H = 32, 24; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        def C(c): return hexc(c) + (255,) if isinstance(c, str) else c
        def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=C(c))
        X0, X1 = 2, 30; Y0, TOPB, FB, Y1 = 2, 10, 14, 22                   # lona arriba / costado de la lona / suelo
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle((X0, Y1 - 3, X1, Y1 + 1), 2, fill=(8, 12, 22, 70)); sd.rectangle((X0 + 2, FB, X1 - 3, Y1 - 1), fill=(8, 12, 22, 110))
        im.alpha_composite(sh)
        MET, MET_L, MET_D = "#9ba4a9", "#c6cdd0", "#6b7479"
        XM = (X0 + X1) // 2
        for lx in (X0 + 1, XM - 1, X1 - 4):
            R(lx + 2, FB, lx + 3, Y1 - 5, "#5d666b"); R(lx + 1, Y1 - 6, lx + 4, Y1 - 5, "#4a5156")   # pata de atras y su pie
            R(lx, FB - 1, lx + 2, Y1, MET); R(lx, FB - 1, lx + 1, Y1, MET_L)                        # pata de delante
            R(lx - 1, Y1 - 1, lx + 3, Y1, "#4a5156")                                                 # pie
            R(lx, FB + 1, lx + 3, FB + 2, MET_D)                                                    # cruce del aspa
        for k in range(Y0, TOPB):                                                                    # lona: mas clara arriba
            f = (k - Y0) / (TOPB - Y0); R(X0, k, X1, k + 1, tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc("#929b74"), hexc("#757e59"))) + (255,))
        R(X0 + 6, Y0 + 3, X1 - 6, Y0 + 6, "#7f8862"); R(X0 + 8, Y0 + 4, X1 - 8, Y0 + 5, "#78815c")   # la lona cede en el centro
        R(X0, TOPB, X1, FB, "#5f684a"); R(X0, TOPB, X1, TOPB + 1, "#6e7756"); R(X0, FB - 1, X1, FB, "#4b5339")   # costado
        R(X0 + 3, FB, X1 - 3, FB + 1, MET_D)                                                        # larguero bajo la lona
        for ex in (X0 - 1, X1 - 1):                                                                  # barras de los extremos
            R(ex, Y0 + 1, ex + 2, FB, MET); R(ex, Y0 + 1, ex + 1, FB, MET_L); R(ex, FB - 1, ex + 2, FB, MET_D)
        R(X1 - 9, Y0 + 1, X1 - 3, TOPB + 2, "#6a6f55"); R(X1 - 9, Y0 + 1, X1 - 3, Y0 + 3, "#858b6c"); R(X1 - 9, TOPB, X1 - 3, TOPB + 2, "#535842")   # manta
        for xx in (X1 - 7, X1 - 5): R(xx, Y0 + 1, xx + 1, TOPB + 2, "#5b6049")
        d.line((X0, Y0 - 1, X1 - 1, Y0 - 1), fill=C("#3c4232"))                                     # contorno (oliva oscuro)
        for ex in (X0 - 2, X1 + 1): d.line((ex, Y0 + 1, ex, FB - 1), fill=C("#3c4232"))
        d.point((X0 - 1, Y0), fill=C("#3c4232")); d.point((X1, Y0), fill=C("#3c4232"))
        return im
    c.obj.alpha_composite(camp_cot(), (A, 2 * A - 1)); c.block(1, 2, 2, 1)                         # contra la lona del fondo y la izquierda;
    # solo bloquea la fila de la lona: las patas quedan en la de abajo y Snake se pone delante (tapandolas)
    c.save(name)
tent("tent")
tent("torreb_carpa", vial_case=False)                       # (la del +4 de la Torre B: torreB_events.rb)
