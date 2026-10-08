#!/usr/bin/env python3
"""Conductos de ventilacion entre el Helipuerto y el Hangar de tanques (MGS1), con bloques y la luz de B/N.
Vistos desde arriba: un tubo de chapa de una casilla de ancho (se va tumbado: etiqueta :Crawl), con sus paredes en
3/4 (tapa con luz y cara en sombra). Rejillas: en la pared (para asomarse a la sala de los tanques), en el suelo
(la de la conversacion: se ve a los soldados abajo) y el hueco para bajar.
  - conducto de arriba (mapa 82): entra del 2F del helipuerto y cae a la pasarela del Hangar
  - conducto de abajo (mapa 83): entra del conducto bajo, pasa una zona inundada con ratas y cae junto al tanque
Salida en work/blocks/duct_up_*.  Uso: python3 tools/blocks/ducts.py"""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
OUT = "work/blocks/"; A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
CRAWL, PUDDLE = 18, 16
WIDE = 6                                                                       # ensanche a cada lado de los tramos verticales (px de arte)                                                         # etiquetas de terreno (Puddle: agua que cubre a Snake)

# Autotiles de RPG Maker XP (patrones de tools/autotile.rb), para la vista previa del agua animada
import re
AUT = [list(map(int, re.findall(r"\d+", q))) for q in re.findall(r"\[\s*\d+,\s*\d+,\s*\d+,\s*\d+\]", open("tools/autotile.rb").read().split("QCLASS")[0])]
QC = {}
for c_, l in {"O": [1, 2, 7, 8, 13, 18, 43, 48], "C": [5, 6, 11, 12], "T": [14, 15, 16, 17], "L": [19, 25, 31, 37], "R": [24, 30, 36, 42], "B": [44, 45, 46, 47]}.items():
    for q in l: QC[q] = c_
for q in range(1, 49): QC.setdefault(q, "I")
def pattern(same):
    def k(a, b, dg, e, f): return ("I" if dg else "C") if a and b else e if a else f if b else "O"
    want = [k(same(-1, 0), same(0, -1), same(-1, -1), "T", "L"), k(same(1, 0), same(0, -1), same(1, -1), "T", "R"),
            k(same(-1, 0), same(0, 1), same(-1, 1), "B", "L"), k(same(1, 0), same(0, 1), same(1, 1), "B", "R")]
    return next(i for i, q in enumerate(AUT) if [QC[v] for v in q] == want)
def auto_tile(sheet, pat, frame=0):                                            # sheet en arte (384x64: 8 fotogramas de 48x64)
    out = np.zeros((A, A, 4), np.uint8)
    for j, q in enumerate(AUT[pat]):
        q -= 1; sx, sy = frame * 48 + (q % 6) * 8, (q // 6) * 8
        out[(j // 2) * 8:(j // 2) * 8 + 8, (j % 2) * 8:(j % 2) * 8 + 8] = sheet[sy:sy + 8, sx:sx + 8]
    return out
WATER_SHEET = np.asarray(Image.open("work/blocks/Duct water.png").convert("RGBA"))[::2, ::2]   # tools/duct_water.py
VOID = "#0a0d10"; FLOOR, FLOOR_L, FLOOR_D = "#3e4a4b", "#4f5c5d", "#2e3738"      # chapa gris verdosa (MGS1)
TOP, TOP_L, FACE, FACE_D = "#313b3c", "#4a5758", "#263031", "#1a2122"
JOINT, JOINT_L, RIVET = "#4d5b5c", "#66777a", "#7e8f91"
RUST, GRIME = (104, 78, 52, 70), (18, 24, 25, 80)

class Duct:
    def __init__(self, W, H, path, clear=()):
        self.W, self.H = W, H; self.AW, self.AH = W * A, H * A
        self.cells = set(); self.order = []; self.clear = set(clear)   # clear: casillas sin junta (trampillas, rejillas)
        for p in (path if isinstance(path[0], list) else [path]):              # un tramo o varios (ramales)
            x, y = p[0]
            if (x, y) not in self.cells: self.cells.add((x, y)); self.order.append((x, y, 0, 0))
            for (nx, ny) in p[1:]:
                while (x, y) != (nx, ny):
                    dx, dy = (nx > x) - (nx < x), (ny > y) - (ny < y)
                    x += dx; y += dy; self.cells.add((x, y)); self.order.append((x, y, dx, dy))
        self.im = Image.new("RGBA", (self.AW, self.AH), hexc(VOID) + (255,)); self.d = ImageDraw.Draw(self.im)
        self.extra_walk = set(); self.blocked = set(); self.water = set()
        self.draw_base()
    def R(self, x0, y0, x1, y1, c):
        c = (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
        if c[3] == 255: self.d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: self.im.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    def draw_base(self):
        # Mascara de suelo en pixeles. Los tramos verticales se ven WIDE px mas anchos por cada lado (Snake gateando
        # hacia arriba o abajo abre los brazos); se pasa igual por una casilla: el ensanche entra en la carcasa.
        C = self.cells; AW, AH = self.AW, self.AH
        self.vert = {(x, y) for (x, y) in C if (x, y - 1) in C or (x, y + 1) in C}
        M = np.zeros((AH, AW), bool)
        for (x, y) in C:
            w = WIDE if (x, y) in self.vert else 0
            M[y * A:y * A + A, max(0, x * A - w):x * A + A + w] = True
        self.mask = M
        def sh(m, dy, dx):                                                      # m desplazada: sh(M, k, 0)[y, x] = M[y + k, x]
            out = np.zeros_like(m); H_, W_ = m.shape
            ys, yd = (slice(dy, H_), slice(0, H_ - dy)) if dy >= 0 else (slice(0, H_ + dy), slice(-dy, H_))
            xs, xd = (slice(dx, W_), slice(0, W_ - dx)) if dx >= 0 else (slice(0, W_ + dx), slice(-dx, W_))
            out[yd, xd] = m[ys, xs]; return out
        near = M.copy()                                                         # carcasa: hasta una casilla alrededor del tubo
        for d in range(1, A + 1): near |= sh(M, d, 0) | sh(M, -d, 0)
        n2 = near.copy()
        for d in range(1, A + 1): n2 |= sh(near, 0, d) | sh(near, 0, -d)
        casing = n2 & ~M
        arr = np.asarray(self.im).copy()
        arr[casing] = hexc(TOP) + (255,)
        face = np.zeros_like(M)
        for d in range(8, 0, -1):                                               # pared al norte del tubo: su cara, oscureciendose hacia abajo
            f = (8 - d) / 7; c = tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(FACE), hexc(FACE_D)))
            m = casing & sh(M, d, 0) & ~face
            arr[m] = c + (255,); face |= m
        line = casing & sh(M, 9, 0) & ~face                                     # canto iluminado encima de la cara
        arr[line] = hexc(TOP_L) + (255,)
        edge = casing & ~face & ~line
        arr[edge & (sh(M, 0, 1) | sh(M, 0, 2))] = hexc(TOP_L) + (255,)          # canto de la pared a la izquierda del tubo
        arr[edge & (sh(M, 0, -1) | sh(M, 0, -2))] = hexc(FACE) + (255,)         # a la derecha, en sombra
        arr[edge & (sh(M, -1, 0) | sh(M, -2, 0))] = hexc(TOP_L) + (255,)        # canto de abajo del tubo
        self.im = Image.fromarray(arr); self.d = ImageDraw.Draw(self.im)
        R = self.R
        for (x, y) in C:                                                        # suelo de chapa: planchas con remaches
            X, Y = x * A, y * A; w = WIDE if (x, y) in self.vert else 0
            R(X - w, Y, X + A + w, Y + A, FLOOR)
            R(X - w, Y, X + A + w, Y + 1, FLOOR_L); R(X - w, Y + A - 1, X + A + w, Y + A, FLOOR_D)
            for rx in (X + 3, X + A - 4): R(rx, Y + 3, rx + 1, Y + 4, FLOOR_L); R(rx, Y + A - 4, rx + 1, Y + A - 3, FLOOR_L)
        shade = M & (sh(~M, -1, 0) | sh(~M, -2, 0) | sh(~M, -3, 0) | sh(~M, -4, 0))   # sombra de la pared de arriba sobre el suelo
        ov = np.zeros((AH, AW, 4), np.uint8); ov[shade] = (8, 12, 22, 110)
        self.im.alpha_composite(Image.fromarray(ov)); self.d = ImageDraw.Draw(self.im)
        self.joints(); self.stains()
    def joints(self):                                                           # juntas de anillo cada 4 casillas, solo en las paredes (el suelo, liso)
        R = self.R
        for i, (x, y, dx, dy) in enumerate(self.order):
            if i % 4 != 2 or (x, y) in self.clear: continue
            nb = {d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + d[0], y + d[1]) in self.cells}
            if nb not in ({(1, 0), (-1, 0)}, {(0, 1), (0, -1)}): continue           # ni en esquinas ni en cruces
            if any((x + d, y + e) in self.vert for d in (-1, 1) for e in (0,)) and dy == 0: continue   # ni pegadas a un tramo vertical (ensanchado)
            X, Y = x * A, y * A
            if dy != 0:                                                         # tramo vertical: el anillo asoma por los cantos de las paredes
                for side in (-1, 1):                                            # el anillo sigue por las paredes
                    if (x + side, y) not in self.cells: R(X - WIDE - 3 if side < 0 else X + A + WIDE, Y + 6, X - WIDE if side < 0 else X + A + WIDE + 3, Y + 10, JOINT)
            else:                                                               # tramo horizontal: el anillo, en la cara de la pared de arriba
                if (x, y - 1) not in self.cells:                                # y por la cara de la pared de arriba
                    R(X + 6, Y - 8, X + 10, Y, JOINT); R(X + 6, Y - 8, X + 7, Y, JOINT_L); R(X + 7, Y - 5, X + 8, Y - 4, RIVET)
    def stains(self):                                                           # manchas suaves de oxido y suciedad
        import random
        rnd = random.Random(7)
        cells = sorted(self.cells)
        for (x, y) in cells:
            if rnd.random() < 0.35:
                X, Y = x * A + rnd.randrange(2, 10), y * A + rnd.randrange(3, 11)
                w, h = rnd.randrange(3, 7), rnd.randrange(2, 4)
                blot = Image.new("RGBA", (w + 1, h + 1), (0, 0, 0, 0))
                ImageDraw.Draw(blot).ellipse((0, 0, w, h), fill=RUST if rnd.random() < 0.5 else GRIME)
                self.im.alpha_composite(blot, (X, Y))                          # se mezcla (no hace agujero)
            if rnd.random() < 0.2 and (x, y - 1) not in self.cells:             # chorreones de oxido en la pared
                X = x * A + rnd.randrange(2, 13); self.R(X, y * A - 7, X + 1, y * A - 2, RUST)
    def grate(self, X0, Y0, X1, Y1, cols, rows, pady=0):                           # rejilla cuadrada con marco: huecos de 2 px con la luz de la sala
        self.R(X0, Y0, X1, Y1, "#1a2122")
        self.d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#566567") + (255,))
        for i in range(cols):
            for j in range(rows):
                hx, hy = X0 + 1 + 3 * i, Y0 + 1 + pady + 3 * j
                self.R(hx, hy, hx + 2, hy + 2, "#7fb0ae" if j == 0 else "#a9dcda")   # la fila de arriba, en sombra
    def wall_grate(self, x, y):                                                 # en la cara de la pared (para asomarse a la sala)
        self.grate(x * A, y * A + 7, x * A + A, y * A + A, 5, 2, pady=1)
    def end_grate(self, x, y):                                                  # rejilla en la pared del fondo (lateral, a la derecha del tramo)
        X, Y = x * A, y * A
        self.R(X, Y + 1, X + 9, Y + A, "#566567")                               # marco
        self.R(X + 1, Y + 2, X + 8, Y + A - 1, "#1a2122")
        for j in range(4):                                                      # 2x4 huecos de 2 px con la luz del hangar
            for i in range(2):
                self.R(X + 2 + 3 * i, Y + 3 + 3 * j, X + 4 + 3 * i, Y + 5 + 3 * j, "#7fb0ae" if j == 0 else "#a9dcda")
    def mouth(self, x, y, side):                                                # boca como los felpudos: la ultima casilla del tubo, mitad dentro y mitad negro
        X, Y = x * A, y * A                                                     # (x, y) = casilla de fuera (negra); se sale avanzando hacia ella
        if side == "down":                                                      # el tubo acaba hacia abajo: (x, y - 1) es la ultima casilla
            w = WIDE                                                            # el tramo vertical va ensanchado
            self.R(X - A - w, Y - 8, X + 2 * A + w, Y + A, VOID)
            self.R(X - w, Y - 9, X + A + w, Y - 8, JOINT_L)                     # canto de la boca
            self.R(X - A - w, Y - 9, X - w, Y - 8, TOP_L); self.R(X + A + w, Y - 9, X + 2 * A + w, Y - 8, TOP_L)
        else:                                                                   # el tubo acaba hacia la izquierda: (x + 1, y) es la ultima casilla
            self.R(X - A, Y - A, X + A + 8, Y + 2 * A, VOID)
            self.R(X + A + 8, Y + 1, X + A + 9, Y + A - 1, JOINT_L)
            self.R(X + A + 8, Y - A, X + A + 9, Y + 1, TOP_L); self.R(X + A + 8, Y + A - 1, X + A + 9, Y + 2 * A, TOP_L)
        self.spill(x, y, side)
        self.extra_walk.add((x, y)); self.blocked.add((x, y))
    def spill(self, x, y, side, n=16):                                          # la luz de fuera entra por la boca y se apaga hacia dentro
        X, Y = x * A, y * A
        for k in range(n):                                                      # en bandas de 4 px, como la luz de las puertas de B/N
            c = (238, 244, 251, (130, 85, 45, 20, 0)[min(k // 4, 4)])
            if c[3] == 0: continue
            if side == "down": self.R(X - WIDE + 1, Y - 9 - k, X + A + WIDE - 1, Y - 8 - k, c)
            else: self.R(X + A + 9 + k, Y + 1, X + A + 10 + k, Y + A - 1, c)
        if side == "down": self.R(X - WIDE + 1, Y - 9, X + A + WIDE - 1, Y - 8, (250, 252, 255, 230))   # canto iluminado
        else: self.R(X + A + 8, Y + 1, X + A + 9, Y + A - 1, (250, 252, 255, 230))
    def water_run(self, x0, x1, y):                                             # tramo hundido e inundado: autotile animado (Duct water)
        for x in range(x0, x1 + 1):
            self.water.add((x, y))
            same = lambda dx, dy, x=x: (x + dx, y + dy) in self.water or (dy == 0 and x0 <= x + dx <= x1)
            t = auto_tile(WATER_SHEET, pattern(same))
            self.im.paste(Image.fromarray(t, "RGBA"), (x * A, y * A))
    def floor_grate(self, x, y):                                                # en el suelo (abajo, la sala)
        self.grate(x * A, y * A, x * A + A, y * A + A, 5, 5)
    def hole(self, x, y):                                                       # hueco para bajar: abajo se ve la luz de la sala
        X, Y = x * A, y * A
        self.R(X + 1, Y + 1, X + A - 1, Y + A - 1, "#11171a")
        self.R(X + 3, Y + 6, X + A - 3, Y + A - 3, "#7fb6b4"); self.R(X + 3, Y + 6, X + A - 3, Y + 7, "#a9dcda")
        self.R(X + 1, Y + 1, X + A - 1, Y + 5, "#1d2628")                       # canto del hueco (en sombra)
        self.d.rectangle((X, Y, X + A - 1, Y + A - 1), outline=hexc(JOINT_L) + (255,))
        for rx, ry in ((X + 1, Y + 1), (X + A - 2, Y + 1), (X + 1, Y + A - 2), (X + A - 2, Y + A - 2)): self.R(rx, ry, rx + 1, ry + 1, RIVET)
    def save(self, name, tag_cells=None, extra=()):                            # extra: baldosas sueltas para eventos (sus indices, en el json)
        tag_cells = self.cells if tag_cells is None else tag_cells
        tiles, attrs, index = [], [], {}
        def add(t, at):
            k = (t.tobytes(), at)
            if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(at)
            return index[k]
        arr = np.asarray(self.im)
        layers = [[[-1] * self.W for _ in range(self.H)] for _ in range(3)]
        for y in range(self.H):
            for x in range(self.W):
                walk = ((x, y) in self.cells or (x, y) in self.extra_walk) and (x, y) not in self.blocked
                if (x, y) in self.water: layers[0][y][x] = -2; continue          # autotile 1 (agua; su etiqueta va en autotile_attrs)
                tag = CRAWL if (x, y) in tag_cells and walk else 0
                at = (0 if walk else 15, 0, tag)
                layers[0][y][x] = add(arr[y * A:(y + 1) * A, x * A:(x + 1) * A].copy(), at)
        extra_ids = [add(np.ascontiguousarray(t), (0, 0, CRAWL)) for t in extra]
        cols = 8; rows = (len(tiles) + cols - 1) // cols
        ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
        for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
        tsname = f"Shadow Moses {name}"
        ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + tsname + ".png")
        key = name.lower().replace(" ", "_")
        auto = {"autotiles": ["Duct water"], "autotile_attrs": [[0, 0, PUDDLE]]} if self.water else {}
        json.dump({"w": self.W, "h": self.H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": tsname, "extra": extra_ids, **auto},
                  open(OUT + f"{key}_blocks.json", "w"))
        self.im.resize((self.AW * 2, self.AH * 2), Image.NEAREST).save(OUT + f"{key}_preview.png")
        print(f"{name}: {len(tiles)} tiles")

if __name__ == "__main__":                                                     # (tools/blocks/duct_b1.py importa la clase Duct)
    # Recorridos trazados sobre el plano del Hangar (work/capturas/hangar_plano_propuesta.png; el Helipuerto queda al sur)
    # y estirados xK para que se sientan tan largos como en MGS1. Las casillas de los eventos van a work/blocks/ducts_points.json
    # (las leen tools/duct_events.rb y tools/heli_events.rb).
    K = 1.5
    def S(v): return int(v * K + 0.5)
    POINTS = {}

    # =============================== CONDUCTO DE ARRIBA (mapa 82) ===============================
    # Recorrido de MGS1 (dibujado por el autor): entra del 2F del helipuerto, sube, a la derecha, sube y otra vez a la
    # derecha por el borde sur del hangar (la rejilla para asomarse); sube recto por el este (la conversacion, por la
    # rejilla del suelo) hasta la esquina y gira a la izquierda: la trampilla que cae a la pasarela norte y luego la Racion.
    def U(x, y): return (S(x), S(y))
    up_path = [U(26, 32), U(26, 30), U(31, 30), U(31, 28), U(35, 28), U(35, 5), U(23, 5)]
    start, corner, grate_c, hole, end = up_path[0], up_path[3], U(35, 19), U(26, 5), up_path[-1]
    up = Duct(S(38) + 1, S(34) + 2, up_path, clear=[hole, grate_c, corner])
    up.floor_grate(*grate_c)                                                      # la conversacion (la escena se vera al asomarse)
    up.wall_grate(corner[0], corner[1] - 1)                                       # se asoma a la sala de los tanques (en el codo)
    mouth = (start[0], start[1] + 1)
    up.mouth(*mouth, "down")                                                      # boca de entrada (del helipuerto)
    up.hole(*hole)                                                                # trampilla para bajar a la pasarela
    up.save("Duct Up")
    POINTS["up"] = {"start": start, "mouth": mouth, "miller": up_path[2], "talk": (grate_c[0], grate_c[1] + 1),
                    "grate": (corner[0], corner[1] - 1), "hole": hole, "ration": end}

    # =============================== CONDUCTO DE ABAJO (mapa 83) ===============================
    # Como en MGS1 (1F Duct): sube del helipuerto hasta un cruce.
    #  - Izquierda: hasta el extremo oeste (la Racion al fondo), sube por fuera del muro oeste y gira a la derecha
    #    hasta una rejilla para asomarse al hangar (sin salida).
    #  - Derecha: recto por todo el lado sur (la zona hundida con agua y las ratas), sube por fuera del muro este y gira
    #    a la izquierda para salir a ras de suelo al hangar, junto a la plataforma giratoria.
    # Desplazado LOX casillas a la derecha respecto al plano para que quepa la carcasa del lado oeste.
    LOX = 2
    def L(x, y): return (S(x + LOX), S(y))
    cross, west, west_top, west_end = L(9, 30), L(0, 30), L(0, 25), L(1, 25)
    low_path = [[L(9, 32), cross, L(-1, 30)], [west, west_top, west_end], [cross, L(34, 30), L(34, 23), L(32, 23)]]
    wx0, wx1 = L(15, 0)[0], L(31, 0)[0]
    low = Duct(S(40) + 1, S(34) + 2, low_path, clear=[(x, cross[1]) for x in range(wx0 - 1, wx1 + 2)])   # sin juntas en el agua ni en sus bordes
    low.water_run(wx0, wx1, cross[1])                                             # zona hundida, inundada (casi todo el lado sur)
    for (x, y, s) in ((11, 30, 0), (34, 28, 1), (34, 26, 2), (0, 27, 1)):         # restos y mordiscos de las ratas
        x, y = L(x, y)
        low.R(x * A + 4 + s, y * A + 9, x * A + 7 + s, y * A + 11, "#6a6458"); low.R(x * A + 10 - s, y * A + 5, x * A + 12 - s, y * A + 6, "#57524a")
    egrate = (west_end[0] + 1, west_end[1])
    low.end_grate(*egrate)                                                        # rejilla al fondo del ramal oeste
    low.blocked.add(egrate)
    exit_end = low_path[2][-1]
    low.mouth(exit_end[0] - 1, exit_end[1], "left")                               # salida a ras de suelo al hangar
    lstart = low_path[0][0]
    low.mouth(lstart[0], lstart[1] + 1, "down")                                   # boca de entrada (del helipuerto)
    low.save("Duct Low")
    POINTS["low"] = {"start": lstart, "mouth": (lstart[0], lstart[1] + 1), "miller": (wx0 - 2, cross[1]), "miller_west": west, "exit": exit_end,
                     "ration": low_path[0][-1], "grate": egrate}
    json.dump(POINTS, open(OUT + "ducts_points.json", "w"), indent=1)
    print(POINTS)
