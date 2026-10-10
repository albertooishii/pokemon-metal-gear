#!/usr/bin/env python3
"""Poke Ball enterrada en la nieve (los Voltorb y objetos enterrados del Canon, minas.rb): la Poke Ball del juego
(Characters/Object ball) asomando de un monticulo de nieve con su hoyo y su sombra. En Pokemon B/N los objetos ocultos
no se ven, asi que no hay un grafico oficial. Variantes: A (media bola fuera), B (solo la tapa).
Salida: work/minas/ball_buried_<A|B>.png (charset) y vista previa en work/capturas/voltorb_enterrado.png.
Con --install X, la variante X a Characters/Object ball buried.png. Uso: python3 tools/ball_buried.py [--install A]"""
import sys, shutil, numpy as np
from PIL import Image, ImageDraw

def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
BALL = Image.open("game/Graphics/Characters/Object ball.png").convert("RGBA").crop((0, 0, 32, 32)).resize((16, 16), Image.NEAREST)
a = np.asarray(BALL); YS = np.nonzero(a[..., 3].any(1))[0]; XS = np.nonzero(a[..., 3].any(0))[0]
TOP, BOT = YS.min(), YS.max()                                           # (la bola: filas 5-14, columnas 3-12)

def buried(show):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cut = TOP + show                                                    # primera fila bajo la nieve
    d.ellipse((1, BOT - 3, 14, BOT + 1), fill=(24, 34, 58, 60))         # sombra al suelo
    d.ellipse((2, cut - 2, 13, cut + 2), fill=hexc("#7f8b9a"))          # el hoyo (en sombra, detras de la bola)
    b = np.asarray(BALL).copy(); b[cut:, :, 3] = 0
    img.alpha_composite(Image.fromarray(b))
    for x in range(1, 15):                                              # el monticulo delante: redondo (arriba y abajo), con
        f = abs(x - 7.5) / 7.0                                          #   luz arriba y el pie en sombra
        top = cut + int(round(3.5 * f * f)); bot = BOT - int(round(2.5 * f ** 3))
        for y in range(top, bot + 1):
            k = (y - top) / max(1, bot - top)
            c = "#f2f6fb" if y == top else "#dfe6ef" if k < 0.45 else "#c3cddb" if k < 0.8 else "#a9b5c6"
            d.point((x, y), fill=hexc(c))
    return img

if __name__ == "__main__":
    out = {}
    for v, show in (("A", 5), ("B", 3)):
        f = buried(show); out[v] = f
        sheet = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        for r in range(4):
            for c in range(4): sheet.alpha_composite(f, (c * 16, r * 16))
        sheet.resize((128, 128), Image.NEAREST).save(f"work/minas/ball_buried_{v}.png")
    snow = Image.open("work/blocks/canon_preview.png").convert("RGBA").crop((560, 1640, 560 + 176, 1640 + 64))
    for i, im in enumerate((BALL, out["A"], out["B"])): snow.alpha_composite(im.resize((32, 32), Image.NEAREST), (16 + i * 56, 16))
    snow.resize((snow.width * 4, snow.height * 4), Image.NEAREST).save("work/capturas/voltorb_enterrado.png")
    if "--install" in sys.argv:
        shutil.copy(f"work/minas/ball_buried_{sys.argv[sys.argv.index('--install') + 1]}.png", "game/Graphics/Characters/Object ball buried.png")
    print("listo")
