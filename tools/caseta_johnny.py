"""El vater portatil de Johnny en la costa de la isla Akun (posjuego; el autor eligio la variante A, con el vater a la vista): una caseta de
cana con tejado de paja visto desde arriba (como las tiendas de la unidad) y la persiana de cana enrollada, sobre su tarima; dentro, el vater
de porcelana de los aseos del juego (sotano.py, Floor.toilet) y Johnny sentado en el (johnny_wc_frente). Todo en un dibujo, para el evento de
Johnny (tools/costa.rb), tres casillas de ancho con Johnny en la del centro: pixel de arte x2, las 16 vinetas iguales. Salida: work/capturas/caseta_johnny.png y, con --install,
Graphics/Characters/caseta_johnny.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/caseta_johnny.py [--install]"""
import sys
from PIL import Image, ImageDraw

BW = 48                             # la caseta: tres casillas de ancho (el autor: Johnny, en la del centro, encima de Snake al hablarle)
W, H = BW + 8, 54                   # lienzo en pixeles de arte; la caseta empieza en x = OX
OX, GY = 4, 50                      # GY: el suelo (la base de la tarima)
JUP = 5                             # Johnny, sentado en el borde: asi se ve el frente de la taza y su pie bajo las rodillas
CANE = ["#d2c08c", "#b4a26e", "#93825a", "#6c5f41"]             # cana: luz, medio, sombra, contorno
CANE_D = ["#8d7e57", "#766948", "#5f5439", "#463e2b"]           # cana en sombra (la pared del fondo)

def hexc(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def draw():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)
    def cane(x, y0, y1, pal, w=2, seed=0):                      # una cana vertical con sus nudos
        R(x, y0, x + w, y1, pal[1]); R(x, y0, x + 1, y1, pal[0]); R(x + w - 1, y0, x + w, y1, pal[2])
        for y in range(y0 + 3 + (seed * 5) % 7, y1 - 1, 7): R(x, y, x + w, y + 1, pal[3])
    # tarima de tablas: tapa con luz y frente en sombra
    R(OX - 1, GY - 3, OX + BW + 1, GY - 1, "#a08a60"); R(OX - 1, GY - 1, OX + BW + 1, GY + 2, "#6b5a3d")
    for x in range(OX + 3, OX + BW, 7): R(x, GY - 3, x + 1, GY - 1, "#7d6a48")
    R(OX - 1, GY + 2, OX + BW + 1, GY + 3, "#4a3f2b")
    # la pared del fondo, en sombra, con la penumbra de arriba
    for i, x in enumerate(range(OX + 3, OX + BW - 3, 2)): cane(x, 13, GY - 3, CANE_D, seed=i)
    pen = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pen)   # (encima de la cana, mezclada: no la borra)
    for y in range(13, 26): pd.line((OX + 3, y, OX + BW - 4, y), fill=(30, 26, 18, int(150 * (1 - (y - 13) / 13))))
    im.alpha_composite(pen)
    # el vater de los aseos (Floor.toilet de sotano.py): cisterna, taza ovalada y pie con su sombra
    cx, Y0 = OX + BW // 2, GY - 26
    R(cx - 5, Y0, cx + 5, Y0 + 7, "#b9bdb4"); R(cx - 5, Y0, cx + 5, Y0 + 2, "#d9dcd3"); R(cx - 1, Y0 + 3, cx + 2, Y0 + 4, "#8d9289")
    for px in (cx - 5, cx + 4): R(px, Y0, px + 1, Y0 + 1, "#7d8279")
    R(cx - 5, Y0 + 7, cx + 5, Y0 + 8, "#80857c")
    d.ellipse((cx - 6, Y0 + 7, cx + 5, Y0 + 17), fill=hexc("#d4d7ce"), outline=hexc("#9ca197"))
    d.ellipse((cx - 4, Y0 + 9, cx + 3, Y0 + 15), fill=hexc("#8f958c")); d.ellipse((cx - 3, Y0 + 11, cx + 2, Y0 + 15), fill=hexc("#6f766e"))
    R(cx - 4, Y0 + 8, cx + 3, Y0 + 9, "#eef0e8")
    R(cx - 4, Y0 + 17, cx + 4, Y0 + 20, "#a7aba1"); R(cx - 3, Y0 + 20, cx + 3, Y0 + 22, "#8d9188")
    R(cx - 4, Y0 + 22, cx + 5, Y0 + 24, (8, 12, 22, 90))
    # los lados: canas de grosores distintos, atadas con cuerda en las esquinas
    for i, (x, w) in enumerate([(0, 2), (2, 1), (BW - 3, 1), (BW - 2, 2)]): cane(OX + x, 12, GY - 2, CANE, w, i)
    for y in (17, 31): R(OX, y, OX + 3, y + 2, "#c9b48a"); R(OX + BW - 3, y, OX + BW, y + 2, "#c9b48a")
    # Johnny, sentado
    j = Image.open("game/Graphics/Characters/johnny_wc_frente.png").convert("RGBA").crop((0, 0, 64, 64)).resize((32, 32), Image.NEAREST)
    im.alpha_composite(j, (OX + BW // 2 - 16, GY - 33 - JUP))
    # la travesera, el tejado de paja (visto desde arriba: cumbrera con luz y tres hileras de haces, mas oscuras hacia abajo) y la persiana
    R(OX - 1, 11, OX + BW + 1, 14, "#b4a26e"); R(OX - 1, 11, OX + BW + 1, 12, "#d2c08c"); R(OX - 1, 13, OX + BW + 1, 14, "#6c5f41")
    d.polygon([(OX + 1, 2), (OX + BW - 1, 2), (OX + BW + 4, 14), (OX - 4, 14)], fill=hexc("#ab9a6c"))
    R(OX + 1, 1, OX + BW - 1, 3, "#d6c693"); R(OX + 1, 3, OX + BW - 1, 4, "#8a7a52")
    for k, (y, c) in enumerate([(5, "#c3b282"), (9, "#ab9a6c"), (12, "#93835a")]):
        x0, x1 = OX + 1 - (y - 2) * 5 // 12, OX + BW - 1 + (y - 2) * 5 // 12
        R(x0, y, x1, y + 3, c)
        for x in range(x0, x1, 2): R(x, y + 2, x + 1, y + 3 + (x * 3 + k) % 2, "#6f6243")
    for x in range(OX - 4, OX + BW + 5): R(x, 14, x + 1, 16 + (x * 7) % 3, "#6f6243")          # el borde, deshilachado y en sombra
    R(OX + 3, 16, OX + BW - 3, 19, "#b4a26e"); R(OX + 3, 16, OX + BW - 3, 17, "#d2c08c"); R(OX + 3, 18, OX + BW - 3, 19, "#6c5f41")   # persiana enrollada
    for x in (OX + 8, OX + BW - 9): R(x, 15, x + 1, 20, "#c9b48a")
    return im

if __name__ == "__main__":
    big = draw().resize((W * 2, H * 2), Image.NEAREST)
    sheet = Image.new("RGBA", (big.width * 4, big.height * 4), (0, 0, 0, 0))       # (16 vinetas iguales: no se mueve)
    for r in range(4):
        for c in range(4): sheet.alpha_composite(big, (c * big.width, r * big.height))
    big.resize((big.width * 3, big.height * 3), Image.NEAREST).save("work/capturas/caseta_johnny.png")
    if "--install" in sys.argv: sheet.save("game/Graphics/Characters/caseta_johnny.png"); print("instalada: Graphics/Characters/caseta_johnny.png")
