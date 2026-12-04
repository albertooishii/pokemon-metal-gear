#!/usr/bin/env python3
"""Bloques comunes de los sotanos de la instalacion (B1, B2...): un mapa (Floor) con su suelo (capa 1) y sus muros y
objetos (capa 3), a la luz de B/N:
  - face(): cara de muro de 3 casillas (mira hacia abajo, mas oscura abajo), con tapa si es interior; acero, piedra o azulejo
  - door_gaps(): puertas del mismo mapa, un hueco del alto de Snake con el dintel encima (con prioridad: se pasa por
    debajo) y su marco; cerradas, la hoja (evento door_b1 / door_cell) hace de muro
  - caps(): muros verticales vistos por arriba (tapa en sombra con canto)
  - lift(): la puerta del ascensor en el muro del fondo (hojas: evento door_lift; cabina: ascensor.rb)
  - reader(): lector de tarjetas junto a una puerta
  - save(): tileset, <nombre>_blocks.json y vista previa en work/blocks/ (prioridades: dintel 3, muros 2, lo alto 1)
Lo usan tools/blocks/b1_blocks.py y b2_blocks.py."""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng
import barandilla

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)
def cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
def dark(rgb, f): return tuple(int(v * (1 - f)) for v in rgb)

# =============================== SUELOS ===============================
P = 128
SLAB = ramp("#3d474a", "#414b4e", "#454f52", "#495356")[dither_levels(0.3 + periodic(P, 61, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
sp = rng(62).random((P, P)); SLAB[sp > 0.992] = hexc("#56626a"); SLAB[sp < 0.008] = hexc("#3a4447")
for g in (0, 32, 64, 96):                                                       # losas de 2x2 casillas (las del Hangar)
    SLAB[:, g] = hexc("#353f42"); SLAB[g, :] = hexc("#353f42"); SLAB[1:, g + 1] = hexc("#56616a"); SLAB[g + 1, 1:] = hexc("#56616a")
CELLF = ramp("#43463a", "#474a3d", "#4b4e40", "#4f5243")[dither_levels(0.3 + periodic(64, 71, ((6, 1.0), (2, 0.4))) * 0.45, 4, 0.3)].copy()
for g in range(0, 64, 16):                                                      # baldosas de celda: olivas, gastadas
    CELLF[:, g] = hexc("#393c31"); CELLF[g, :] = hexc("#393c31"); CELLF[1:, g + 1] = hexc("#55584a"); CELLF[g + 1, 1:] = hexc("#55584a")
WCF = ramp("#4a5559", "#4e595d", "#525d61")[dither_levels(0.3 + periodic(32, 81, ((4, 1.0),)) * 0.4, 3, 0.3)].copy()
for g in range(0, 32, 8):                                                       # azulejo pequeno del lavabo, mas oscuro que su pared
    WCF[:, g] = hexc("#3e484c"); WCF[g, :] = hexc("#3e484c"); WCF[1:, g + 1] = hexc("#5a656a"); WCF[g + 1, 1:] = hexc("#5a656a")

# =============================== MUROS ===============================
W_BASE, W_LITE, W_DARK, W_COL = "#56636b", "#68757d", "#3c464d", "#47525a"
CAP, CAP_EDGE, CAP_LITE = "#262d33", "#3c464d", "#5a666e"
STONE = ramp("#5f665c", "#646b60", "#6a7165", "#70776a")[dither_levels(0.3 + periodic(96, 91, ((5, 1.0), (1.5, 0.5))) * 0.5, 4, 0.35)]
TILEW = ramp("#7c8781", "#818c86")[dither_levels(0.4 + periodic(32, 93, ((3, 1.0),)) * 0.3, 2, 0.3)].copy()
for g in range(0, 32, 8): TILEW[:, g] = hexc("#66716b"); TILEW[g, :] = hexc("#66716b")


BRIDGE, CRAWL, ICE, PRINTS = 15, 18, 12, 19                                 # etiquetas :Bridge, :Crawl (tumbarse.rb), :Ice (resbala) y :Prints (deja huellas sin ser
                                                                                #   nieve: huellas.rb)
LEDGE = 1 | 2 | 4                                                               # paso de un salto: solo se entra desde arriba
                                                                                #   (etiqueta de terreno 1: Essentials salta 2 casillas)
def polished_tile():                                                            # baldosas grandes pulidas (2x2 casillas) con brillo en diagonal: el pasillo
    from paintlib import dither_levels                                          #   elegante del B1 y la sala del Comandante
    t = ramp("#55615c", "#59655f", "#5d6963", "#616d67")[dither_levels(0.3 + periodic(64, 501, ((12, 1.0), (4, 0.3))) * 0.4, 4, 0.25)].copy()
    for g in (0, 32):
        t[:, g] = hexc("#414c47"); t[g, :] = hexc("#414c47"); t[1:, g + 1] = hexc("#6f7b75"); t[g + 1, 1:] = hexc("#6f7b75")
    for k in range(10):
        for j in range(3): t[(6 + k + j) % 64, (20 - k) % 64] = hexc("#6c7872")
    return t

LAMPS = {"on": ("#bfe8e4", "#5e8f8c"), "busy": ("#e3c35e", "#8c7432"), "error": ("#e0705e", "#8c3a30")}   # (luz, su canto de abajo)
def lift_lamps(R, dx0, dx1, dy0, state="on"):                                   # las dos luces de encima de la puerta del ascensor (MGS1: verdes/blancas,
    lite, dark = LAMPS[state]                                                   #   amarillas si esta ocupado en otra planta, rojas si no responde)
    for lxx in (dx0 + 2, dx1 - 12): R(lxx, dy0 - 9, lxx + 10, dy0 - 5, lite); R(lxx, dy0 - 5, lxx + 10, dy0 - 4, dark)

class Floor:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.AW, self.AH = W * A, H * A
        self.G = np.zeros((self.AH, self.AW, 3), np.uint8); self.G[:] = hexc("#0b0e12")
        self.obj = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.obj)
        self.air = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0))   # lo que va en el aire (cables tendidos): capa 2, por encima de todos
        self.blocked, self.high = set(), set()
        self.behind, self.lintels, self.lintel_sides, self.cap_cells = set(), set(), set(), set()
        self.pri = {}                                                           # prioridad fija de la capa de objetos de una casilla (casilla -> 1..5)
        self.ledges = set()                                                     # saltos (como en Pokemon): se bajan saltando
        self.grass = {}                                                         # hierba alta (salvajes): casilla -> baldosa (nieve.snow_grass)
        # 2F (pasarelas pegadas al fondo, como en las naves; puentes.rb): sus casillas (upper) se pisan solo por arriba (etiqueta
        # Bridge, con los bordes que no se cruzan en up_bits), su suelo y barandillas se pintan en up y la barandilla delantera en
        # front (tapa a quien va por la pasarela); las escaleras (stairs) no dejan salir por los lados
        self.upper, self.up_bits, self.stairs = set(), {}, set()
        self.cap_R = None
        self.edge_bits = {}                                                     # suelo con un borde que no se cruza (barandilla): casilla -> bits
        self.crawl = set()                                                      # huecos por los que solo se pasa gateando (etiqueta :Crawl)
        self.crawl_edges = {}                                                   # (sus lados cerrados: bajo un catre horizontal, arriba y abajo)
        self.ice = set()                                                        # hielo que resbala (etiqueta :Ice, como en Pokemon)
        self.under = set()                                                      # casillas del 2F por cuyo suelo de debajo se pasa (el laberinto del alto horno)
        self.decks = set()                                                      #   y las del puente que lo tapa (prioridad 2, como los del Hangar)
        self.autos = {}                                                         # suelo con un autotile animado: casilla -> (nombre, (paso, prioridad, etiqueta))
        self.autos_top = {}                                                     # un autotile con huecos (la cascada), encima, en la capa 2 (lo de objetos, a la 1): debajo, en la
        #                                                                         0, el suelo o el autotile de autos (el rio); si no, por sus huecos, negro
        self.prints = set()                                                     # suelo que deja huellas sin ser nieve (etiqueta :Prints)
        self.up = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0)); self.front = Image.new("RGBA", (self.AW, self.AH), (0, 0, 0, 0))

    phase = (0, 0)                                                              # (px de arte: donde cae el origen del mapa en el dibujo de sus
    #                                                                             texturas; asi siguen sin corte en otro mapa unido sin carga)
    def tiled(self, t):
        oy, ox = self.phase[1] % t.shape[0], self.phase[0] % t.shape[1]
        return np.tile(t, (self.AH // t.shape[0] + 2, self.AW // t.shape[1] + 2, 1))[oy:oy + self.AH, ox:ox + self.AW]
    def paint(self, cs, tex):
        t = self.tiled(tex)
        for x, y in cs: self.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = t[y * A:(y + 1) * A, x * A:(x + 1) * A]

    @staticmethod
    def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
    def R(self, x0, y0, x1, y1, c):
        c = self.C(c)
        if x1 <= x0 or y1 <= y0: return
        if c[3] == 255: self.d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: self.obj.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    def block(self, x, y, w, h): self.blocked |= {(x + i, y + j) for i in range(w) for j in range(h)}   # (para los muebles de hangar_rooms.Room)
    def O(self, x0, y0, x1, y1, c): self.d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=self.C(c))
    def shadow(self, X0, Y, X1, h=6): self.R(X0, Y, X1, Y + h - 2, (8, 12, 22, 100)); self.R(X0, Y + h - 2, X1, Y + h, (8, 12, 22, 45))

    def face(self, x0, x1, yb, kind, top=None, rows=3):                        # cara de muro: filas yb-rows+1..yb (3, o 2 en un muro mas bajo), de x0 a x1
        R, d = self.R, self.d                                                   # (top: lleva tapa encima, el grosor de un muro interior)
        X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, (yb - rows + 1) * A, (yb + 1) * A
        for k, yy in enumerate(range(Y0, Y1)):
            f = k / (Y1 - Y0 - 1) * 0.42                                        # mas oscura hacia abajo
            if kind == "steel":
                R(X0, yy, X1, yy + 1, lerp(W_BASE, W_DARK, f / 0.42 * 0.45))
            elif kind == "lab":
                R(X0, yy, X1, yy + 1, lerp("#93a19d", "#7d8a86", f / 0.42 * 0.55))
            elif kind == "glass":                                               # (transparente: se ve el suelo de detras, que pinta quien la pone)
                R(X0, yy, X1, yy + 1, lerp("#7fa3b4", "#5f8294", f / 0.42 * 0.6) + (120,))
            elif kind == "wood":
                R(X0, yy, X1, yy + 1, lerp("#7a5c44", "#5a4232", f / 0.42 * 0.6))
            else:
                tex = STONE if kind == "stone" else TILEW
                row = tex[yy % tex.shape[0]]
                for xx in range(X0, X1): d.point((xx, yy), fill=dark(row[xx % tex.shape[1]], f * 0.8) + (255,))
        if kind == "steel":                                                     # paneles con columnas, como el Hangar
            for xx in range(X0, X1, 48):
                xe = min(xx + 48, X1)
                R(xx, Y0, xx + 5, Y1, W_COL); R(xx, Y0, xx + 1, Y1, W_LITE); R(xx + 4, Y0, xx + 5, Y1, W_DARK)
                if xe - xx > 24: R(xx + 11, Y0 + 12, xe - 6, Y0 + 26, "#4e5a62"); R(xx + 11, Y0 + 12, xe - 6, Y0 + 13, W_LITE); R(xx + 11, Y0 + 25, xe - 6, Y0 + 26, W_DARK)
        elif kind == "lab":                                                     # laboratorio (MGS1): grandes paneles claros y planos de 2 casillas,
            zt, zb = Y1 - 24, Y1 - 3                                            #   con apenas relieve: una junta suave, el marco del panel casi al mismo
            for n, xx in enumerate(range(X0, X1, 2 * A)):                       #   tono, un remache por esquina y, en alguno, una rejilla de ventilacion
                xe = min(xx + 2 * A, X1)
                R(xx, zt, xx + 1, zb, "#71807c")
                if xe - xx < 2 * A - 2: continue
                R(xx + 4, zt + 3, xe - 3, zb - 3, "#8d9a97")                    # el panel: un tono apenas distinto del muro, con un filo fino mas oscuro
                R(xx + 4, zt + 3, xe - 3, zt + 4, "#81908c"); R(xx + 4, zt + 3, xx + 5, zb - 3, "#81908c")
                R(xx + 4, zb - 4, xe - 3, zb - 3, "#98a5a1"); R(xe - 4, zt + 3, xe - 3, zb - 3, "#98a5a1")
                for rx_, ry_ in ((xx + 7, zt + 6), (xe - 8, zt + 6), (xx + 7, zb - 7), (xe - 8, zb - 7)): R(rx_, ry_, rx_ + 1, ry_ + 1, "#7a8884")
                if n % 3 == 1:
                    for k in range(3): R(xx + 12, zt + 7 + k * 3, xe - 11, zt + 8 + k * 3, "#7a8884")
            R(X0, zb - 2, X1, zb, "#6f7d79")                                    # zocalo
        elif kind == "glass":                                                   # pared de cristal azulado (laboratorio): un zocalo de acero y montantes cada 2 casillas
            zb = Y1 - 3
            for xx in range(X0, X1 + 1, 2 * A): R(min(xx, X1 - 2), Y0, min(xx, X1 - 2) + 2, zb, "#46585f"); R(min(xx, X1 - 2), Y0, min(xx, X1 - 2) + 1, zb, "#6b7f87")
            for xx in range(X0 + 6, X1 - 6, 2 * A):
                for k in range(4): R(xx + k * 3, zb - 8 - k * 3, xx + k * 3 + 2, zb - 6 - k * 3, "#a6c2cf")   # reflejos en diagonal
            R(X0, zb - 3, X1, zb, "#46585f"); R(X0, zb - 3, X1, zb - 2, "#6b7f87")
        elif kind == "wood":                                                    # madera (las oficinas del almacen, MGS1): paneles de 2 casillas con su
            zb = Y1 - 4                                                         #   junta, un listón a media altura y el zocalo oscuro
            for xx in range(X0, X1, 2 * A):
                R(xx, Y0, xx + 1, zb, "#4a3628"); R(xx + 1, Y0, xx + 2, zb, "#8a6a50")
            R(X0, Y0 + (Y1 - Y0) // 2 - 1, X1, Y0 + (Y1 - Y0) // 2 + 1, "#8a6a50"); R(X0, Y0 + (Y1 - Y0) // 2 + 1, X1, Y0 + (Y1 - Y0) // 2 + 2, "#4a3628")
            R(X0, zb - 3, X1, zb, "#3e2e24"); R(X0, zb - 3, X1, zb - 2, "#6a5040")
        elif kind == "stone":                                                   # piedra: alguna grieta
            r = rng(x0 * 7 + yb)
            for _ in range((x1 - x0 + 1) // 2):
                cx, cy = int(r.integers(X0 + 4, X1 - 8)), int(r.integers(Y0 + 8, Y1 - 10))
                for k in range(int(r.integers(4, 9))): d.point((cx + k, cy + (k * 3) // 5 + (k % 2)), fill=self.C("#4a5148"))
            R(X0, Y1 - 6, X1, Y1 - 4, "#55584c")                                # zocalo
        if top if top is not None else yb > 3:                                  # muro interior: tapa (grosor) en sombra
            R(X0, Y0, X1, Y0 + 5, CAP); R(X0, Y0, X1, Y0 + 1, CAP_EDGE); Y0 += 5
        R(X0, Y0, X1, Y0 + 3, "#87939b" if kind == "steel" else "#a3aca6" if kind == "tile" else "#a9b5b1" if kind == "lab" else "#9cc0ce" if kind == "glass" else "#9a7a5c" if kind == "wood" else "#8b9286")   # canto con luz
        R(X0, Y0 + 3, X1, Y0 + 4, "#4a555c")
        R(X0, Y1 - 3, X1, Y1, "#2a3137")                                        # pie
        self.shadow(X0, Y1, X1)
        self.blocked.update(cells(x0, yb - rows + 1, x1, yb))

    def walls(self, faces, behind):                                             # caras (x0, x1, pie, tipo) y lo que tapan (se pasa detras)
        for f in faces: self.face(*f)
        self.behind |= behind; self.blocked.difference_update(behind)

    # el pie de una pared de cristal con paso por detras tambien se pisa desde detras, tapado por el cristal como las filas de encima
    # (prioridad 1: no tapa a quien esta delante, pegado a ella) y sin cruzar a la fila de delante. Las casillas nuevas, para el suelo
    # pisable del mapa (las de las puertas y lo que no estaba bloqueado se quedan como estaban: llamarla despues de door_gaps)
    def glass_base(self, faces, behind):
        new = set()
        for x0, x1, yb, kind, *_ in faces:
            if kind != "glass": continue
            for x in range(x0, x1 + 1):
                c = (x, yb)
                if c not in self.blocked or (x, yb - 1) not in behind: continue
                self.blocked.discard(c); self.pri[c] = max(self.pri.get(c, 0), 1); new.add(c)
                self.edge_bits[c] = self.edge_bits.get(c, 0) | 1
                self.edge_bits[(x, yb + 1)] = self.edge_bits.get((x, yb + 1), 0) | 8
        return new

    def door_gaps(self, doors, frame=True):                                     # huecos de las puertas (x, fila del pie): del alto de Snake
        R = self.R                                                              # (2 filas); encima queda el muro (dintel), con prioridad
        if not frame: return self.broken_gaps(doors)
        self.lintels |= {(x, yb - 2) for x, yb in doors}
        self.lintel_sides |= {(x + s, yb - 2) for x, yb in doors for s in (-1, 1)}   # (Snake es mas ancho que el hueco: lo que asoma, tapado)
        for x, yb in doors:
            for k in range(3): self.blocked.discard((x, yb - k))
            self.high.add((x, yb - 2))
            Y0, Y1 = (yb - 1) * A, (yb + 1) * A                                  # marco grueso de acero oscuro, con bisagras; la hoja va dentro
            R(x * A - 3, Y0, (x + 1) * A + 3, Y1, "#2a3137")
            self.obj.paste((0, 0, 0, 0), (x * A, Y0 + 2, (x + 1) * A, Y1 - 2))  # el hueco: se ve el suelo
            for hy in (Y0 + 6, Y1 - 7): R(x * A - 3, hy, x * A - 1, hy + 3, "#3f494f")
            R(x * A, Y0 + 2, (x + 1) * A, Y0 + 5, (8, 12, 22, 110))             # sombra del dintel en el hueco
            self.lintel_air(x * A, (x + 1) * A, yb)
        return {(x, yb - k) for x, yb in doors for k in range(3)}

    def lintel_air(self, X0, X1, yb):                                           # lo del marco de arriba que baja a la fila de la hoja (sin prioridad: Snake se
        box = (X0, (yb - 1) * A, X1, (yb - 1) * A + 2)                          #   pintaba encima), tambien en el aire (prioridad 5): tapa a quien pasa
        self.air.paste(self.obj.crop(box), box[:2])

    DOOR5_WOOD = ("#6a5030", "#b8955a")                                         # (el marco de madera clara de la puerta 5: MGS1, puerta doble dorada)
    def wood_hole(self, x, yb, frame="#3a2117", lite="#865640"):                # hueco de dos de ancho (x, pie): el suelo de detras y el marco de madera
        R = self.R; X0, X1, Y0 = x * A, (x + 2) * A, (yb - 1) * A + 2
        self.obj.paste((0, 0, 0, 0), (X0, Y0, X1, (yb + 1) * A))
        R(X0 - 3, Y0 - 4, X0, (yb + 1) * A, frame); R(X1, Y0 - 4, X1 + 3, (yb + 1) * A, frame); R(X0 - 3, Y0 - 4, X1 + 3, Y0, lite)
        R(X0, Y0, X1, Y0 + 3, (8, 12, 22, 110))                                 # sombra del dintel en el hueco
        self.lintel_air(X0, X1, yb)

    def broken_gaps(self, doors, lintel=True):                                  # huecos abiertos con explosivo: sin marco, bordes rotos
        R = self.R                                                              # (lintel=False: de arriba abajo, en un muro grueso)
        if lintel:
            self.lintels |= {(x, yb - 2) for x, yb in doors}
            self.lintel_sides |= {(x + s, yb - 2) for x, yb in doors for s in (-1, 1)}
        for x, yb in doors:
            for k in range(3): self.blocked.discard((x, yb - k))
            if lintel: self.high.add((x, yb - 2))
            X0, X1, Y0, Y1 = x * A, (x + 1) * A, (yb - 1) * A, (yb + 1) * A
            top = Y0 + 2 if lintel else Y0 - A
            self.obj.paste((0, 0, 0, 0), (X0, top, X1, Y1 - 3))
            r = rng(x * 31 + yb)
            for yy in range(Y0 - 2 if lintel else top, Y1 - 3, 3):                                  # bordes mordidos: trozos de muro que entran en el hueco
                for side in (0, 1):
                    w = int(r.integers(1, 4)); xx = X0 if side == 0 else X1 - w
                    R(xx, yy, xx + w, yy + 3, "#4a555c"); R(xx + (w - 1 if side == 0 else 0), yy, xx + (w if side == 0 else 1), yy + 3, "#2f383e")
            if lintel: R(X0 + 2, Y0 - 3, X1 - 2, Y0 + 2, "#3b454c"); R(X0 + 2, Y0 + 2, X1 - 2, Y0 + 4, (8, 12, 22, 110))   # el dintel, roto por abajo
            for k, (dx, dy) in enumerate(((1, 6), (11, 11), (4, 19), (10, 24))):  # cascotes en el suelo del hueco
                R(X0 + dx, Y0 + dy, X0 + dx + 3, Y0 + dy + 2, ("#6a6f66", "#585c55")[k % 2]); R(X0 + dx, Y0 + dy + 2, X0 + dx + 3, Y0 + dy + 3, "#34383a")
        return {(x, yb - k) for x, yb in doors for k in range(3)}

    def caps(self, caps):                                                       # muros verticales (x0, x1, y0, y1): tapa en sombra, cantos
        R = self.cap_R or self.R                                                # (cap_R: otro pincel para los tabiques, como el oxido del alto horno)
        for x0, x1, y0, y1 in caps:
            X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A
            R(X0, Y0, X1, Y1, CAP); R(X0 + 3, Y0, X1 - 3, Y1, "#2c343a")
            R(X0, Y0, X0 + 2, Y1, CAP_EDGE); R(X1 - 2, Y0, X1, Y1, CAP_EDGE); R(X0 + 2, Y0, X0 + 3, Y1, CAP_LITE)
            c = cells(x0, y0, x1, y1); self.blocked |= c; self.cap_cells |= c

    def hcaps(self, caps):                                                      # muros horizontales gruesos (x0, x1, fila, corte izq., corte
        R = self.R                                                              # der.): la tapa vista desde arriba, en sombra, con el canto
        for x0, x1, y, cl, cr in caps:                                          # de arriba iluminado, que sigue sin junta hasta el canto de la
            X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y * A, (y + 1) * A + 5       # cara de debajo (su tapa de 5 px); en un corte (un hueco
            R(X0, Y0, X1, Y1, CAP); R(X0, Y0 + 3, X1, Y1, "#2c343a")            # volado), el borde roto
            R(X0, Y0, X1, Y0 + 2, CAP_EDGE); R(X0, Y0 + 2, X1, Y0 + 3, CAP_LITE)
            r = rng(x0 * 13 + y)
            for xe, cut, sgn in ((X0, cl, 1), (X1, cr, -1)):
                if not cut:
                    R(min(xe, xe + sgn * 2), Y0, max(xe, xe + sgn * 2), Y1, CAP_EDGE); continue
                for yy in range(Y0, Y1, 3):                                     # bordes mordidos: trozos que entran en el hueco
                    w = int(r.integers(1, 4)); a_ = xe if sgn < 0 else xe - w
                    R(a_, yy, a_ + w, yy + 3, "#4a555c"); R(a_ if sgn < 0 else a_ + w - 1, yy, (a_ + 1) if sgn < 0 else a_ + w, yy + 3, "#2f383e")
            c = cells(x0, y, x1, y); self.blocked |= c; self.cap_cells |= c

    def lift(self, lx, fy, lit):                                                # puerta del ascensor (columnas lx, pie en la fila fy): marco
        R = self.R                                                              # empotrado, cabina oscura (las hojas son el evento door_lift),
        ly1 = (fy + 1) * A; dx0, dx1 = lx[0] * A, (lx[1] + 1) * A; dy0 = ly1 - 28   # dos luces y el panel 1F / B1 / B2 (lit: la planta)
        R(dx0 - 6, dy0 - 12, dx1 + 6, ly1, "#3a454c"); R(dx0 - 6, dy0 - 12, dx1 + 6, dy0 - 11, "#76828a")
        R(dx0 - 3, dy0 - 3, dx1 + 3, ly1, "#2a3137")
        lift_lamps(R, dx0, dx1, dy0)
        for k, yy in enumerate(range(dy0, ly1)): R(dx0, yy, dx1, yy + 1, lerp("#161b1f", "#2b3338", k / 27))
        px_ = dx1 + 6
        R(px_, dy0 - 2, px_ + 10, ly1 - 2, "#4b565d"); R(px_, dy0 - 2, px_ + 10, dy0 - 1, "#7d8990")
        for k in range(3):
            c = "#d8f0ec" if k == lit else "#7aa0c8"
            R(px_ + 2, dy0 + 1 + k * 7, px_ + 8, dy0 + 6 + k * 7, c); R(px_ + 2, dy0 + 6 + k * 7, px_ + 8, dy0 + 7 + k * 7, "#2a3137")
        R(dx0 - 6, ly1 - 3, dx1 + 6, ly1, "#22282d")
        R(dx0, ly1, dx1, ly1 + 4, "#4e5a5f"); R(dx0, ly1, dx1, ly1 + 1, "#6b777c")   # umbral de acero

    def cot(self, x, y, horizontal=False, w=1, h=2):                            # catre de acero en 3/4 (1x2, en vertical): colchon con almohada y manta oliva, larguero
        if horizontal: return self.cot_h(x, y)                                  #   de frente y patas con el hueco en sombra (el de las celdas del B1; se descansa en el)
        R = self.R                                                              #   (w, h: su tamano en casillas; la camilla de la VR, 2x3)
        X0, X1, Y0, Y1 = x * A, int((x + w) * A), y * A - 3, int((y + h) * A) - 2    # (de lado a lado de la casilla: Snake, debajo, no asoma por el borde)
        R(X0 + 1, Y1 - 1, X1 + 1, Y1 + 3, (8, 12, 22, 95))                      # sombra en el suelo
        R(X0, Y0, X1, Y1 - 8, "#5d666c"); R(X0, Y0, X1, Y0 + 1, "#86909a")      # marco (canto con luz)
        R(X0 + 1, Y0 + 2, X1 - 1, Y1 - 9, "#b9b7a8"); R(X0 + 1, Y0 + 2, X1 - 1, Y0 + 3, "#d3d1c2")   # colchon
        R(X0 + 3, Y0 + 3, X1 - 3, Y0 + 9, "#e2e0d4"); R(X0 + 3, Y0 + 9, X1 - 3, Y0 + 10, "#a6a497")   # almohada
        for px, py in ((X0 + 3, Y0 + 3), (X1 - 4, Y0 + 3), (X0 + 3, Y0 + 8), (X1 - 4, Y0 + 8)): R(px, py, px + 1, py + 1, "#c8c6b8")   # (redondeada)
        R(X0 + 1, Y0 + 12, X1 - 1, Y1 - 9, "#5f6648"); R(X0 + 1, Y0 + 12, X1 - 1, Y0 + 14, "#858c69")   # manta oliva: doblez con luz,
        R(X0 + 1, Y0 + 14, X1 - 1, Y0 + 15, "#4a503a"); R(X0 + 1, Y0 + 20, X1 - 1, Y0 + 21, "#545a41")   # su sombra y una arruga
        R(X0 + 1, Y1 - 11, X1 - 1, Y1 - 9, "#4f553c")
        R(X0, Y1 - 8, X1, Y1 - 4, "#4f585f"); R(X0, Y1 - 8, X1, Y1 - 7, "#727c84")  # larguero de frente
        R(X0 + 2, Y1 - 4, X1 - 2, Y1, "#1d2226")                                    # hueco en sombra
        for lx in (X0, X1 - 2): R(lx, Y1 - 4, lx + 2, Y1, "#3f474d")               # patas
        self.blocked.add((x, y)); self.pri[(x, y)] = 2; self.under_cot({(x, y + 1)})   # (debajo, solo por la de los pies: tumbado, la
                                                                                #   cabeza bajo la almohada, que le tapa; si no, asomaba por el muro)

    def under_cot(self, cs, sides_only=False):                                  # debajo de un catre se mete Snake gateando (MGS1: se esconde de los
        self.crawl |= cs; self.pri.update({c: 1 for c in cs})                   #   guardias, :Crawl), tapado por el; en uno horizontal, solo por los
        if sides_only:                                                          #   lados (de frente, tumbado, es mas alto que el y le asomaba la cabeza)
            for c in cs: self.crawl_edges[c] = 1 | 8

    def cot_h(self, x, y):                                                      # el mismo catre, en horizontal (2x1): la almohada a la derecha, la manta
        R = self.R                                                              #   a la izquierda con su doblez hacia la almohada; larguero y patas delante
        X0, X1, Y0, Y1 = x * A, (x + 2) * A, y * A - 7, (y + 1) * A - 2           # (de lado a lado y 1 px mas alto: Snake, debajo, no asoma)
        R(X0 + 1, Y1 - 1, X1 + 1, Y1 + 3, (8, 12, 22, 95))                      # sombra en el suelo
        R(X0, Y0, X1, Y1 - 8, "#5d666c"); R(X0, Y0, X1, Y0 + 1, "#86909a")      # marco (canto con luz)
        R(X0 + 1, Y0 + 2, X1 - 1, Y1 - 9, "#b9b7a8"); R(X0 + 1, Y0 + 2, X1 - 1, Y0 + 3, "#d3d1c2")   # colchon
        R(X1 - 10, Y0 + 3, X1 - 3, Y1 - 10, "#e2e0d4"); R(X1 - 10, Y1 - 10, X1 - 3, Y1 - 9, "#a6a497")   # almohada
        for px, py in ((X1 - 10, Y0 + 3), (X1 - 4, Y0 + 3), (X1 - 10, Y1 - 11), (X1 - 4, Y1 - 11)): R(px, py, px + 1, py + 1, "#c8c6b8")   # (redondeada)
        R(X0 + 1, Y0 + 2, X1 - 13, Y1 - 9, "#5f6648"); R(X1 - 15, Y0 + 2, X1 - 13, Y1 - 9, "#858c69")   # manta oliva: doblez con luz,
        R(X1 - 13, Y0 + 2, X1 - 12, Y1 - 9, "#4a503a"); R(X0 + 9, Y0 + 2, X0 + 10, Y1 - 9, "#545a41")   # su sombra y una arruga
        R(X0 + 1, Y0 + 2, X1 - 15, Y0 + 3, "#6f775a")                              # (su canto de arriba, con luz)
        R(X0, Y1 - 8, X1, Y1 - 4, "#4f585f"); R(X0, Y1 - 8, X1, Y1 - 7, "#727c84")  # larguero de frente
        R(X0 + 2, Y1 - 4, X1 - 2, Y1, "#1d2226")                                    # hueco en sombra
        for lx in (X0, X0 + A - 1, X1 - 2): R(lx, Y1 - 4, lx + 2, Y1, "#3f474d")   # patas
        self.under_cot(cells(x, y, x + 1, y), sides_only=True); self.high.update({(x, y - 1), (x + 1, y - 1)})

    def toilet(self, x, y):                                                     # vater de porcelana mate en 3/4 contra la pared de arriba: cisterna, taza
        R, d, C = self.R, self.d, self.C                                        #   ovalada y pie con su sombra
        cx = x * A + 8; Y0 = y * A - 7
        R(cx - 5, Y0, cx + 5, Y0 + 7, "#b9bdb4"); R(cx - 5, Y0, cx + 5, Y0 + 2, "#d9dcd3"); R(cx - 1, Y0 + 3, cx + 2, Y0 + 4, "#8d9289")   # cisterna
        for px in (cx - 5, cx + 4): R(px, Y0, px + 1, Y0 + 1, "#7d8279")                               # (cantos redondeados)
        R(cx - 5, Y0 + 7, cx + 5, Y0 + 8, "#80857c")
        d.ellipse((cx - 6, Y0 + 7, cx + 5, Y0 + 17), fill=C("#d4d7ce"), outline=C("#9ca197"))      # taza ovalada
        d.ellipse((cx - 4, Y0 + 9, cx + 3, Y0 + 15), fill=C("#8f958c")); d.ellipse((cx - 3, Y0 + 11, cx + 2, Y0 + 15), fill=C("#6f766e"))   # dentro, en sombra
        R(cx - 4, Y0 + 8, cx + 3, Y0 + 9, "#eef0e8")                                                   # brillo del aro
        R(cx - 4, Y0 + 17, cx + 4, Y0 + 20, "#a7aba1"); R(cx - 3, Y0 + 20, cx + 3, Y0 + 22, "#8d9188")   # frente y pie
        R(cx - 4, Y0 + 22, cx + 5, Y0 + 24, (8, 12, 22, 90))
        self.blocked.add((x, y))

    def toilet_side(self, x, y, right_wall=True):                               # vater de lado contra una pared lateral (la derecha, mirando a la izquierda; o al
        cv = Image.new("RGBA", (A, 3 * A), (0, 0, 0, 0)); dd = ImageDraw.Draw(cv)   #   reves), en su casilla: la taza redondeada (aro, hueco ovalado en sombra,
        def r(x0, y0, x1, y1, c):                                                #   frente) sobre su pie, y la cisterna recta contra la pared
            c = self.C(c)
            if c[3] in (0, 255): dd.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
            else: cv.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
        Y1 = 3 * A                                                              # (el lienzo: su casilla y las dos de encima)
        r(1, Y1 - 3, 16, Y1, (8, 12, 22, 85))                                   # sombra
        for k, yy in enumerate(range(Y1 - 9, Y1 - 3)): r(4, yy, 9, yy + 1, lerp("#c4c7bf", "#9ca197", k / 5))   # pie de la taza
        r(4, Y1 - 9, 5, Y1 - 3, "#d6d8d0"); r(3, Y1 - 4, 10, Y1 - 2, "#b3b7ad"); r(3, Y1 - 4, 10, Y1 - 3, "#cdd0c7")
        for k, yy in enumerate(range(Y1 - 13, Y1 - 9)): r(1, yy, 12, yy + 1, lerp("#c9ccc3", "#a3a89e", k / 3))   # frente de la taza
        r(1, Y1 - 10, 12, Y1 - 9, "#8f948b"); r(1, Y1 - 13, 2, Y1 - 9, "#d9dcd3")
        r(1, Y1 - 20, 12, Y1 - 13, "#e1e3db"); r(2, Y1 - 20, 11, Y1 - 19, "#f0f1ea")   # aro y el hueco ovalado
        r(3, Y1 - 18, 10, Y1 - 14, "#9aa095"); r(3, Y1 - 18, 10, Y1 - 17, "#7c8279"); r(5, Y1 - 16, 8, Y1 - 15, "#6f766e")
        for px, py in ((3, Y1 - 18), (9, Y1 - 18), (3, Y1 - 15), (9, Y1 - 15)): r(px, py, px + 1, py + 1, "#e1e3db")
        for px, py in ((1, Y1 - 20), (11, Y1 - 20), (1, Y1 - 10), (11, Y1 - 10)): r(px, py, px + 1, py + 1, (0, 0, 0, 0))   # (esquinas romas)
        r(12, Y1 - 26, 16, Y1 - 24, "#f0f1ea"); r(12, Y1 - 24, 16, Y1 - 23, "#e1e3db")   # cisterna: tapa, frente y costado en sombra
        for k, yy in enumerate(range(Y1 - 23, Y1 - 9)): r(12, yy, 16, yy + 1, lerp("#d2d5cc", "#a7aba1", k / 13))
        r(12, Y1 - 23, 13, Y1 - 9, "#b9bdb4"); r(12, Y1 - 10, 16, Y1 - 9, "#8f948b")
        r(13, Y1 - 27, 15, Y1 - 26, "#9aa3a8")                                  # pulsador
        if not right_wall: cv = cv.transpose(Image.FLIP_LEFT_RIGHT)
        self.obj.alpha_composite(cv, (x * A, (y - 2) * A))
        self.blocked.add((x, y)); self.high.add((x, y - 1))

    def urinal(self, x, y):                                                     # urinario colgado de la pared izquierda (mirando a la derecha), en 3/4: la placa
        cv = Image.new("RGBA", (A, 2 * A), (0, 0, 0, 0)); dd = ImageDraw.Draw(cv)   #   contra la pared, la taza con su hueco en sombra y el frente, mas oscuro
        def r(x0, y0, x1, y1, c):                                                #   y redondeado hacia abajo; su sombra en el suelo
            c = self.C(c)
            if c[3] in (0, 255): dd.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
            else: cv.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
        Y = A                                                                   # (el lienzo: su casilla y la de encima)
        r(2, Y + 12, 12, Y + 15, (8, 12, 22, 80))
        r(0, Y - 3, 4, Y + 11, "#b9bdb4"); r(0, Y - 3, 3, Y - 2, "#d9dcd3"); r(3, Y - 3, 4, Y - 2, (0, 0, 0, 0))
        r(3, Y, 10, Y + 1, "#e1e3db")
        r(3, Y + 1, 11, Y + 7, "#d4d7ce"); r(4, Y + 2, 9, Y + 6, "#8f958c"); r(5, Y + 3, 8, Y + 6, "#6f766e")
        for k, yy in enumerate(range(Y + 7, Y + 11)): r(3, yy, 10 - k // 2, yy + 1, lerp("#c9ccc3", "#a3a89e", k / 3))
        r(10, Y + 1, 11, Y + 7, "#a7aba1")
        self.obj.alpha_composite(cv, (x * A, (y - 1) * A))
        self.blocked.add((x, y))

    def sink(self, x, y, pedestal=True):                                         # lavabo de porcelana en 3/4 en la primera fila de suelo, contra la pared del fondo:
        cv = Image.new("RGBA", (A, 3 * A), (0, 0, 0, 0)); dd = ImageDraw.Draw(cv)   #   la pila (tapa, seno en sombra y frente), el grifo saliendo de la pared y,
        def r(x0, y0, x1, y1, c):                                                #   debajo, la columna con su base (pedestal) o el sifon a la pared (colgado)
            c = self.C(c)
            if c[3] == 255: dd.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
            else: cv.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
        Y1 = 3 * A; P = Y1 - 18                                                 # (el lienzo: su casilla y las dos de encima; P, el pie de la pila)
        if pedestal:
            r(3, Y1 - 2, 13, Y1, (8, 12, 22, 90))
            for k, yy in enumerate(range(P, Y1 - 3)): r(6, yy, 10, yy + 1, lerp("#c4c7bf", "#9ca197", k / (Y1 - 3 - P - 1)))
            r(6, P, 7, Y1 - 3, "#d6d8d0")
            r(5, Y1 - 5, 11, Y1 - 2, "#b3b7ad"); r(5, Y1 - 5, 11, Y1 - 4, "#cdd0c7"); r(4, Y1 - 3, 12, Y1 - 1, "#a7aba1"); r(4, Y1 - 3, 12, Y1 - 2, "#c4c7bf")   # base en dos escalones
        else:
            r(2, Y1 - 6, 14, Y1 - 3, (8, 12, 22, 70))
            r(7, P, 9, P + 5, "#8f969b"); r(7, P + 4, 9, P + 5, "#6c7378")
        for k, yy in enumerate(range(P - 4, P)): r(2, yy, 14, yy + 1, lerp("#c9ccc3", "#a3a89e", k / 3))   # frente
        r(2, P - 1, 14, P, "#8f948b"); r(2, P - 4, 3, P, "#d9dcd3"); r(13, P - 4, 14, P, "#949990")
        T = P - 11                                                              # tapa con el seno
        r(2, T, 14, P - 4, "#e1e3db"); r(2, T, 14, T + 1, "#f0f1ea")
        r(4, T + 2, 12, T + 6, "#9aa095"); r(4, T + 2, 12, T + 3, "#7c8279"); r(7, T + 4, 9, T + 5, "#5f665e")
        r(7, T - 3, 9, T + 1, "#9aa3a8"); r(6, T - 4, 10, T - 3, "#c8d0d4"); r(7, T + 1, 9, T + 2, "#7e878c")   # grifo
        self.obj.alpha_composite(cv, (x * A, (y - 2) * A))
        self.blocked.add((x, y))

    def glass_door(self, x, yb, inside=False):                                 # puerta de cristal de una hoja (x, pie) en un muro bajo de 2 filas (las hojas: door_glass.py;
                                                                                #   inside: la cara del muro se ve desde dentro de la sala, sin el carril)
        # de cristal, en un muro bajo (2 filas): el hueco, de 16x22, empieza justo bajo la tapa del muro y su carril coincide con el canto de arriba
        R = self.R; Y0, Y1 = (yb - 1) * A, (yb + 1) * A
        self.blocked.discard((x, yb)); self.blocked.discard((x, yb - 1))
        self.lintels.add((x, yb - 1)); self.lintel_sides |= {(x - 1, yb - 1), (x + 1, yb - 1)}      # (la hoja y el marco tapan a Snake al pasar, y los lados, lo que asoma de el)
        # el marco, en 3/4 (luz de arriba): jamba izquierda con luz y derecha en sombra; sobre el hueco, el dintel (el canto del muro), con su tapa
        # clara, su frente y un filo oscuro debajo, que sombrea el hueco; debajo, la guia, con su tapa clara y su sombra en el suelo
        R(x * A - 3, Y0 + 5, x * A, Y1, "#5f6c74"); R(x * A - 3, Y0 + 5, x * A - 2, Y1, "#7d8a92"); R((x + 1) * A, Y0 + 5, (x + 1) * A + 3, Y1, "#2a3137")
        self.obj.paste((0, 0, 0, 0), (x * A, Y0 + 8, (x + 1) * A, Y1 - 2))                       # el hueco
        def lintel(xa, xb):                                                                  # el dintel: continuacion del canto del muro (su tapa, el filo de luz y el
            R(xa, Y0, xb, Y0 + 5, "#46535a"); R(xa, Y0, xb, Y0 + 1, "#5f6c74")             #   zocalo), pero en acero, con las mismas franjas y alturas que el muro
            R(xa, Y0 + 5, xb, Y0 + 8, "#8c99a1"); R(xa, Y0 + 7, xb, Y0 + 8, "#6b7881")
            R(xa, Y1 - 3, xb, Y1, "#46535a"); R(xa, Y1 - 3, xb, Y1 - 2, "#6b7881")
        lintel(x * A - 3, (x + 1) * A + 3)
        R(x * A, Y0 + 8, (x + 1) * A, Y0 + 11, (8, 12, 22, 110)); R(x * A, Y0 + 11, (x + 1) * A, Y0 + 13, (8, 12, 22, 45))     # sombra del dintel en el hueco
        if not inside:                                                 # (la cara del muro mira al pasillo) los carriles por los que corre la hoja, que al
            xa = (x - 1) * A - 3                                                    #   abrir se queda visible a la izquierda: dos barras finas en acero, a la altura del
            R(xa, Y0 + 5, x * A - 3, Y0 + 8, "#8c99a1"); R(xa, Y0 + 5, x * A - 3, Y0 + 6, "#a3afb6"); R(xa, Y0 + 7, x * A - 3, Y0 + 8, "#6b7881")   # filo claro del muro y, abajo,
            R(xa, Y1 - 3, x * A - 3, Y1, "#46535a"); R(xa, Y1 - 3, x * A - 3, Y1 - 2, "#6b7881")                                                    # a la del zocalo
            for ya, yz in ((Y0 + 4, Y0 + 11), (Y1 - 7, Y1)): R(xa, ya, xa + 3, yz, "#46535a"); R(xa, ya, xa + 1, yz, "#6b7881")                    # soportes del extremo
            R(xa, Y1, x * A + 3 + A - A, Y1 + 3, (8, 12, 22, 90)); R(xa, Y1 + 3, x * A - 3, Y1 + 4, (8, 12, 22, 40))      # la sombra de la guia en el suelo
        R(x * A - 3, Y1, (x + 1) * A + 3, Y1 + 3, (8, 12, 22, 90)); R(x * A - 3, Y1 + 3, (x + 1) * A + 3, Y1 + 4, (8, 12, 22, 40))

    def blood_pool(self, cx, cy, rx, ry, seed, G=None):                         # charco de sangre en el suelo (px): ovalo con el borde irregular,
        pr = rng(seed); G = self.G if G is None else G                          #   mas oscuro en el canto (los muertos del Ninja, Meryl herida; G:
                                                                                #   otra capa, como la rejilla del 2F: Wolf en la pasarela)
        for py in range(cy - ry - 2, cy + ry + 3):
            for px in range(cx - rx - 2, cx + rx + 3):
                d_ = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 + (pr.random() - 0.5) * 0.35
                if d_ < 0.62: G[py, px, :3] = hexc("#6a2a28")
                elif d_ < 1.0: G[py, px, :3] = hexc("#4a1d1f")

    # salida lateral como en B/N, en la pared de la izquierda o de la derecha (columna x, tras caps): el hueco de la puerta (dos filas: y,
    # y+1) con el frente de su muro encima (rows filas). Salida del mapa: el felpudo, a lo largo, mitad en la ultima columna de suelo y
    # mitad en el hueco (como en las de abajo: se sale pulsando hacia la pared desde el, sin meterse en el hueco); en la mitad de fuera
    # del hueco, el paso que se pierde en la oscuridad. Entre dos salas del mismo mapa (to: el suelo de la de al lado, que se ve y se
    # pisa por el hueco), sin felpudo. La corredera y su piloto: un evento en el hueco (la hoja, en su mitad de fuera: tools/door_side.py)
    def side_exit(self, x, y, tex, left=False, rows=3, to=None, w=1, top=False, kind="steel"):   # (w: el grosor del muro; con to, de una sala a
                                                                                #   otra del mapa; top: con la tapa, en la linea de un muro que la lleva;
                                                                                #   kind: el del frente del muro encima del hueco, como el muro)
        from hangar_rooms import Room
        R = self.R; X0, X1 = x * A, (x + w) * A; W0 = y - rows; hole = cells(x, y, x + w - 1, y + 1); inner = x + 1 if left else x - 1
        self.d.rectangle((X0, W0 * A, X1 - 1, (y + 2) * A - 1), fill=(0, 0, 0, 0))   # (fuera la tapa del muro)
        self.cap_cells -= cells(x, W0, x + w - 1, y + 1)                            # (sin prioridad: no tapa a quien esta delante, ni la hoja)
        if to is not None: self.paint(hole, to); self.blocked -= hole
        else:
            self.paint(hole, tex); h = A // 2                                       # (el umbral: el suelo de la sala)
            for k in range(h):                                                      # el paso, en la mitad de fuera: se pierde en la oscuridad
                xx = X0 + h - 1 - k if left else X0 + h + k
                R(xx, y * A, xx + 1, (y + 2) * A, lerp("#2a3236", "#0b0e12", k / (h - 1)))
            MX0 = min(x, inner) * A + h                                             # el felpudo, mitad y mitad
            Room.mat(self, MX0, y * A + 2, MX0 + A, (y + 2) * A - 2, vertical=True)
        self.face(x, x + w - 1, y - 1, kind, top=top, rows=rows)                    # (con su sombra en el hueco)
        R(X0, (y + 2) * A, X1, (y + 2) * A + 2, CAP_EDGE)                           # canto de arriba del muro de debajo

    # boca para entrar gateando en un muro lateral (la salida lateral de B/N, side_exit, a la altura de Snake gateando): la tapa del muro se
    # corta y, encima de la boca, su cara de frente (rows filas; face(x, yb, rows): la cara, si no la de acero), con su sombra en ella; la
    # boca, de una fila, a ras de suelo: el suelo de la sala y, hacia fuera, se pierde en lo oscuro; debajo, el canto del muro que sigue.
    # left: el muro, a la izquierda de la sala. Solo se pasa gateando, de lado
    def side_crawl(self, x, y, left=False, rows=3, face=None):
        R = self.R; X0, X1 = x * A, (x + 1) * A; h = A // 2
        self.d.rectangle((X0, (y - rows) * A, X1 - 1, (y + 1) * A - 1), fill=(0, 0, 0, 0))   # (fuera la tapa)
        self.cap_cells -= cells(x, y - rows, x, y)
        (face or (lambda x_, yb, r: self.face(x_, x_, yb, "steel", top=False, rows=r)))(x, y - 1, rows)
        for k in range(h):                                                      # (la mitad de fuera, en lo oscuro)
            xx = X0 + h - 1 - k if left else X0 + h + k
            R(xx, y * A, xx + 1, (y + 1) * A, lerp("#2a3236", "#0b0e12", k / (h - 1)))
        (self.cap_R or R)(X0, (y + 1) * A, X1, (y + 1) * A + 2, CAP_EDGE)       # canto de arriba del muro de debajo
        self.blocked.discard((x, y)); self.crawl.add((x, y)); self.crawl_edges[(x, y)] = 1 | 8

    # mesa del vigilante (MGS1: la del B1 y la de Johnny), w casillas de ancho y 2 de fondo: el portatil de frente (de Pokemon Anil, en gris
    # acero) delante de su silla (seat: su columna; si no, la de en medio), con un monton de papeles a un lado y una hoja escrita de B/N
    # (fr_muebles.bw_paper) al otro; con cajonera y el hueco en sombra (la silla, delante: fr_muebles.office_chair). Solo se bloquea su
    # fila de delante: por detras se pasa, tapado por ella (como las consolas)
    def guard_desk(self, x, y, w, seat=None):
        from fr_muebles import anil_laptop, bw_paper
        R = self.R; seat = x + w // 2 if seat is None else seat
        X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 2; TOPY = y * A + 4
        R(X0, TOPY, X1, TOPY + 12, "#8a8f86"); R(X0, TOPY, X1, TOPY + 1, "#a9aea4"); R(X0, TOPY + 12, X1, TOPY + 14, "#b5b9b0")
        R(X0 + 2, TOPY + 14, X1 - 2, Y1 - 4, "#1f2428")
        R(X0, TOPY + 14, X0 + 3, Y1, "#5e635b"); R(X1 - 3, TOPY + 14, X1, Y1, "#4a4f48")
        R(X1 - 17, TOPY + 14, X1 - 3, Y1 - 2, "#6a6f66"); R(X1 - 17, TOPY + 14, X1 - 3, TOPY + 15, "#848980")   # cajonera (a la dcha.)
        for yy in range(TOPY + 18, Y1 - 4, 6): R(X1 - 15, yy, X1 - 5, yy + 1, "#4a4f48")
        self.shadow(X0, Y1, X1, 5)
        lp = anil_laptop(); lx = seat * A + 8 - lp.width // 2
        px = lx - 15                                                                                                      # papeles (un monton)
        R(px, TOPY + 2, px + 9, TOPY + 9, "#c9c6b8"); R(px + 2, TOPY + 3, px + 11, TOPY + 10, "#e6e4da")
        R(px + 4, TOPY + 5, px + 10, TOPY + 6, "#a9a79e"); R(px + 4, TOPY + 7, px + 9, TOPY + 8, "#a9a79e")
        sh = bw_paper(3); self.obj.alpha_composite(sh, (lx + lp.width + 4, TOPY + 11 - sh.height))                     # y una hoja
        self.obj.alpha_composite(lp, (lx, TOPY + 11 - lp.height))                                                        # el portatil
        self.blocked.update(cells(x, y + 1, x + w - 1, y + 1)); self.high.update({(x + i, y - k) for i in range(w) for k in (0, 1)})

    # tramo vertical de cristal (la mampara del laboratorio de Otacon, la celda de Snake): se ve el canto de arriba y el cristal, de lado,
    # pegado a la izquierda de su casilla (o a la derecha: right; empalma con el tramo de abajo), con su sombra a la derecha. edge: su
    # casilla se pisa (el cristal es fino), pero no se cruza de un lado al otro
    GLASS_V = ((132, 168, 178, 105), "#9fb3b8", "#55676c")
    def glass_v(self, x, y0, y1, right=False, edge=False, t=None, b=None):         # (t, b: de donde a donde llega, en px; si no, de su tramo)
        R = self.R; glass, rail, rail_d = Floor.GLASS_V
        XA = x * A + (A - 6 if right else 0); T, B = y0 * A - 8 if t is None else t, (y1 + 1) * A - 3 if b is None else b
        R(XA, T, XA + 6, B, glass); R(XA, T, XA + 2, B, rail); R(XA + 5, T, XA + 6, B, rail_d)
        R(XA + 6, T + 4, XA + 9, B, (8, 12, 22, 60))
        if not edge: return self.block(x, y0, 1, y1 - y0 + 1)
        o = x + 1 if right else x - 1                                           # (la de al otro lado del cristal)
        for y in range(y0, y1 + 1):
            self.edge_bits[(x, y)] = self.edge_bits.get((x, y), 0) | (4 if right else 2)
            self.edge_bits[(o, y)] = self.edge_bits.get((o, y), 0) | (2 if right else 4)

    def bin(self, x, y):                                                        # papelera de Pokemon Blanco/Negro (tools/blocks/papelera.py), con su
        from papelera import bw_bin                                             #   sombra justo debajo; asoma por arriba de su casilla
        b = bw_bin(); bb = b.getbbox(); bx = x * A + (A - (bb[2] - bb[0])) // 2 - bb[0]; by = (y + 1) * A - 1 - bb[3]
        self.R(bx + bb[0], by + bb[3] - 2, bx + bb[2], by + bb[3] + 1, (8, 12, 22, 95))
        self.obj.alpha_composite(b, (bx, by)); self.blocked.add((x, y)); self.high.add((x, y - 1))

    def reader(self, X1, Y0): self.R(X1 + 4, Y0 + 8, X1 + 10, Y0 + 18, "#26323e"); self.R(X1 + 5, Y0 + 10, X1 + 9, Y0 + 12, "#e35548")

    # Lo alto de un mueble (estanteria, pila de cajas, columna) tapa a quien pasa por detras: cada fila que sube sobre su base
    # necesita una prioridad mas (la de justo encima, 1; la siguiente, 2...), o a Snake le asoma la cabeza por encima
    # torre de acero de celosia (MGS1: los pilares de la sala de Ocelot; la estructura de la Torre A): tapa de chapa con luz, montantes a
    # los lados y vigas con aspas en el frente, el hueco de dentro en sombra y el primer tramo macizo (foot: sus colores; el hormigon
    # del suelo de la sala de Ocelot, por defecto). cx: centro; Y1: el pie; w: ancho (los paneles, cuadrados). Devuelve (Y0, top, step)
    def lattice_pillar(self, cx, Y1, w=20, h=3 * A - 4, foot=("#5e5952", "#423e38", "#4a463f", "#6b665d", "#3a3631")):
        R = self.R; X0, X1 = cx - w // 2, cx + w // 2; Y0 = Y1 - h; top = Y0 + 8; base = Y1 - 9
        R(X0, Y0, X1, top, "#97a2a8"); R(X0, Y0, X1, Y0 + 1, "#c0c9ce"); R(X0, top, X1, top + 2, "#b2bcc1")   # tapa y canto
        R(X0 + 3, top + 2, X1 - 3, base, "#1d2327")                            # dentro, en sombra
        for xx, lite in ((X0, True), (X1 - 4, False)):                          # montantes (luz a la izquierda)
            R(xx, top + 2, xx + 4, base, "#6f7b82" if lite else "#4a555c"); R(xx + (0 if lite else 3), top + 2, xx + (1 if lite else 4), base, "#99a5ab" if lite else "#323b41")
        step = w - 8                                                             # (tan alto como ancho: paneles cuadrados)
        rows_ = list(range(top + 2, base - 2, step)) + [base]
        for ya, yb_ in zip(rows_, rows_[1:]):                                   # vigas y aspas
            R(X0 + 4, ya, X1 - 4, ya + 2, "#5f6b72"); R(X0 + 4, ya, X1 - 4, ya + 1, "#86929a")
            self.d.line((X0 + 4, ya + 2, X1 - 5, yb_ - 1), fill=hexc("#56626a") + (255,), width=1)
            self.d.line((X1 - 5, ya + 2, X0 + 4, yb_ - 1), fill=hexc("#4a555c") + (255,), width=1)
        for k, yy in enumerate(range(base, Y1)): R(X0, yy, X1, yy + 1, lerp(foot[0], foot[1], k / 8))   # el primer tramo, macizo, con sus
        R(X0, base, X1, base + 1, foot[2]); R(X0, base + 1, X0 + 2, Y1, foot[3]); R(X1 - 2, base + 1, X1, Y1, foot[4])   #   aristas de luz y sombra
        self.O(X0, Y0, X1, Y1, "#20262b"); self.shadow(X0, Y1, X1)
        return Y0, top, step

    def deck_pri(self, x, y):                                                   # una pasarela que se pisa por debajo: tapa a quien pasa, mas cuanto mas
        d = 0                                                                   #   lejos de su borde de delante (al andar debajo de una fila a otra, a
        while (x, y + d + 1) in self.decks: d += 1                              #   Snake le asomaba la cabeza), de 2 a 5 (lo maximo de Essentials)
        return min(5, max(2, d + 1))

    def rise(self, x, y):
        for k in range(1, 6):
            if (x, y + k) in self.blocked: return k
        return 1

    # =============================== GUARDAR ===============================
    def save(self, name, tsname, walk, extra_tiles=None, extra=None, rows=None, swaps=None, gswaps=None, width=None, fswaps=None):   # rows: (desde, hasta) para guardar solo esas
        # filas como mapa; swaps: {nombre: (x, y, baldosa)}, otra version de la capa de objetos de una casilla (con sus mismos
        # atributos) que pone un evento (p. ej. sin los cables); su id en "extra" (-1: vacia); gswaps, lo mismo con el suelo; width: solo las
        # primeras columnas
        tiles, attrs, index = [], [], {}
        def add(t, at):
            if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
            if not t[..., 3].any(): return -1
            k = (t.tobytes(), at)
            if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(at)
            return index[k]
        OBJ = np.asarray(self.obj); AIR = np.asarray(self.air); UP = np.asarray(self.up); FRONT = np.asarray(self.front); W, G = width or self.W, self.G
        y0, y1 = rows or (0, self.H); H = y1 - y0
        autos = list(dict.fromkeys(n for n, _ in list(self.autos.values()) + list(self.autos_top.values())))   # (autotiles: en la capa, -2 el
        #                                                                         primero, -3 el segundo...)
        layers = [[[-1] * W for _ in range(H)] for _ in range(3)]
        def obj_attr(x, y):                                                     # (paso, prioridad) de la capa de objetos de una casilla
            pri = (3 if (x, y) in self.lintels | self.lintel_sides else 2 if (x, y) in self.behind | self.cap_cells   # dintel (3: tapa tambien a quien
                   else 0)                                                       # esta en la casilla de la hoja, dos filas mas abajo) y muros: tapan a Snake
            if (x, y) in self.high and (x, y) not in self.lintels and ((x, y) in walk or self.rise(x, y) > 1):   # lo alto de un mueble
                pri = max(pri, self.rise(x, y))                                 # (o sobre un muro, si hay suelo entre medias: tapa la cabeza de quien pasa)
            if (x, y) in self.behind: pri = max(pri, self.rise(x, y))          # (detras de una pared de mas de dos filas, creciente hacia arriba: al
            #                                                                     pasar de una fila a otra, a Snake le asomaba la cabeza por encima)
            pri = max(pri, self.pri.get((x, y), 0))
            if (x, y) in self.ledges: return (LEDGE, pri, 1)
            if (x, y) in self.stairs:                                           # (de una escalera no se sale por los lados; de un peldano
                return ((2 if (x - 1, y) not in self.stairs else 0) | (4 if (x + 1, y) not in self.stairs else 0), pri, 0)   #   al de al lado, si: el autor)
            if (x, y) in self.crawl: return (self.crawl_edges.get((x, y), 0), pri, CRAWL)
            sea = self.autos.get((x, y), (None, (0, 0, 0)))[1][2] in (5, 6, 7)   # (agua en la que se surfea, debajo: lo de encima, su orilla,
            if sea and (x, y) not in walk: return (15, pri, 7)                  #   con su etiqueta, para que se surfee; el puente, sin ella:
            if sea: return (self.edge_bits.get((x, y), 0), pri, 17)             #   ni se surfea desde el ni es agua)
            return (self.edge_bits.get((x, y), 0) if (x, y) in walk else 15, pri, 0)
        def gnd_attr(x, y): return (LEDGE, 0, 1) if (x, y) in self.ledges else (self.crawl_edges.get((x, y), 0), 0, CRAWL) if (x, y) in self.crawl else \
                     (0, 0, ICE) if (x, y) in self.ice and (x, y) in walk else \
                     (0, 0, PRINTS) if (x, y) in self.prints and (x, y) in walk else \
                     (self.edge_bits.get((x, y), 0), 0, 0) if (x, y) in walk else (15, 0, 0)
        for y in range(y0, y1):
            for x in range(W):
                at = gnd_attr(x, y)
                layers[0][y - y0][x] = -2 - autos.index(self.autos[(x, y)][0]) if (x, y) in self.autos else add(G[y * A:(y + 1) * A, x * A:(x + 1) * A], at)
                t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if t[..., 3].any(): layers[2][y - y0][x] = add(t, obj_attr(x, y))
                t = AIR[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if (x, y) in self.grass:                                        # hierba alta: capa 2, paso de mata y etiqueta de hierba
                    g = Image.alpha_composite(Image.fromarray(self.grass[(x, y)]), Image.fromarray(np.ascontiguousarray(t)))
                    layers[1][y - y0][x] = add(np.asarray(g), (0x40, 0, 2))
                elif t[..., 3].any(): layers[1][y - y0][x] = add(t, (0, 5, 0))   # (en el aire: no bloquea y tapa a quien pase por debajo)
                if (x, y) in self.upper:                                        # 2F: por arriba, su rejilla con sus bordes (capa 3, Bridge);
                    layers[2][y - y0][x] = add(UP[y * A:(y + 1) * A, x * A:(x + 1) * A], (self.up_bits.get((x, y), 0), self.deck_pri(x, y) if (x, y) in self.decks else 0, BRIDGE))   # por abajo, muro
                    if (x, y) not in self.under and (x, y) not in self.autos: layers[0][y - y0][x] = add(G[y * A:(y + 1) * A, x * A:(x + 1) * A], (15, 0, 0))
                if (x, y) in self.autos_top:
                    assert layers[1][y - y0][x] == -1, f"autos_top: la casilla {(x, y)} ya tiene algo en la capa 1"
                    layers[1][y - y0][x] = layers[2][y - y0][x]                 # (lo de la capa de objetos, la orilla de la poza, debajo:
                    layers[2][y - y0][x] = -2 - autos.index(self.autos_top[(x, y)][0])   #  la cascada la tapa; el autor)
                t = FRONT[y * A:(y + 1) * A, x * A:(x + 1) * A]
                if t[..., 3].any():                                             # barandilla delantera del 2F: tapa a quien va por ella
                    a_ = AIR[y * A:(y + 1) * A, x * A:(x + 1) * A]              # (con algo en el aire encima, juntos y con la prioridad del aire)
                    layers[1][y - y0][x] = add(np.asarray(Image.alpha_composite(Image.fromarray(np.ascontiguousarray(t)), Image.fromarray(np.ascontiguousarray(a_)))), (0, 5, 0)) \
                        if a_[..., 3].any() and (x, y) not in self.grass else add(t, (0, 1, 0))
        extra = {**{k: add(t, (15, 0, 0)) for k, t in (extra_tiles or {}).items()}, **(extra or {})}   # baldosas sueltas (las pone un evento)
        extra.update({k: add(np.asarray(t), (self.up_bits.get((x, y), 0), 0, BRIDGE) if (x, y) in self.upper else obj_attr(x, y))   # (en el 2F,
                      for k, (x, y, t) in (swaps or {}).items()})                                                                  #   su rejilla)
        extra.update({k: add(np.ascontiguousarray(t), gnd_attr(x, y)) for k, (x, y, t) in (gswaps or {}).items()})
        extra.update({k: add(np.ascontiguousarray(t), (0, 1, 0)) for k, (x, y, t) in (fswaps or {}).items()})   # (fswaps: lo mismo con la capa
        #                                                                         delantera, la de prioridad 1: la barandilla de delante del montacargas)
        cols = 8; rows = (len(tiles) + cols - 1) // cols
        ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
        for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
        ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + tsname + ".png")
        auto = {"autotiles": autos, "autotile_attrs": [next(a for n_, a in list(self.autos.values()) + list(self.autos_top.values()) if n_ == n) for n in autos]} if autos else {}
        json.dump({"w": W, "h": H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": tsname, "extra": extra, **auto,
                   "rails": barandilla.take_cells(W, H)}, open(OUT + f"{name}_blocks.json", "w"))   # (por las barandillas se ve: sigilo.rb)
        prev = np.zeros((H * A, W * A, 3), np.uint8)
        for li in (0, 2, 1):                                                # (lo del aire y la barandilla del 2F, encima de todo)
            for y in range(H):
                for x in range(W):
                    v = layers[li][y][x]
                    if v < 0: continue
                    t = tiles[v]; al = t[..., 3:4] / 255.0; dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]
                    dst[:] = (t[..., :3] * al + dst * (1 - al)).astype(np.uint8)
        Image.fromarray(prev).resize((W * A * 2, H * A * 2), Image.NEAREST).save(OUT + f"{name}_preview.png")
        return len(tiles)
