#!/usr/bin/env python3
"""Las VR Missions (posjuego, vr.rb; boceto aprobado: work/planos/vr_plano.py -> work/capturas/vr_plano.png): el simulador de Otacon,
de rejilla de neon sobre el vacio, como las VR Missions de MGS1. Dos mapas:
  - La recepcion (31 x 23; se pisan 15 x 11): una losa de rejilla que flota en el vacio, con la pared de rejilla al fondo (la puerta de
    luz a la sala de combate, en medio, y la pantalla de las marcas a la derecha), el mostrador en L de Otacon (arriba a la izquierda),
    el PC (abajo a la derecha), cubos de rejilla y pilares de luz, y la plataforma de conexion abajo en medio (llegada y salida).
  - La sala de combate (25 x 25; se pisan 9 x 13): la losa con la Poke Ball de neon en medio, la marca de Snake abajo (las dos, el autor) y, arriba, la plataforma del rival bajo un haz de
    luz que viene de fuera de la pantalla (por el baja cada entrenador); pilares de luz a los lados; la salida, abajo.
En 3/4 como todo: la losa tiene su canto de luz y su cara de delante en sombra; los cubos y pilares, su base bloqueada y lo de arriba
con prioridad. Salida en work/blocks/vr_* (y vr_points.json) y work/capturas/vr_recepcion.png, vr_sala.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/vr_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from hangar_rooms import Room, A, OUT, hexc, lerp

VOID, VOID_LINE = hexc("#080b14"), hexc("#10202c")
CYAN, CYAN_DIM, CYAN_HI = "#36c4d6", "#1f6f7c", "#a8f2fa"
def cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}

def neon_floor():                                                               # suelo de rejilla: 4x4 casillas, una linea por casilla
    t = np.zeros((4 * A, 4 * A, 3), np.uint8); t[:] = hexc("#0f2731")
    yy = np.arange(4 * A)[:, None]; t[:] = (t.astype(int) + ((4 * A - yy) // 16)).clip(0, 255).astype(np.uint8)   # (algo mas claro arriba)
    for k in range(0, 4 * A, A):
        t[k, :] = hexc(CYAN_DIM); t[:, k] = hexc(CYAN_DIM)                       # (las lineas de cada casilla, con su brillo al lado)
        t[k + 1, :] = hexc("#163a45"); t[:, k + 1] = hexc("#163a45")
    t[0, :] = hexc(CYAN); t[:, 0] = hexc(CYAN)                                   # (cada 4 casillas, la linea mas viva)
    t[0, 0] = hexc(CYAN_HI)
    return t
FLOOR = neon_floor()

def void(r):                                                                     # el vacio: la rejilla que se pierde lejos de la losa
    G = r.G; G[:] = VOID
    cx, cy = r.AW / 2, r.AH / 2
    for k in range(0, r.AW, 2 * A):
        f = 1 - min(1, abs(k - cx) / cx); G[:, k] = (np.array(VOID) + (np.array(VOID_LINE) - VOID) * f).astype(np.uint8)
    for k in range(0, r.AH, 2 * A):
        f = 1 - min(1, abs(k - cy) / cy)
        G[k, :] = np.maximum(G[k, :], (np.array(VOID) + (np.array(VOID_LINE) - VOID) * f).astype(np.uint8))

def slab(r, x0, y0, x1, y1, top_wall=False):                                    # la losa: suelo, canto de luz y cara de delante en sombra
    r.floor(x0, y0, x1, y1, FLOOR); R = r.R
    X0, Y0, X1, Y1 = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    for xs in (X0 - 4, X1):                                                      # (los cantos de los lados: finos, con luz)
        R(xs, Y0 - (0 if top_wall else 4), xs + 4, Y1, "#2a8c9a"); R(xs + (3 if xs < X0 else 0), Y0 - (0 if top_wall else 4), xs + (4 if xs < X0 else 1), Y1, CYAN_HI)
    if not top_wall:
        R(X0 - 4, Y0 - 4, X1 + 4, Y0, "#2a8c9a"); R(X0 - 4, Y0 - 1, X1 + 4, Y0, CYAN_HI)   # (el canto de arriba)
    R(X0 - 4, Y1, X1 + 4, Y1 + 1, CYAN_HI)                                       # (la cara de delante: de la luz del canto a la sombra)
    for k in range(12):
        R(X0 - 4, Y1 + 1 + k, X1 + 4, Y1 + 2 + k, lerp("#1d5f6b", "#0b1820", k / 11))
    for xx in range(X0, X1, A): R(xx, Y1 + 1, xx + 1, Y1 + 10, "#24707d")       # (sus juntas, que siguen las de la rejilla)
    R(X0 - 2, Y1 + 13, X1 + 2, Y1 + 16, (40, 200, 220, 40))                     # (el resplandor que deja debajo, en el vacio)
    ring = cells(x0 - 1, y0 - 1, x1 + 1, y1 + 1) - cells(x0, y0, x1, y1)
    r.blocked |= ring

def wall(r, x0, x1, y_floor, rows=3):                                           # la pared de rejilla del fondo: tapa con luz, cara mas oscura abajo
    R = r.R; X0, X1 = x0 * A - 4, (x1 + 1) * A + 4; Yt, Yb = (y_floor - rows) * A, y_floor * A   # (tan ancha como la losa, con sus cantos)
    R(X0, Yt - 6, X1, Yt, "#2c4a66"); R(X0, Yt - 6, X1, Yt - 5, CYAN_HI)       # (la tapa: el canto de arriba, con luz)
    for k, yy in enumerate(range(Yt, Yb)): R(X0, yy, X1, yy + 1, lerp("#1e3350", "#0f1a2b", k / (Yb - Yt - 1)))
    for xx in range(X0 + 4, X1, A): R(xx, Yt, xx + 1, Yb, "#28507a")            # (la rejilla de la pared)
    for yy in range(Yt + A, Yb, A): R(X0, yy, X1, yy + 1, "#28507a")
    R(X0, Yb - 3, X1, Yb, "#0a121e")                                             # (el zocalo, en sombra)
    R(X0 + 4, Yb, X1 - 4, Yb + 4, (8, 12, 22, 110))                              # (su sombra en el suelo)
    r.blocked |= cells(x0 - 1, y_floor - rows - 1, x1 + 1, y_floor - 1)

def glow(r, X0, Y0, X1, Y1, c, a=60, pad=3):                                    # halo suave alrededor de una luz
    for k in range(pad, 0, -1): r.R(X0 - k, Y0 - k, X1 + k, Y1 + k, hexc(c) + (a // (k + 1),))

def gate(r, x0, x1, y_floor, rows=3):                                           # la puerta de luz: marco y hueco de luz blanca y azulada
    R = r.R; X0, X1, Yt, Yb = x0 * A + 2, (x1 + 1) * A - 2, (y_floor - rows) * A + 6, y_floor * A
    R(X0 - 4, Yt - 4, X1 + 4, Yb, "#2c3550"); R(X0 - 4, Yt - 4, X1 + 4, Yt - 3, CYAN_HI)   # (el marco, de la pared)
    R(X0 - 4, Yt - 3, X0 - 1, Yb, "#3d5d84"); R(X1 + 1, Yt - 3, X1 + 4, Yb, "#1c2a44")      # (sus lados: luz a la izquierda, sombra)
    cxp = (X0 + X1) / 2; half = (X1 - X0) / 2                                    # (el hueco: luz ambar, mas viva en el centro y abajo,
    for xx in range(X0, X1):                                                     #   donde toca el suelo)
        f = 1 - abs(xx + 0.5 - cxp) / half
        for k, yy in enumerate(range(Yt, Yb)):
            g = (f ** 0.6) * (0.6 + 0.4 * k / (Yb - Yt))
            R(xx, yy, xx + 1, yy + 1, lerp("#163e58", "#f2fdff", min(1, g)))
    for xx in (X0 + 5, X1 - 6): R(xx, Yt + 2, xx + 1, Yb - 2, (230, 252, 255, 90))   # (dos hilos de luz verticales)
    glow(r, X0, Yt, X1, Yb, "#7ee8f6", 80, 4)
    R(X0, Yb, X1, Yb + 6, (126, 232, 246, 70))                                   # (la luz que cae al suelo, delante)

def screen(r, x0, x1, y0, y1):                                                  # la pantalla de las marcas, en la pared
    R = r.R; X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A + 4, (y1 + 1) * A - 2
    R(X0 - 2, Y0 - 2, X1 + 2, Y1 + 2, "#1a2a24"); R(X0, Y0, X1, Y1, "#0f3322")
    for k, yy in enumerate(range(Y0 + 4, Y1 - 3, 4)):                           # (las filas de marcas: el numero del piso y su barra)
        R(X0 + 4, yy, X0 + 9, yy + 2, "#8af0b4"); R(X0 + 12, yy, X0 + 12 + (40 - (k * 13) % 34), yy + 2, "#3fc47c")
    R(X0, Y0, X1, Y0 + 1, "#b8ffd8"); glow(r, X0, Y0, X1, Y1, "#3fc47c", 60, 3)

def box(r, x0, y0, x1, y1, top=6, lid="#2b5b78", edge=CYAN_HI, f0="#1d3c55", f1="#0f1f30", line=CYAN):   # bloque en 3/4 con neon
    R = r.R; X0, Y0, X1, Y1 = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    R(X0, Y0, X1, Y0 + top, lid); R(X0, Y0 + top, X1, Y0 + top + 1, edge)
    for k, yy in enumerate(range(Y0 + top + 1, Y1)): R(X0, yy, X1, yy + 1, lerp(f0, f1, k / max(1, Y1 - Y0 - top - 2)))
    r.O(X0, Y0, X1, Y1, "#14304a"); R(X0, Y0, X1, Y0 + 1, line)
    r.shadow(X0, Y1, X1)

def counter(r):                                                                  # el mostrador en L de Otacon, contra la pared y el canto
    box(r, 12, 6, 12, 8, top=2 * A + 7)                                          # (el lado, que lo cierra contra la pared: solo se ve
    box(r, 8, 7, 12, 8, top=A + 7)                                               #   su tapa; el largo, encima, con la esquina: sin junta)
    R = r.R
    for k in range(4): R(9 * A + 4 + k * 13, 7 * A + 6, 9 * A + 12 + k * 13, 7 * A + 10, "#58d8e8")   # (teclas de luz en la tapa)
    R(8 * A + 2, 8 * A + 11, 13 * A - 2, 8 * A + 12, "#2f9fb0")                  # (la franja de neon del frente)
    r.blocked |= cells(8, 6, 12, 8)                                            # (detras, el sitio de Otacon: no se entra)

def cube(r, x, y, n=2):                                                          # cubo de rejilla: caras translucidas y aristas de luz
    R = r.R; X0, Y0 = x * A, (y - 1) * A + 4; X1, Y1 = (x + n) * A, (y + n) * A   # (sube media casilla por encima de su base)
    top = 10
    R(X0, Y0, X1, Y0 + top, (60, 160, 200, 120)); R(X0, Y0 + top, X1, Y1, (30, 80, 120, 150))
    for xx in (X0, X1 - 1): R(xx, Y0, xx + 1, Y1, CYAN_HI)
    for yy in (Y0, Y0 + top, Y1 - 1): R(X0, yy, X1, yy + 1, CYAN_HI)
    for xx in range(X0 + A, X1 - 1, A): R(xx, Y0 + top, xx + 1, Y1, CYAN)       # (la rejilla de la cara)
    for yy in range(Y0 + top + 8, Y1 - 1, 10): R(X0, yy, X1, yy + 1, CYAN)
    r.shadow(X0, Y1, X1)
    r.blocked |= cells(x, y, x + n - 1, y + n - 1); r.high |= cells(x, y - 1, x + n - 1, y - 1)

def pillar(r, x, y, h=2):                                                        # pilar de luz: base, columna con brillo y remate
    R = r.R; cx = x * A + A // 2; Yb = (y + 1) * A - 3; Yt = (y - h + 1) * A + 2
    R(cx - 6, Yb - 6, cx + 6, Yb, "#1d3c55"); R(cx - 6, Yb - 6, cx + 6, Yb - 5, CYAN)   # (la base)
    glow(r, cx - 2, Yt, cx + 2, Yb - 6, CYAN, 70, 3)
    R(cx - 2, Yt, cx + 2, Yb - 6, "#5ad8e8"); R(cx - 1, Yt, cx, Yb - 6, "#e4fcff")
    R(cx - 4, Yt - 3, cx + 4, Yt, "#2b5b78"); R(cx - 4, Yt - 3, cx + 4, Yt - 2, CYAN_HI)
    r.shadow(cx - 6, Yb, cx + 6, 3)
    r.blocked.add((x, y)); r.high |= cells(x, y - h + 1, x, y - 1)

def pad(r, x0, y0, x1, y1, c="#6fe6f4", block=False):                          # plataforma de luz en el suelo (plana: se pisa): anillos
    X0, Y0, X1, Y1 = x0 * A + 1, y0 * A + 1, (x1 + 1) * A - 2, (y1 + 1) * A - 2   #   de luz en elipse (vista en 3/4), con el centro vivo
    d = r.d
    d.ellipse((X0 - 1, Y0 - 1, X1 + 1, Y1 + 1), fill=hexc(c) + (50,))
    d.ellipse((X0, Y0, X1, Y1), fill=hexc("#14424d") + (255,), outline=hexc(c) + (255,))
    k = max(3, (Y1 - Y0) // 5); d.ellipse((X0 + k, Y0 + k, X1 - k, Y1 - k), outline=hexc("#2f9fb0") + (255,))
    cx_, cy_, w5, h5 = (X0 + X1) // 2, (Y0 + Y1) // 2, max(3, (X1 - X0) // 6), max(2, (Y1 - Y0) // 6)
    d.ellipse((cx_ - w5, cy_ - h5, cx_ + w5, cy_ + h5), fill=hexc("#2f9fb0") + (255,), outline=hexc(c) + (255,))   # (el centro)
    d.arc((X0, Y0, X1, Y1), 200, 290, fill=hexc("#e4fcff") + (255,))             # (el brillo de arriba a la izquierda)
    if block: r.blocked |= cells(x0, y0, x1, y1)

def pc(r, x, y):                                                                 # el PC: terminal de pie, pantalla con luz (2 casillas)
    box(r, x, y, x + 1, y + 1, top=8, lid="#3a4f6a")
    R = r.R; X0, Y0 = x * A + 5, y * A + 10
    R(X0, Y0, X0 + 22, Y0 + 12, "#0f3340"); R(X0 + 2, Y0 + 2, X0 + 20, Y0 + 10, "#3fb6c8")
    for k in range(3): R(X0 + 4, Y0 + 3 + k * 3, X0 + 14 - k * 3, Y0 + 4 + k * 3, "#c8f6fc")
    r.blocked |= cells(x, y, x + 1, y + 1)

def ball(r, cx, cy, rx, ry):                                                     # Poke Ball de neon pintada en el suelo (la marca de la pista,
    im = Image.fromarray(r.G).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0))   #   en 3/4: elipse): va en el suelo, se pisa
    from PIL import ImageDraw
    d = ImageDraw.Draw(ov); box_ = (cx - rx, cy - ry, cx + rx, cy + ry)
    d.ellipse(box_, fill=(240, 252, 255, 34))                                    # (la mitad de abajo, blanca y muy tenue)
    d.chord(box_, 180, 360, fill=(236, 70, 96, 70))                              # (la de arriba, roja)
    d.ellipse(box_, outline=(168, 242, 250, 255), width=2)                       # (el borde, de luz)
    d.ellipse((cx - rx + 4, cy - ry + 3, cx + rx - 4, cy + ry - 3), outline=(54, 196, 214, 150))   # (su reflejo, por dentro)
    d.rectangle((cx - rx + 1, cy - 2, cx + rx - 1, cy + 2), fill=(10, 24, 34, 255))   # (la franja de en medio)
    d.line((cx - rx + 1, cy - 3, cx + rx - 1, cy - 3), fill=(168, 242, 250, 255)); d.line((cx - rx + 1, cy + 3, cx + rx - 1, cy + 3), fill=(168, 242, 250, 255))
    bx, by = rx // 4, ry // 4                                                    # (el boton del centro)
    d.ellipse((cx - bx - 3, cy - by - 3, cx + bx + 3, cy + by + 3), fill=(10, 24, 34, 255), outline=(168, 242, 250, 255), width=2)
    d.ellipse((cx - bx + 2, cy - by + 2, cx + bx - 2, cy + by - 2), fill=(40, 120, 140, 255), outline=(230, 252, 255, 255))
    d.arc(box_, 200, 260, fill=(255, 255, 255, 255), width=2)                    # (el brillo de arriba a la izquierda)
    r.G[:] = np.asarray(Image.alpha_composite(im, ov).convert("RGB"))

def flood(r, start):
    walk = r.walk - r.blocked; seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return walk, seen

def loose_check(r, ok=()):                                                       # nada opaco en una casilla que se pisa sin prioridad
    o = np.asarray(r.obj)[..., 3]; walk = r.walk - r.blocked
    return [(x, y) for x, y in sorted(walk - r.high) if (x, y) not in ok and (o[y * A:(y + 1) * A, x * A:(x + 1) * A] > 200).sum() > 40]

pts = {}
# =============================== 1. LA RECEPCION ===============================
W, H = 31, 23
r = Room(W, H); void(r)
X0, Y0, X1, Y1 = 8, 6, 22, 16
slab(r, X0, Y0, X1, Y1, top_wall=True); wall(r, X0, X1, Y0)
gate(r, 14, 16, Y0); screen(r, 18, 21, 3, 4)
counter(r); pc(r, 21, 13)
cube(r, 19, 9); pillar(r, 8, 16); pillar(r, 22, 7)
pad(r, 14, 15, 16, 16)                                                          # (en 3/4: elipse, mas ancha que alta)
walk, seen = flood(r, (15, 15))
assert seen == walk, f"recepcion: casillas sueltas {sorted(walk - seen)}"
for c, what in (((10, 9), "delante del mostrador"), ((19, 6), "la pantalla"), ((20, 6), "la pantalla"), ((15, 6), "la puerta"),
                ((20, 13), "el PC"), ((15, 13), "la plataforma")):
    assert c in seen, f"recepcion: no se llega a {what} {c}"
assert (10, 6) not in seen, "recepcion: se llega detras del mostrador"
bad = loose_check(r, ok=cells(14, 14, 16, 16))
assert not bad, f"recepcion: asoma sin prioridad {bad}"
r.save("vr_recepcion", "VR Missions Lobby")
pts["recepcion"] = {"w": W, "h": H, "arrive": [15, 15], "pad": [[x, y] for x in range(14, 17) for y in range(15, 17)],
                    "otacon": [10, 6], "counter_talk": [[x, 9] for x in range(8, 13)], "screen": [[19, 6], [20, 6]],
                    "gate": [[14, 6], [15, 6], [16, 6]], "pc": [[21, 13], [22, 13]]}

# =============================== 2. LA SALA DE COMBATE ===============================
W, H = 25, 25
s = Room(W, H); void(s)
X0, Y0, X1, Y1 = 8, 6, 16, 18
R = s.R
beam = np.zeros((7 * A, 3 * A, 4), np.uint8); beam[..., :3] = (180, 240, 255)  # el haz de luz: de fuera de la pantalla a la plataforma,
xs = np.abs(np.arange(3 * A) + 0.5 - 1.5 * A) / (1.5 * A)                         #   suave por los lados y mas vivo abajo
for yy in range(7 * A):
    beam[yy, :, 3] = (np.clip(1 - xs ** 2, 0, 1) * (50 + 70 * yy / (7 * A))).astype(np.uint8)
beam[:, [10, 3 * A - 11], :3] = (235, 252, 255)
s.obj.alpha_composite(Image.fromarray(beam, "RGBA"), (11 * A, 0))
slab(s, X0, Y0, X1, Y1)
ball(s, 12 * A + A // 2, 12 * A + A // 2, 3 * A, 2 * A + 6)               # (en medio de la pista: el autor)
for y in (8, 12, 16):
    pillar(s, X0, y); pillar(s, X1, y)
pad(s, 11, 7, 13, 8, "#a8f2fa", block=True)                                     # (la plataforma del rival: alli solo esta el)
pad(s, 11, 16, 13, 17)                                                          # (la marca de Snake: como la plataforma de la recepcion, el autor)
EX = (11, 13)                                                                   # la salida, abajo: hueco en el canto con su felpudo de luz
s.blocked -= {(x, Y1 + 1) for x in range(EX[0], EX[1] + 1)}; s.walk |= {(x, Y1 + 1) for x in range(EX[0], EX[1] + 1)}
for x in range(EX[0], EX[1] + 1): s.G[(Y1 + 1) * A:(Y1 + 2) * A, x * A:(x + 1) * A] = FLOOR[:A, A:2 * A]
s.d.rectangle((EX[0] * A - 4, (Y1 + 1) * A, (EX[1] + 1) * A + 3, (Y1 + 2) * A - 1), fill=(0, 0, 0, 0))   # (sin canto ni cara en el hueco)
MX0, MY0, MX1, MY1 = EX[0] * A + 1, Y1 * A + 8, (EX[1] + 1) * A - 1, (Y1 + 1) * A + 8   # (felpudo de luz: mitad dentro, mitad en el hueco)
s.R(MX0, MY0, MX1, MY1, "#5a4a2e"); s.R(MX0 + 2, MY0 + 2, MX1 - 2, MY1 - 2, "#c79a52")
for yy in range(MY0 + 4, MY1 - 3, 3): s.R(MX0 + 3, yy, MX1 - 3, yy + 1, "#e8c98a")
glow(s, MX0, MY0, MX1, MY1, "#e0b46a", 50, 2)
for xs_ in (EX[0] * A - 4, (EX[1] + 1) * A): s.R(xs_, (Y1 + 1) * A, xs_ + 4, (Y1 + 1) * A + 14, "#1d5f6b")   # (los cantos del hueco)
walk, seen = flood(s, (12, 16))
assert seen == walk, f"sala: casillas sueltas {sorted(walk - seen)}"
for c in ((12, 9), (12, 18), (12, 19)): assert c in seen, f"sala: no se llega a {c}"
bad = loose_check(s, ok=cells(11, 16, 13, 17) | cells(EX[0], Y1, EX[1], Y1 + 1))   # (la marca y el felpudo van en el suelo)
assert not bad, f"sala: asoma sin prioridad {bad}"
s.save("vr_sala", "VR Missions Room")
pts["sala"] = {"w": W, "h": H, "mark": [12, 16], "rival": [12, 7], "exit": [[x, Y1 + 1] for x in range(EX[0], EX[1] + 1)]}

json.dump(pts, open(OUT + "vr_points.json", "w"))
for n in ("vr_recepcion", "vr_sala"):
    Image.open(OUT + f"{n}_preview.png").save(f"work/capturas/{n}.png")
print("VR: recepcion y sala listas")
