"""El vater portatil de Johnny en la costa de la isla Akun (posjuego; el autor): una caseta de cana de tres casillas con tejado de paja visto
desde arriba (como las tiendas de la unidad), paredes de cana en las de los lados y, en la del centro, la puerta con la persiana enrollada
(tapa un poco la cabeza de Johnny); a ras de la puerta, el vater de porcelana de los aseos del juego (sotano.py, Floor.toilet) y Johnny
sentado en el (johnny_wc_frente), encima de Snake al hablarle. Todo en un dibujo, para el evento de Johnny (tools/costa.rb): pixel de arte
x2, las 16 vinetas iguales. Salida: work/capturas/caseta_johnny.png y, con --install, Graphics/Characters/caseta_johnny.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/caseta_johnny.py [--install]"""
import sys
from PIL import Image, ImageDraw

BW, OX = 48, 4                      # la caseta: tres casillas de ancho, desde x = OX (pixeles de arte)
W, H = BW + 8, 62
GY = H - 4                          # el suelo (la base de la tarima)
JUP = 5                             # Johnny, sentado en el borde: asi se ve el pie de la taza bajo las rodillas
CANE_F = ["#b4a26e", "#9c8a5e", "#7f7050", "#5e5339"]           # cana del frente (luz, medio, sombra, contorno): mira hacia abajo, en sombra
CANE_D = ["#8d7e57", "#766948", "#5f5439", "#463e2b"]           # cana del fondo, dentro

def hexc(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def draw():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)
    def cane(x, y0, y1, pal, w=2, seed=0):
        R(x, y0, x + w, y1, pal[1]); R(x, y0, x + 1, y1, pal[0]); R(x + w - 1, y0, x + w, y1, pal[2])
        for y in range(y0 + 3 + (seed * 5) % 7, y1 - 1, 7): R(x, y, x + w, y + 1, pal[3])
    DX0, DX1, DY0 = OX + 14, OX + 34, 27      # el hueco de la puerta (la casilla del centro, algo mas ancho para Johnny)
    # tarima
    R(OX - 1, GY - 3, OX + BW + 1, GY - 1, "#a08a60"); R(OX - 1, GY - 1, OX + BW + 1, GY + 2, "#6b5a3d")
    for x in range(OX + 3, OX + BW, 7): R(x, GY - 3, x + 1, GY - 1, "#7d6a48")
    R(OX - 1, GY + 2, OX + BW + 1, GY + 3, "#4a3f2b")
    # el frente de cana: canas de grosores distintos, en sombra (mira hacia abajo), mas oscuro abajo
    x, i = OX, 0
    while x < OX + BW:
        w = (2, 2, 1, 3, 2)[i % 5]
        cane(x, 16, GY - 2, CANE_F, min(w, OX + BW - x), i); x += w; i += 1
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for y in range(16, GY - 2): sd.line((OX, y, OX + BW - 1, y), fill=(20, 16, 10, int(70 * (y - 16) / (GY - 18))))
    im.alpha_composite(sh); d = ImageDraw.Draw(im)
    # travesanos atados que sujetan las canas (a media altura y abajo) y los postes de las esquinas
    for y in (30, GY - 9):
        R(OX, y, OX + BW, y + 2, "#a3915f"); R(OX, y, OX + BW, y + 1, "#c3b07c")
        for x in (OX + 3, OX + BW - 5): R(x, y - 1, x + 2, y + 3, "#c9b48a")
    for x in (OX, OX + BW - 3): R(x, 14, x + 3, GY - 2, "#8d7c52"); R(x, 14, x + 1, GY - 2, "#b4a26e")
    # el hueco de la puerta: dentro, en penumbra (la pared del fondo y el suelo), con su marco
    R(DX0 - 2, DY0 - 2, DX1 + 2, GY - 2, "#5e5339")
    for k, x in enumerate(range(DX0, DX1, 2)): cane(x, DY0, GY - 3, CANE_D, seed=k)
    pen = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pen)
    for y in range(DY0, GY - 3): pd.line((DX0, y, DX1 - 1, y), fill=(26, 22, 15, int(170 * (1 - (y - DY0) / (GY - 3 - DY0)) + 40)))
    im.alpha_composite(pen); d = ImageDraw.Draw(im)
    R(DX0 - 1, DY0 - 2, DX0, GY - 2, "#c3b07c"); R(DX1, DY0 - 2, DX1 + 1, GY - 2, "#4e4530")   # marco: luz a la izquierda, sombra a la derecha
    # el vater de los aseos, a ras de la puerta
    cx, Y0 = OX + BW // 2, GY - 3 - 24
    R(cx - 5, Y0, cx + 5, Y0 + 7, "#b9bdb4"); R(cx - 5, Y0, cx + 5, Y0 + 2, "#d9dcd3"); R(cx - 1, Y0 + 3, cx + 2, Y0 + 4, "#8d9289")
    R(cx - 5, Y0 + 7, cx + 5, Y0 + 8, "#80857c")
    d.ellipse((cx - 6, Y0 + 7, cx + 5, Y0 + 17), fill=hexc("#d4d7ce"), outline=hexc("#9ca197"))
    d.ellipse((cx - 4, Y0 + 9, cx + 3, Y0 + 15), fill=hexc("#8f958c")); d.ellipse((cx - 3, Y0 + 11, cx + 2, Y0 + 15), fill=hexc("#6f766e"))
    R(cx - 4, Y0 + 17, cx + 4, Y0 + 20, "#a7aba1"); R(cx - 3, Y0 + 20, cx + 3, Y0 + 22, "#8d9188")
    j = Image.open("game/Graphics/Characters/johnny_wc_frente.png").convert("RGBA").crop((0, 0, 64, 64)).resize((32, 32), Image.NEAREST)
    jl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); jl.alpha_composite(j, (cx - 16, GY - 3 - 30 - JUP))
    jl.paste((0, 0, 0, 0), (0, 0, W, DY0 - 5))                           # (lo que asoma por encima de la puerta, detras de la pared)
    im.alpha_composite(jl); d = ImageDraw.Draw(im)
    # la persiana enrollada sobre la puerta
    R(DX0 - 3, DY0 - 5, DX1 + 3, DY0 - 1, "#b4a26e"); R(DX0 - 3, DY0 - 5, DX1 + 3, DY0 - 4, "#d2c08c"); R(DX0 - 3, DY0 - 2, DX1 + 3, DY0 - 1, "#6c5f41")
    for x in (DX0 + 2, DX1 - 3): R(x, DY0 - 6, x + 1, DY0, "#c9b48a")
    # el tejado de paja, visto desde arriba (tapa con luz)
    d.polygon([(OX + 1, 1), (OX + BW - 1, 1), (OX + BW + 4, 15), (OX - 4, 15)], fill=hexc("#ab9a6c"))
    R(OX + 1, 0, OX + BW - 1, 2, "#d6c693"); R(OX + 1, 2, OX + BW - 1, 3, "#8a7a52")
    for k, (y, c) in enumerate([(4, "#c3b282"), (8, "#ab9a6c"), (12, "#93835a")]):
        x0, x1 = OX + 1 - (y - 1) * 5 // 14, OX + BW - 1 + (y - 1) * 5 // 14
        R(x0, y, x1, y + 3, c)
        for x in range(x0, x1, 2): R(x, y + 2, x + 1, y + 3 + (x * 3 + k) % 2, "#6f6243")
    for x in range(OX - 4, OX + BW + 5): R(x, 15, x + 1, 17 + (x * 7) % 3, "#6f6243")
    return im

if __name__ == "__main__":
    big = draw().resize((W * 2, H * 2), Image.NEAREST)
    sheet = Image.new("RGBA", (big.width * 4, big.height * 4), (0, 0, 0, 0))       # (16 vinetas iguales: no se mueve)
    for r in range(4):
        for c in range(4): sheet.alpha_composite(big, (c * big.width, r * big.height))
    big.resize((big.width * 3, big.height * 3), Image.NEAREST).save("work/capturas/caseta_johnny.png")
    if "--install" in sys.argv: sheet.save("game/Graphics/Characters/caseta_johnny.png"); print("instalada: Graphics/Characters/caseta_johnny.png")
