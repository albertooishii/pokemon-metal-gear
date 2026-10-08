#!/usr/bin/env python3
"""Cabina del ascensor por dentro (la misma en el Hangar, el B1 y el B2): 6x5 casillas de arte. Columnas 0 y 5: las
paredes de los lados vistas desde arriba (tapa en sombra con canto); fila 0: la pared del fondo (paneles de acero con
el pasamanos y el panel de plantas); filas 1-2: el suelo de chapa estriada (4x2); filas 3-4: la pared de abajo, del
alto de la puerta, con el hueco en el centro (alli van las hojas de siempre: door_lift_in, la misma animacion que fuera).
La pone el plugin (ascensor.rb) solo cuando Snake esta dentro (por fuera se ve el muro): lift_cabin (todo, por debajo de
los personajes) y lift_cabin_front (la pared de delante y su dintel, por encima: Snake pasa por detras, como en las puertas).
Las luces del panel van apagadas: la de la planta la enciende el plugin. Salida: work/capturas/lift_cabin*.png (y en
Graphics/Pictures con --install). Uso: python3 tools/lift_cabin.py [--install]"""
import sys
from PIL import Image, ImageDraw

A = 16
CW, CH = 6, 5
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(a, b, f): a, b = hexc(a)[:3], hexc(b)[:3]; return tuple(int(p * (1 - f) + q * f) for p, q in zip(a, b)) + (255,)
im = Image.new("RGBA", (CW * A, CH * A), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)
X0, X1 = A, (CW - 1) * A                                                        # interior (columnas 1-4)

# suelo de chapa estriada (filas 1-3: lo de la fila 3 asoma por el hueco de la puerta), con la sombra de la pared del fondo
R(X0, A, X1, 5 * A, "#58636a")                                                   # (hasta el umbral: se ve por el hueco de la puerta)
for y in range(A + 1, 5 * A - 1, 4):
    for x in range(X0 + 1 + (y // 4 % 2) * 2, X1 - 1, 4): R(x, y, x + 2, y + 1, "#6e7a81"); R(x, y + 1, x + 2, y + 2, "#47515a")
for y0, y1, al in ((A, A + 2, 70), (A + 2, A + 4, 35)):
    im.alpha_composite(Image.new("RGBA", (X1 - X0, y1 - y0), (14, 18, 26, al)), (X0, y0))
# pared del fondo (fila 0): paneles, pasamanos y el panel de plantas (a la derecha)
for k, y in enumerate(range(0, A)): R(X0, y, X1, y + 1, lerp("#6b777f", "#4a555c", k / (A - 1)))
R(X0, 0, X1, 2, "#8a969e")
for xx in range(X0 + 2 * A, X1, 2 * A): R(xx - 1, 2, xx + 1, A, "#3f4950")       # juntas de los paneles
R(X0 + 2, 9, X1 - 2, 11, "#a9b4ba"); R(X0 + 2, 11, X1 - 2, 12, "#3a434a")       # pasamanos
px = X1 - A + 2
R(px, 1, px + 9, 9, "#2b3338"); R(px + 1, 1, px + 9, 2, "#4f5a61")
for k in range(3): R(px + 3, 2 + k * 2, px + 7, 3 + k * 2, "#7aa0c8")               # 1F / B1 / B2 (apagadas)
# pared de abajo (filas 3-4, del alto de la puerta): paneles de acero como el muro de fuera; el hueco de la puerta en el
# centro (columnas 2-3), con su marco y el umbral; las hojas las pone el evento
LT = 3 * A - 7                                                                   # la pared sigue por encima del marco (dintel)
for k, y in enumerate(range(LT, 3 * A)): R(X0, y, X1, y + 1, lerp("#5e6b73", "#56636b", k / 6))
R(X0, LT, X1, LT + 2, "#87939b")
for a_, b_ in ((X0, 2 * A - 3), (4 * A + 3, X1)):
    for k, y in enumerate(range(3 * A, 5 * A)): R(a_, y, b_, y + 1, lerp("#56636b", "#3c464d", k / (2 * A - 1)))
    R(a_, 5 * A - 3, b_, 5 * A, "#2a3137")
R(2 * A - 3, 3 * A, 2 * A, 5 * A, "#2a3137"); R(4 * A, 3 * A, 4 * A + 3, 5 * A, "#2a3137")   # marco del hueco
R(2 * A - 3, 3 * A, 4 * A + 3, 3 * A + 3, "#2a3137")
R(2 * A, 5 * A - 3, 4 * A, 5 * A, "#3a434a"); R(2 * A, 5 * A - 3, 4 * A, 5 * A - 2, "#7c8890")   # umbral
# paredes de los lados (columnas 0 y 5), vistas desde arriba: tapa en sombra, canto con luz hacia dentro
for x0, inner in ((0, A - 2), ((CW - 1) * A, (CW - 1) * A)):
    R(x0, 0, x0 + A, CH * A, "#262d33"); R(x0 + 3, 0, x0 + A - 3, CH * A, "#2c343a")
    R(inner, 0, inner + 2, CH * A, "#5a666e")
R(0, 0, CW * A, 1, "#1b2126")
front = Image.new("RGBA", im.size, (0, 0, 0, 0)); front.paste(im.crop((0, LT, im.width, im.height)), (0, LT))
fa = front.load()
for y in range(3 * A + 3, 5 * A):                                               # (el hueco de la puerta, sin tapar)
    for x in range(2 * A, 4 * A): fa[x, y] = (0, 0, 0, 0)
for name, img in (("lift_cabin", im), ("lift_cabin_front", front)):
    out = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
    out.save(f"work/capturas/{name}.png")
    if "--install" in sys.argv: out.save(f"game/Graphics/Pictures/{name}.png")
print("lift_cabin", im.size)
