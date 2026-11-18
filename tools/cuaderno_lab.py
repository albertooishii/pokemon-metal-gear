#!/usr/bin/env python3
"""El diario del laboratorio secreto (el que Snake lee al entrar), tirado en el suelo: un cuaderno nuestro (no hay ninguno en las hojas de
B/N ni de Anil), en pixeles de arte (x2 en el juego), en 3/4: la tapa con luz arriba, el canto de las hojas delante en sombra, contorno en un
tono oscuro del propio cuaderno (nada negro) y su sombra suave en el suelo. Colores apagados de MGS.
  A: cerrado, tapas verde oliva con su etiqueta blanca
  B: abierto boca arriba, las dos paginas escritas y el lomo en sombra
  C: cerrado, tapas gris azulado con la goma que lo cierra
Uso: python3 tools/cuaderno_lab.py [--install A|B|C] -> work/capturas/cuaderno_variantes.png (y work/blocks/cuaderno.png)"""
import sys
from PIL import Image, ImageDraw

def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

def closed(cover, cover_lo, edge, band=None, label=True):
    im = Image.new("RGBA", (16, 13), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((1, 10, 14, 12), fill=(20, 26, 40, 70))                    # su sombra en el suelo
    d.rectangle((1, 8, 14, 9), fill=hx(edge[0]))                            # el canto de las hojas (delante, en sombra: fino)
    for x in range(2, 14, 2): d.point((x, 9), fill=hx(edge[1]))             # (las hojas)
    d.rectangle((1, 10, 14, 10), fill=hx(cover_lo))                         # la tapa de atras, asomando abajo
    d.rectangle((1, 1, 14, 7), fill=hx(cover))                              # la tapa, con luz
    d.rectangle((1, 1, 14, 1), fill=tuple(min(255, c + 28) for c in hx(cover)[:3]) + (255,))   # (su canto de arriba, mas claro)
    d.rectangle((1, 1, 2, 7), fill=hx(cover_lo))                            # el lomo, a la izquierda
    if label:
        d.rectangle((6, 3, 11, 5), fill=hx("#d8d6c8")); d.rectangle((7, 4, 10, 4), fill=hx("#8b8a80"))   # la etiqueta, con su linea
    if band:
        d.rectangle((11, 1, 11, 10), fill=hx(band))                         # la goma
    d.rectangle((0, 1, 0, 10), fill=hx(cover_lo)); d.rectangle((15, 1, 15, 10), fill=hx(cover_lo))   # contorno de los lados
    d.rectangle((1, 0, 14, 0), fill=hx(cover_lo)); d.rectangle((1, 11, 14, 11), fill=hx(cover_lo))
    return im

def opened():
    im = Image.new("RGBA", (16, 13), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((1, 9, 14, 12), fill=(20, 26, 40, 70))
    d.rectangle((0, 2, 15, 10), fill=hx("#4c5640"))                         # las tapas, asomando alrededor
    d.rectangle((1, 1, 7, 8), fill=hx("#dedbcd")); d.rectangle((8, 1, 14, 8), fill=hx("#e6e3d6"))   # las dos paginas (la izquierda, algo en sombra)
    d.rectangle((7, 1, 8, 9), fill=hx("#a9a698"))                           # el lomo, hundido
    for y in (3, 5, 7):                                                     # lo escrito
        d.line((2, y, 6, y), fill=hx("#7d8496")); d.line((9, y, 13 - (y == 7) * 2, y), fill=hx("#7d8496"))
    d.rectangle((1, 9, 14, 9), fill=hx("#b7b4a6"))                          # el canto de las hojas, delante
    d.rectangle((0, 10, 15, 10), fill=hx("#363d2e"))
    return im

VARIANTS = {"A": closed("#6d7a55", "#3f4832", ("#a9a594", "#8a8676")),
            "B": opened(),
            "C": closed("#5f6f7c", "#353f48", ("#a9a594", "#8a8676"), band="#2a3036", label=False)}

if __name__ == "__main__":
    floor = Image.open("work/blocks/lab_secreto_preview.png").convert("RGBA")   # (el suelo del laboratorio, a x2: un trozo limpio)
    T, Z = 32, 3; tile = floor.crop((13 * T, 23 * T + 16, 16 * T, 25 * T + 16))   # (3x2 casillas de suelo limpio de la sala de investigacion)
    out = Image.new("RGBA", (3 * (tile.width * Z + 12) + 12, tile.height * Z + 40), (40, 46, 52, 255)); dd = ImageDraw.Draw(out)
    for i, (k, v) in enumerate(VARIANTS.items()):
        cell = tile.copy(); cell.alpha_composite(v.resize((32, 26), Image.NEAREST), (T, 22))   # (en su casilla, como en el juego: x2)
        x = 12 + i * (tile.width * Z + 12)
        out.alpha_composite(cell.resize((cell.width * Z, cell.height * Z), Image.NEAREST), (x, 30)); dd.text((x, 10), k, fill=(240, 240, 240))
    out.save("work/capturas/cuaderno_variantes.png")
    if "--install" in sys.argv:
        k = sys.argv[sys.argv.index("--install") + 1]; VARIANTS[k].save("work/blocks/cuaderno.png"); print("->", k)
