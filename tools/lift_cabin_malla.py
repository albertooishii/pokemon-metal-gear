#!/usr/bin/env python3
"""Cabina del ascensor de la Torre B por dentro (MGS1: una jaula), la de lift_cabin.py (6x5 casillas de arte, las mismas partes y
medidas: las paredes de los lados vistas desde arriba, la del fondo con el panel de plantas, el suelo y la pared de abajo con el hueco
de la puerta, donde van las hojas de malla de dentro, door_lift_malla_in) pero de malla de acero en un marco de tubo, como la jaula de
los pisos (tools/blocks/torreB_blocks.py): a traves de ella, el hueco oscuro con sus cables. Dos luces en el panel (planta baja y la de la
pasarela). Variantes: A, toda de malla y el suelo de rejilla (el de la pasarela); B, con chapa abajo y suelo de chapa estriada. La pared
del fondo, como la jaula por fuera (tubo arriba, en medio y el pie); por la malla de la de abajo se ve el suelo de la cabina (llega
hasta ella: Snake baja por los lados de la puerta, detras de la malla, ascensor.rb). La puerta, sin dintel (la elegida, lintel "sin"): el hueco llega al
tubo de arriba de la pared y por encima de las hojas cerradas se ve la chapa del suelo; Snake, en la puerta, se ve entero. Probadas
tambien: "malla" (dintel de malla, como el de lift_cabin.py) y "sin_tubo".
Salida: work/capturas/lift_cabin_malla_<v>.png (cabina, y con lo de delante encima); --install v: Graphics/Pictures/lift_cabin_malla y
lift_cabin_malla_front. Uso: python3 tools/lift_cabin_malla.py [--install A]"""
import sys
from PIL import Image, ImageDraw

A = 16
CW, CH = 6, 5
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(a, b, f): a, b = hexc(a)[:3], hexc(b)[:3]; return tuple(int(p * (1 - f) + q * f) for p, q in zip(a, b)) + (255,)
X0, X1 = A, (CW - 1) * A
LT = 3 * A - 7                                                                   # (lo alto de la pared de abajo, como en lift_cabin.py)
WIRE, WIRE_D, TUBE = hexc("#7c8797"), hexc("#5d6777"), ("#b4bfcd", "#76808e", "#454d5b")

def build(v, lintel="sin"):
    im = Image.new("RGBA", (CW * A, CH * A), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)
    def shaft(x0, y0, x1, y1):                                                   # el hueco, oscuro, con sus cables
        for k, y in enumerate(range(y0, y1)): R(x0, y, x1, y + 1, lerp("#1b212b", "#10141b", k / max(1, y1 - y0 - 1)))
        for cx in range(x0 + 4, x1 - 2, 10): R(cx, y0, cx + 1, y1, "#3a414d"); R(cx + 1, y0, cx + 2, y1, "#262c35")
    def mesh(x0, y0, x1, y1, wire):                                              # malla en rombo
        for y in range(y0, y1):
            for x in range(x0, x1):
                if (x + y) % 6 == 0 or (x - y) % 6 == 0: im.putpixel((x, y), wire)
    def tube(x0, x1, y):                                                         # tubo del marco, con luz arriba
        R(x0, y, x1, y + 1, TUBE[0]); R(x0, y + 1, x1, y + 2, TUBE[1]); R(x0, y + 2, x1, y + 3, TUBE[2])
    def post(x, y0, y1, lite=True):
        R(x, y0, x + 3, y1, TUBE[1]); R(x + (0 if lite else 2), y0, x + (1 if lite else 3), y1, TUBE[0] if lite else TUBE[2])
    # suelo (filas 1-3: lo de la fila 3 asoma por el hueco de la puerta)
    if v == "A":                                                                 # rejilla (la de la pasarela): barras en la luz del hueco
        R(X0, A, X1, 5 * A, "#2a3038")
        for x in range(X0, X1, 3): R(x, A, x + 2, 5 * A, "#5a6470"); R(x, A, x + 1, 5 * A, "#727d89")
        for y in range(A + 7, 5 * A, 8): R(X0, y, X1, y + 1, "#3a414b")
    else:                                                                        # chapa estriada (la de lift_cabin.py)
        R(X0, A, X1, 5 * A, "#58636a")
        for y in range(A + 1, 5 * A - 1, 4):
            for x in range(X0 + 1 + (y // 4 % 2) * 2, X1 - 1, 4): R(x, y, x + 2, y + 1, "#6e7a81"); R(x, y + 1, x + 2, y + 2, "#47515a")
    for y0, y1, al in ((A, A + 2, 80), (A + 2, A + 4, 40)):                      # (la sombra de la pared del fondo)
        im.alpha_composite(Image.new("RGBA", (X1 - X0, y1 - y0), (14, 18, 26, al)), (X0, y0))
    # pared del fondo (fila 0): el hueco tras la malla; en B, chapa abajo; el tubo de arriba y el panel de plantas a la derecha
    shaft(X0, 0, X1, A)                                                          # (como la jaula vista desde fuera: el tubo de arriba,
    mesh(X0, 3, X1, A - 2, WIRE_D)                                               #   la malla con su tubo del medio y el pie, en sombra;
    tube(X0, X1, 0)                                                              #   sin chapa: a media altura parecia el borde del suelo)
    R(X0, 7, X1, 9, TUBE[1]); R(X0, 9, X1, 10, TUBE[2])
    R(X0, A - 2, X1, A, TUBE[2])
    for xx in range(X0 + 2 * A, X1, 2 * A): post(xx - 1, 3, A)
    px = X1 - A + 2
    R(px, 1, px + 9, 9, "#2b3338"); R(px + 1, 1, px + 9, 2, "#4f5a61")
    for k in range(2): R(px + 3, 2 + k * 2, px + 7, 3 + k * 2, "#7aa0c8")       # planta baja / pasarela (apagadas)
    # pared de abajo (filas 3-4, del alto de la puerta): malla a los lados del hueco, el tubo de arriba (el dintel) y el del pie; en B,
    # chapa abajo. El hueco de la puerta, con sus postes y el umbral
    base = im.copy()                                                             # (lo de delante: lo que se pinta desde aqui; por la malla, el suelo)
    for a_, b_ in ((X0, 2 * A - 3), (4 * A + 3, X1)):                            # (sin el pozo detras: el suelo de la cabina llega hasta esta pared,
        mesh(a_, LT + 3, b_, 5 * A - 3 if v == "A" else 4 * A, WIRE)             #   y Snake baja por los lados de la puerta, detras de la malla)
        if v == "B":
            for k, y in enumerate(range(4 * A, 5 * A)): R(a_, y, b_, y + 1, lerp("#56636b", "#3c464d", k / (A - 1)))
            R(a_, 4 * A, b_, 4 * A + 1, "#87939b")
        R(a_, 5 * A - 3, b_, 5 * A, "#2a3137")
    tube(X0, X1, LT)
    for a_, b_ in (((X0, X1),) if lintel == "malla" else ((X0, 2 * A - 3), (4 * A + 3, X1))): R(a_, 3 * A - 1, b_, 3 * A, "#454d5b")
    top = 3 * A + 3                                                              # (donde empieza el hueco de la puerta)
    if lintel == "malla":                                                        # el dintel, de malla como la pared (el hueco detras), y el tubo de arriba
        shaft(2 * A, LT + 3, 4 * A, 3 * A); mesh(2 * A, LT + 3, 4 * A, 3 * A, WIRE)   #   del marco de la puerta: Snake, en ella, pasa por detras
        tube(2 * A - 3, 4 * A + 3, 3 * A)                                        #   como en las demas cabinas
    else:                                                                        # sin dintel: el hueco, hasta el tubo de arriba (o hasta arriba del todo,
        top = LT + 3 if lintel == "sin" else LT                                  #   sin_tubo); por encima de las hojas cerradas, la chapa del suelo
    post(2 * A - 3, LT, 5 * A); post(4 * A, LT, 5 * A, False)
    R(2 * A, 5 * A - 3, 4 * A, 5 * A, "#3a434a"); R(2 * A, 5 * A - 3, 4 * A, 5 * A - 2, "#7c8890")   # umbral
    # paredes de los lados (columnas 0 y 5), vistas desde arriba: el hueco con sus cables y, por dentro, el tubo del marco de la malla
    for x0, inner in ((0, A - 3), ((CW - 1) * A, (CW - 1) * A)):
        shaft(x0, 0, x0 + A, CH * A)
        post(inner, 0, CH * A, x0 == 0)
    R(0, 0, CW * A, 1, "#1b2126")
    front = Image.new("RGBA", im.size, (0, 0, 0, 0)); fa, ia, ba = front.load(), im.load(), base.load()
    for y in range(LT, im.height):                                              # (por encima de los personajes: la pared de abajo y los lados, sin el
        for x in range(im.width):                                               #   suelo que se ve por la malla)
            if ia[x, y] != ba[x, y] and not (y >= top and 2 * A <= x < 4 * A): fa[x, y] = ia[x, y]   # (ni el hueco de la puerta)
    return im, front

if __name__ == "__main__":
    inst = sys.argv[sys.argv.index("--install") + 1] if "--install" in sys.argv else None
    for v in "AB":
        im, front = build(v)
        prev = Image.new("RGBA", im.size, (0, 0, 0, 255)); prev.alpha_composite(im); prev.alpha_composite(front)
        prev.resize((im.width * 2, im.height * 2), Image.NEAREST).save(f"work/capturas/lift_cabin_malla_{v}.png")
        if v == inst:
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("game/Graphics/Pictures/lift_cabin_malla.png")
            front.resize((im.width * 2, im.height * 2), Image.NEAREST).save("game/Graphics/Pictures/lift_cabin_malla_front.png")
    print("lift_cabin_malla", im.size)
