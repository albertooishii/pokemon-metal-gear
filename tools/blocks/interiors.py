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
import caja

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
        self.front = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0))     # lo que tapa a quien pasa por detras (capa 1, con prioridad pri)
        self.pri = {}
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
    def metal_crate(self, x, y, w, h):                   # caja metalica (caja.py), con su sombra
        self.shadow(x, y, w, h)
        caja.metal_crate(self.R, lambda x0, y0, x1, y1, c: self.d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=hexc(c) + (255,)),
                         x * A + 1, y * A + 1, x * A + w * A - 1, y * A + h * A - 1)
        self.block(x, y, w, h)
    def save(self, name):
        tiles, attrs, index = [], [], {}
        def add(t, at):
            if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
            if not t[..., 3].any(): return -1
            k = (t.tobytes(), at)
            if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(at)
            return index[k]
        OBJ = np.asarray(self.obj); FRONT = np.asarray(self.front)
        layers = [[[-1] * self.W for _ in range(self.H)] for _ in range(3)]
        for y in range(self.H):
            for x in range(self.W):
                at = (0, 0, 0) if (x, y) in self.walk and (x, y) not in self.blocked else (15, 0, 0)
                layers[0][y][x] = add(self.G[y * A:(y + 1) * A, x * A:(x + 1) * A], at)
                t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if t[..., 3].any(): layers[2][y][x] = add(t, at)
                t = FRONT[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if t[..., 3].any(): layers[1][y][x] = add(t, (0, self.pri.get((x, y), 1), 0))   # (no bloquea: tapa)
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
# =============================== LAS CARPAS DEL CAMPAMENTO DE LA UNIDAD (isla Akun, laderas: el autor) ===============================
# la misma carpa por dentro, con otros muebles: la de mando del General Hardwick y el barracon de sus soldados. Muebles en 3/4 (tapa con luz,
# frente en sombra, su sombra al suelo), en los colores apagados de MGS y con alguna luz (el farol de la radio, la estufa)
def warm_halo(c, cx, cy, r, a=60):                               # halo de luz calida (el farol, la estufa)
    m = Image.new("RGBA", (2 * r + 1, 2 * r + 1), (0, 0, 0, 0)); md = ImageDraw.Draw(m)
    for k in range(r, 0, -2): md.ellipse((r - k, r - k, r + k, r + k), fill=(255, 214, 140, int(a * (1 - k / r) ** 1.5)))
    c.obj.alpha_composite(m, (cx - r, cy - r))
def _lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
def box3d(c, R, X0, Y0, X1, Y1, top_h, top, top_hi, front0, front1, side, edge):
    """una caja en 3/4: la tapa con luz (top_h px, su canto de arriba mas claro), el frente que se oscurece hacia abajo, el costado derecho
    en sombra, el pliegue entre tapa y frente y el contorno en un tono oscuro de ella (nada negro)"""
    R(X0, Y0, X1, Y0 + top_h, top); R(X0, Y0, X1, Y0 + 1, top_hi)
    n = max(1, Y1 - Y0 - top_h)
    for k in range(n): R(X0, Y0 + top_h + k, X1, Y0 + top_h + k + 1, _lerp(front0, front1, k / n))
    R(X0, Y0 + top_h, X1, Y0 + top_h + 1, _lerp(front0, edge, 0.5)); R(X1 - 2, Y0 + top_h, X1, Y1, side)
    c.d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc(edge) + (255,))
def tent_mando(c, R, foot_shadow, camp_cot):
    C = lambda h: hexc(h) + (255,)
    # en la lona del fondo, el tablero (con su grosor y su sombra en la lona) con el mapa de la isla clavado y la ficha de Solid Snake
    BX0, BY0, BX1, BY1 = 2 * A + 4, 4, 5 * A + 12, 27
    R(BX0 + 2, BY1 + 1, BX1 + 3, BY1 + 4, (20, 24, 16, 90)); R(BX1 + 1, BY0 + 3, BX1 + 3, BY1 + 1, (20, 24, 16, 80))   # su sombra en la lona
    R(BX0 - 1, BY0 - 1, BX1 + 1, BY1 + 2, "#4e4532"); R(BX0, BY0, BX1, BY1, "#6f6044")
    R(BX0 - 1, BY0 - 1, BX1 + 1, BY0, "#8f7f5c"); R(BX0 - 1, BY0, BX0, BY1 + 1, "#7e6f50")               # cantos con luz (arriba, izquierda)
    R(BX0 - 1, BY1, BX1 + 1, BY1 + 2, "#3e3727"); R(BX1, BY0, BX1 + 1, BY1 + 1, "#463e2d")               # y en sombra (abajo, derecha)
    MX0, MY0, MX1, MY1 = BX0 + 3, BY0 + 3, BX0 + 32, BY1 - 3            # el mapa: la isla, su volcan y la cima marcada en rojo
    R(MX0 + 1, MY0 + 1, MX1 + 1, MY1 + 1, (30, 26, 18, 110))
    R(MX0, MY0, MX1, MY1, "#d6cfb0"); R(MX0, MY1 - 1, MX1, MY1, "#b4ad91"); R(MX1 - 1, MY0, MX1, MY1, "#c2bb9f")
    c.d.polygon([(MX0 + 4, MY0 + 9), (MX0 + 8, MY0 + 4), (MX0 + 15, MY0 + 2), (MX0 + 23, MY0 + 4), (MX0 + 26, MY0 + 10), (MX0 + 22, MY0 + 15),
                 (MX0 + 13, MY0 + 16), (MX0 + 6, MY0 + 14)], fill=C("#9aa286"), outline=C("#6f775d"))
    c.d.polygon([(MX0 + 15, MY0 + 4), (MX0 + 19, MY0 + 10), (MX0 + 11, MY0 + 10)], fill=C("#8a8478"))
    R(MX0 + 15, MY0 + 4, MX0 + 17, MY0 + 10, "#77726a")
    R(MX0 + 14, MY0 + 5, MX0 + 16, MY0 + 6, "#a3423a"); R(MX0 + 13, MY0 + 4, MX0 + 14, MY0 + 5, "#a3423a"); R(MX0 + 16, MY0 + 6, MX0 + 17, MY0 + 7, "#a3423a")
    for px_, py_ in ((MX0 + 9, MY0 + 12), (MX0 + 20, MY0 + 13), (MX0 + 7, MY0 + 7)): R(px_, py_, px_ + 2, py_ + 2, "#4d5a6e")   # las patrullas
    for px_ in (MX0 + 1, MX1 - 2): R(px_, MY0 + 1, px_ + 2, MY0 + 3, "#a3423a"); R(px_, MY0 + 1, px_ + 1, MY0 + 2, "#d46a5e")   # chinchetas
    FX0, FY0, FX1, FY1 = BX0 + 35, BY0 + 3, BX1 - 3, BY1 - 5            # la ficha: foto, lineas y el sello rojo
    R(FX0 + 1, FY0 + 1, FX1 + 1, FY1 + 1, (30, 26, 18, 110))
    R(FX0, FY0, FX1, FY1, "#e2ddc9"); R(FX0, FY1 - 1, FX1, FY1, "#bdb8a3"); R(FX1 - 1, FY0, FX1, FY1, "#cdc8b3")
    R(FX0 + 2, FY0 + 2, FX0 + 8, FY0 + 9, "#7d8590"); R(FX0 + 4, FY0 + 3, FX0 + 7, FY0 + 6, "#4f5660"); R(FX0 + 3, FY0 + 6, FX0 + 8, FY0 + 9, "#4f5660")
    for yy in (FY0 + 3, FY0 + 6, FY0 + 9, FY0 + 12): R(FX0 + 10 if yy < FY0 + 10 else FX0 + 2, yy, FX1 - 2, yy + 1, "#8f8a78")
    R(FX1 - 7, FY1 - 6, FX1 - 2, FY1 - 3, "#a3423a"); R(FX0 + 5, FY0, FX0 + 7, FY0 + 2, "#c9b448")
    # la radio de campana y el farol encendido, sobre dos cajas metalicas, contra el fondo a la derecha
    c.metal_crate(6, 2, 2, 1)
    RX0, RY0, RX1, RY1 = 6 * A + 1, 2 * A - 10, 6 * A + 15, 2 * A + 4
    R(RX0 + 2, RY1, RX1 + 2, RY1 + 3, (12, 16, 24, 110))                                                  # su sombra en la caja
    box3d(c, R, RX0, RY0, RX1, RY1, 4, "#7a8259", "#959d71", "#5b6241", "#454b31", "#3a3f2a", "#30351f")
    R(RX0 + 2, RY0 + 6, RX1 - 4, RY0 + 9, "#2b2f21"); R(RX0 + 3, RY0 + 7, RX1 - 5, RY0 + 8, "#b8c39a")       # el dial, hundido, arriba
    R(RX0 + 6, RY0 + 7, RX0 + 7, RY0 + 8, "#d26a3a")                                                      # su aguja
    for kx in (RX0 + 2, RX0 + 5):                                                                         # los mandos, abajo a la izquierda
        R(kx, RY0 + 11, kx + 2, RY0 + 13, "#2b2f21"); R(kx, RY0 + 11, kx + 1, RY0 + 12, "#9aa27c")
    for yy in (RY0 + 10, RY0 + 12): R(RX1 - 7, yy, RX1 - 3, yy + 1, "#2f3324")                           # la rejilla del altavoz
    R(RX1 - 4, RY0 + 5, RX1 - 3, RY0 + 6, "#e07a3a")                                                      # el piloto
    c.d.line((RX1 - 3, RY0, RX1, RY0 - 14), fill=C("#3a3f2d")); c.d.line((RX1 - 2, RY0, RX1 + 1, RY0 - 14), fill=C("#5a6046"))   # antena
    R(RX1, RY0 - 16, RX1 + 3, RY0 - 13, "#5a6046"); R(RX1, RY0 - 16, RX1 + 1, RY0 - 15, "#7a8259")
    R(RX0 - 2, RY1 - 2, RX0 + 3, RY1 + 2, "#2f3324"); R(RX0 - 2, RY1 - 2, RX0 + 3, RY1 - 1, "#454b35")      # el auricular
    c.d.line((RX0, RY1 + 2, RX0 + 3, RY1 + 4, RX0 + 6, RY1 + 3), fill=C("#2a2e20"))                      # y su cable
    LX = 7 * A + 4                                                                                          # el farol: base, cristal y sombrerete
    R(LX + 1, 2 * A + 3, LX + 10, 2 * A + 6, (12, 16, 24, 110))
    box3d(c, R, LX, 2 * A - 2, LX + 9, 2 * A + 4, 2, "#5e6450", "#737a63", "#4a4f40", "#3a3e31", "#33372b", "#2b2e24")
    R(LX + 1, 2 * A - 10, LX + 8, 2 * A - 2, "#e8cc78"); R(LX + 2, 2 * A - 9, LX + 4, 2 * A - 3, "#fff2c4"); R(LX + 6, 2 * A - 10, LX + 8, 2 * A - 2, "#c9a24e")
    R(LX - 1, 2 * A - 12, LX + 10, 2 * A - 10, "#5e6450"); R(LX - 1, 2 * A - 12, LX + 10, 2 * A - 11, "#737a63")
    c.d.arc((LX + 1, 2 * A - 17, LX + 8, 2 * A - 10), 180, 360, fill=C("#3a3f2d"))
    warm_halo(c, LX + 4, 2 * A - 6, 20, 75)
    # la silla plegable, detras de la mesa: marco de acero, respaldo y asiento de lona
    SX0, SX1 = 4 * A + 2, 5 * A - 2
    foot_shadow(SX0, 4 * A + 2, SX1 + 2, 3)
    for sx in (SX0 + 2, SX1 - 3): R(sx, 3 * A + 12, sx + 1, 4 * A + 2, "#4a5156")                        # patas de atras (en sombra)
    for sx in (SX0, SX1 - 1): R(sx, 3 * A, sx + 1, 4 * A + 4, "#6b7479"); R(sx, 3 * A, sx + 1, 3 * A + 1, "#9aa3a8")   # el marco
    R(SX0 + 1, 3 * A + 1, SX1 - 1, 3 * A + 7, "#5d6449"); R(SX0 + 1, 3 * A + 1, SX1 - 1, 3 * A + 2, "#6c7356"); R(SX0 + 1, 3 * A + 6, SX1 - 1, 3 * A + 7, "#454b35")
    box3d(c, R, SX0 - 1, 3 * A + 8, SX1 + 1, 3 * A + 13, 3, "#6c7356", "#7f8866", "#4e5538", "#3c412b", "#3c412b", "#353a27")   # asiento
    c.block(4, 3, 1, 1)
    # la mesa de campana: tablero de contrachapado con canto, patas de tijera (las de atras, en sombra, por el hueco); encima, la orden con su
    # sello, la carpeta roja del informe con sus papeles y una taza de cafe, cada cosa con su grosor y su sombra
    X0, X1, TOPY = 3 * A + 2, 6 * A - 2, 4 * A + 3
    foot_shadow(X0 + 2, 5 * A + 8, X1 + 3, 5)
    R(X0 + 3, TOPY + 14, X1 - 3, 5 * A + 6, (12, 16, 24, 100))                                               # el hueco de debajo
    for lx in (X0 + 5, X1 - 8): R(lx, TOPY + 14, lx + 2, 5 * A + 5, "#454b50")                              # patas de atras
    R(X0 + 6, 5 * A + 1, X1 - 6, 5 * A + 3, "#3f4549")                                                       # travesano de atras
    for lx in (X0 + 1, X1 - 4):                                                                              # patas de delante, con luz
        R(lx, TOPY + 13, lx + 3, 5 * A + 10, "#6b7479"); R(lx, TOPY + 13, lx + 1, 5 * A + 10, "#9aa3a8"); R(lx - 1, 5 * A + 9, lx + 4, 5 * A + 11, "#4a5156")
    box3d(c, R, X0, TOPY, X1, TOPY + 14, 10, "#a08f69", "#c2b18a", "#7a6c50", "#5f5440", "#52483a", "#4a4130")   # tablero y su canto
    for gx in range(X0 + 5, X1 - 3, 9): R(gx, TOPY + 2, gx + 1, TOPY + 9, "#958560")                        # vetas
    R(X0 + 3, TOPY + 2, X0 + 15, TOPY + 9, (40, 32, 20, 90)); R(X0 + 2, TOPY + 1, X0 + 14, TOPY + 8, "#e6e1cf")   # la orden y su sello
    for yy in (TOPY + 3, TOPY + 5): R(X0 + 4, yy, X0 + 11, yy + 1, "#a9a48f")
    R(X0 + 10, TOPY + 5, X0 + 13, TOPY + 8, "#b08a2e"); R(X0 + 10, TOPY + 5, X0 + 11, TOPY + 6, "#d8b456")
    R(X0 + 19, TOPY + 3, X0 + 32, TOPY + 10, (40, 32, 20, 90))                                               # la carpeta roja, con grosor
    box3d(c, R, X0 + 18, TOPY + 1, X0 + 31, TOPY + 9, 6, "#8a4239", "#a3574d", "#6a3029", "#5a2822", "#4e221d", "#47201b")
    R(X0 + 20, TOPY, X0 + 30, TOPY + 4, "#e4e0cf"); R(X0 + 21, TOPY + 1, X0 + 28, TOPY + 2, "#a9a48f")
    MX = X1 - 9                                                                                               # la taza: cilindro con su cafe
    R(MX + 1, TOPY + 7, MX + 7, TOPY + 9, (40, 32, 20, 100))
    R(MX, TOPY + 2, MX + 5, TOPY + 8, "#8d9289"); R(MX, TOPY + 2, MX + 1, TOPY + 8, "#b0b5ac"); R(MX + 4, TOPY + 2, MX + 5, TOPY + 8, "#6a6f67")
    R(MX, TOPY + 1, MX + 5, TOPY + 3, "#a9aea4"); R(MX + 1, TOPY + 2, MX + 4, TOPY + 3, "#4a3a2a")
    R(MX + 5, TOPY + 3, MX + 7, TOPY + 4, "#6f746c"); R(MX + 6, TOPY + 4, MX + 7, TOPY + 6, "#6f746c"); R(MX + 5, TOPY + 6, MX + 7, TOPY + 7, "#6f746c")
    c.block(3, 4, 3, 2)
    # dos latas de municion verde oliva, abajo a la izquierda (ahora guardan Poke Balls)
    for bx, by in ((A + 2, 5 * A + 1), (A + 17, 5 * A + 3)):
        foot_shadow(bx + 1, by + 11, bx + 15, 3)
        box3d(c, R, bx, by, bx + 13, by + 12, 4, "#6c7356", "#858e6b", "#565d42", "#454b35", "#3c412b", "#33382a")
        R(bx + 4, by + 1, bx + 9, by + 3, "#3c412b"); R(bx + 4, by + 1, bx + 9, by + 2, "#5a6046")              # el asa de la tapa
        R(bx + 2, by + 7, bx + 11, by + 8, "#c9c3a6"); R(bx + 10, by + 4, bx + 11, by + 6, "#8a9268")          # franja de plantilla y cierre
    c.block(1, 5, 2, 1)
    # el catre del General, con su diario encima
    c.obj.alpha_composite(camp_cot(), (A, 2 * A - 1)); c.block(1, 2, 2, 1)
    R(A + 8, 2 * A + 5, A + 16, 2 * A + 9, (30, 26, 18, 100))
    box3d(c, R, A + 7, 2 * A + 3, A + 15, 2 * A + 8, 3, "#6e563c", "#86694a", "#d9d3bf", "#c2bca6", "#4a3a2a", "#3e3022")
    R(A + 13, 2 * A + 3, A + 14, 2 * A + 6, "#c9b448")                                                         # la cinta
class _CrateShim:                                                # (para pintar aqui las cajas de madera de hangar_rooms.Room: wood_crates)
    def __init__(s, c): s.c, s.R, s.d, s.high = c, c.R, c.d, set()
    def O(s, x0, y0, x1, y1, col): s.d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=hexc(col) + (255,))
    def shadow(s, X0, Y, X1, h=5): s.R(X0 + 1, Y, X1 + 1, Y + h, (8, 12, 22, 105)); s.R(X0 + 1, Y + h, X1 + 1, Y + h + 2, (8, 12, 22, 50))
    def block(s, x, y, w, h): s.c.block(x, y, w, h)
def tent_barracon(c, R, foot_shadow, camp_cot):
    C = lambda h: hexc(h) + (255,)
    # contra el fondo: las tres taquillas a la izquierda (las del laboratorio de Otacon, en las que uno se esconde: son eventos, charset
    # taquilla; aqui, su sombra), la columna del tubo de la estufa y un catre; en medio, la estufa; abajo, un catre y las cajas de raciones
    foot_shadow(A + 1, 3 * A - 1, 4 * A + 1, 4)
    for cx, cy in ((6, 2), (1, 5)):
        c.obj.alpha_composite(camp_cot(), (cx * A, cy * A - 1)); c.block(cx, cy, 2, 1)
    R(6 * A + 7, 2 * A + 5, 6 * A + 14, 2 * A + 9, (30, 26, 18, 100))                                        # el diario, en el del fondo
    box3d(c, R, 6 * A + 6, 2 * A + 3, 6 * A + 13, 2 * A + 8, 3, "#4d5a6e", "#64728a", "#d9d3bf", "#c2bca6", "#3a4454", "#323a48")
    for bx in (A + 17, A + 23):                                                                              # las botas, bajo el de abajo
        R(bx, 5 * A + 16, bx + 5, 5 * A + 21, "#3a2e24"); R(bx, 5 * A + 16, bx + 5, 5 * A + 17, "#54432f"); R(bx + 3, 5 * A + 19, bx + 6, 5 * A + 21, "#3a2e24")
    R(A + 8, 5 * A + 3, A + 15, 5 * A + 8, (30, 26, 18, 90)); R(A + 7, 5 * A + 2, A + 14, 5 * A + 7, "#e6e1cf")   # y la carta, encima
    for yy in (5 * A + 3, 5 * A + 5): R(A + 8, yy, A + 13, yy + 1, "#8a9cb8")
    # la estufa de campana encendida, en medio: cuerpo redondeado (luz a la izquierda), tapa, puertecilla al rojo, patas y su tubo hasta el
    # techo (por la columna libre del fondo: detras de ella no se pasa)
    SX0, SX1, SY0, SY1 = 4 * A + 2, 5 * A - 2, 4 * A - 3, 5 * A - 2
    foot_shadow(SX0 + 1, SY1 - 1, SX1 + 3, 3); warm_halo(c, (SX0 + SX1) // 2, SY1 - 4, 26, 85)
    obj_, d_ = c.obj, c.d                                                                                    # (la estufa y su tubo, aparte:
    st = Image.new("RGBA", obj_.size, (0, 0, 0, 0)); c.obj, c.d = st, ImageDraw.Draw(st)                   #  lo de encima de su fila, delante)
    for lx in (SX0 + 1, SX1 - 3): R(lx, SY1 - 4, lx + 2, SY1, "#2f2c2b"); R(lx - 1, SY1 - 1, lx + 3, SY1, "#24211f")
    shades = ["#4a4542", "#56514e", "#4a4542", "#3e3a38", "#36322f", "#2e2b29"]
    for k in range(SX1 - SX0): R(SX0 + k, SY0 + 2, SX0 + k + 1, SY1 - 4, shades[min(len(shades) - 1, k * len(shades) // (SX1 - SX0))])
    R(SX0 - 1, SY0, SX1 + 1, SY0 + 3, "#625d5a"); R(SX0 - 1, SY0, SX1 + 1, SY0 + 1, "#7e7874"); R(SX0 - 1, SY0 + 2, SX1 + 1, SY0 + 3, "#3a3634")
    R(SX0 + 2, SY0 + 6, SX1 - 2, SY0 + 13, "#2b2826"); R(SX0 + 3, SY0 + 7, SX1 - 3, SY0 + 12, "#e0953a"); R(SX0 + 4, SY0 + 8, SX1 - 4, SY0 + 11, "#f6c66a")
    R(SX0 + 1, SY1 + 1, SX1 - 1, SY1 + 4, (240, 160, 70, 50))                                               # su reflejo en el suelo
    R(SX0 + 3, 3, SX0 + 8, SY0, "#4a4644"); R(SX0 + 3, 3, SX0 + 4, SY0, "#6e6965"); R(SX0 + 7, 3, SX0 + 8, SY0, "#34302e")   # tubo
    for yy in (A, 2 * A + 4, 3 * A + 4): R(SX0 + 2, yy, SX0 + 9, yy + 2, "#3e3a38"); R(SX0 + 2, yy, SX0 + 9, yy + 1, "#5a5552")   # sus juntas
    R(SX0 + 1, 1, SX0 + 10, 4, "#6c7356"); R(SX0 + 1, 1, SX0 + 10, 2, "#7f8866"); R(SX0 + 2, 3, SX0 + 9, 4, "#454b35")   # el collarin en la lona
    c.obj, c.d = obj_, d_
    low = st.crop((0, 4 * A, st.width, st.height)); c.obj.alpha_composite(low, (0, 4 * A))                # su fila: a su altura
    c.front.alpha_composite(st.crop((0, 0, st.width, 4 * A)), (0, 0))                                      # encima: tapa a quien pasa
    c.pri.update({(4, y): 4 - y for y in range(4)})                                                         #   por detras (mas arriba, mas)
    c.block(4, 4, 1, 1)                                                                                     # (por detras se pasa: el autor)
    # las cajas de raciones: dos de madera de listones (las de MGS1 del campamento: hangar_rooms.wood_crates) con su rotulo, y encima los
    # paquetes de racion, alguno caido (Delibird, evento, rebusca a su lado)
    from hangar_rooms import Room as _HR
    _HR.wood_crates(_CrateShim(c), 6, 5, 2, 1, stack=1, cs=17, dx=-3)           # (de 17 px: lo minimo para su rotulo)
    for k, (px_, py_) in enumerate(((6 * A + 4, 5 * A - 9), (6 * A + 12, 5 * A - 10), (7 * A + 3, 5 * A - 8), (7 * A + 9, 5 * A - 9))):   # los paquetes
        R(px_ + 1, py_ + 5, px_ + 7, py_ + 7, (30, 26, 18, 90))
        box3d(c, R, px_, py_, px_ + 6, py_ + 6, 2, "#7d8566", "#939b78", "#5d6449", "#4e5538", "#454b35", "#3c412b")
        R(px_ + 1, py_ + 3, px_ + 5, py_ + 4, "#c9c3a6")
    c.block(6, 4, 2, 1)                                                                                      # (su tapa sube a la fila de encima)
    R(6 * A + 4, 7 * A - 3, 6 * A + 10, 7 * A + 2, (30, 26, 18, 90))                                         # uno caido en el suelo, delante
    box3d(c, R, 6 * A + 3, 7 * A - 5, 6 * A + 9, 7 * A + 1, 2, "#7d8566", "#939b78", "#5d6449", "#4e5538", "#454b35", "#3c412b")
def tent(name, vial_case=True, kind="medica"):               # (vial_case: con el sitio del maletin del Vial; sin el, la de la Torre B,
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
    if kind == "medica":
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
    if kind == "medica":
        # PC (B/N) en (6, 2)
        pc = bw_asset("bw_pc"); px_, py_ = 6 * A + (A - pc.width) // 2, 3 * A - 1 - pc.height
        foot_shadow(px_ + 4, 3 * A - 3, px_ + 13, 3)
        c.obj.alpha_composite(pc, (px_, py_)); c.block(6, 2, 1, 1)
        # el maletin del Vial (evento chest_vial en (4, 2), la caja centrada bajo la cruz roja: asoma media casilla a cada lado)
        if vial_case: foot_shadow(4 * A - 7, 6 * A - 2, 5 * A + 6, 4); c.block(3, 5, 3, 1)   # (el maletin, en medio de la sala: el autor)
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
    if kind == "medica":
        c.obj.alpha_composite(camp_cot(), (A, 2 * A - 1)); c.block(1, 2, 2, 1)                     # contra la lona del fondo y la izquierda;
        # solo bloquea la fila de la lona: las patas quedan en la de abajo y Snake se pone delante (tapandolas)
    elif kind == "mando": tent_mando(c, R, foot_shadow, camp_cot)
    else: tent_barracon(c, R, foot_shadow, camp_cot)
    c.save(name)
tent("tent")
tent("torreb_carpa", vial_case=False)                       # (la del +4 de la Torre B: torreB_events.rb)
tent("carpa_mando", vial_case=False, kind="mando")          # (las del campamento de la unidad en las laderas de la isla Akun)
tent("carpa_barracon", vial_case=False, kind="barracon")
