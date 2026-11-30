#!/usr/bin/env python3
"""Las dos maquinas de Otacon de su laboratorio (el autor: donde estaba la mesa de la salita, contra la pared del fondo, una al lado de la otra):
la de revivir fosiles (el fosil flotando en un cilindro de cristal con liquido verde) y la de cambiar formas, tambien las regionales (un arco
de escaner sobre una plataforma luminosa, con el holograma de dos flechas en circulo). Las A elegidas por el autor, en 3/4 como el resto (el
autor): cajas con tapa ancha con luz y frente en sombra, cilindros con su elipse arriba y sombreados de lado. Cada una, 2x3 casillas (32x48
pixeles de arte), con el acero y las pantallas de las consolas del laboratorio (tools/blocks/lab_blocks.py), contornos en un tono oscuro del
propio acero (nada negro) y su sombra al suelo.
Salida: work/capturas/maquinas_lab.png (de cerca y en su sitio, sobre la vista del laboratorio); --install: work/blocks/maquina_fosil.png y
maquina_forma.png, que pinta lab_blocks.py.
Uso: PYTHONPATH=tools/pilfix python3 tools/maquinas_lab.py [--install]"""
import sys
from PIL import Image, ImageDraw

W, H = 32, 48
C = lambda h, a=255: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
STEEL = dict(top=C("#b3c3c1"), edge=C("#d6e2df"), mid=C("#8a9a98"), front=C("#5e6e6c"), low=C("#3a4746"), line=C("#222c2b"))
RAMP = [C("#3a4746"), C("#4b5a58"), C("#5e6e6c"), C("#8a9a98"), C("#b3c3c1"), C("#8a9a98"), C("#5e6e6c"), C("#4b5a58"), C("#3a4746")]
SCREEN, GLOW, DIM, ORANGE = C("#2c4a4c"), C("#7fe0d4"), C("#4fa39c"), C("#e0953a")


def box(d, x0, x1, y0, depth, height):
    """una caja de acero en 3/4: tapa (depth filas) con luz y su canto, frente (height filas) en sombra que se oscurece hacia abajo, los cantos
    de los lados a media luz y el contorno oscuro. Devuelve la fila donde empieza el frente"""
    y1 = y0 + depth + height
    d.rectangle((x0, y0, x1, y1), fill=STEEL["line"])
    d.rectangle((x0 + 1, y0 + 1, x1 - 1, y0 + depth), fill=STEEL["top"]); d.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=STEEL["edge"])
    d.line((x0 + 1, y0 + depth, x1 - 1, y0 + depth), fill=STEEL["edge"])                 # (el canto con luz entre tapa y frente)
    for y in range(y0 + depth + 1, y1):
        k = (y - y0 - depth - 1) / max(1, height - 2)
        d.line((x0 + 1, y, x1 - 1, y), fill=STEEL["mid"] if k < 0.12 else STEEL["front"] if k < 0.6 else STEEL["low"])
    d.line((x1 - 1, y0 + depth + 1, x1 - 1, y1 - 1), fill=STEEL["low"])                  # (el lado derecho, en sombra)
    return y0 + depth + 1


def cylinder(d, cx, rx, ytop, h, ry, ramp, top=None, outline=STEEL["line"]):
    """un cilindro vertical en 3/4: el cuerpo sombreado de lado (luz algo a la izquierda del centro), la boca de abajo redonda y, arriba, su
    elipse (top: su color; None, abierta)"""
    for x in range(cx - rx, cx + rx + 1):
        k = (x - (cx - rx)) / (2 * rx); c = ramp[min(len(ramp) - 1, int(k * len(ramp)))]
        dy = int(ry * (1 - ((x - cx) / (rx + 0.5)) ** 2) ** 0.5)
        d.line((x, ytop, x, ytop + h + dy), fill=c)
    d.arc((cx - rx, ytop + h - ry, cx + rx, ytop + h + ry), 0, 180, fill=outline)
    d.line((cx - rx, ytop, cx - rx, ytop + h), fill=outline); d.line((cx + rx, ytop, cx + rx, ytop + h), fill=outline)
    if top: d.ellipse((cx - rx, ytop - ry, cx + rx, ytop + ry), fill=top, outline=outline)


def screen(d, x0, y0, x1, y1, lines=2):
    d.rectangle((x0, y0, x1, y1), fill=STEEL["line"]); d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=SCREEN)
    for k in range(lines): d.line((x0 + 2, y0 + 2 + 2 * k, x1 - 2 - 3 * k, y0 + 2 + 2 * k), fill=GLOW if k == 0 else DIM)


def fosil():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fy = box(d, 1, 30, 27, 9, 11)                                        # la base: tapa ancha (el cilindro, encima) y frente con su panel
    screen(d, 4, fy + 2, 13, fy + 7)
    for k, c in enumerate((ORANGE, GLOW, ORANGE)): d.rectangle((17 + 3 * k, fy + 3, 18 + 3 * k, fy + 4), fill=c)
    for y in (fy + 2, fy + 4, fy + 6): d.line((26, y, 28, y), fill=STEEL["low"])   # (rejilla)
    d.rectangle((16, fy + 8, 26, fy + 9), fill=STEEL["line"])            # (la bandeja del fosil)
    d.ellipse((6, 29, 25, 35), fill=STEEL["low"], outline=STEEL["line"])   # el asiento del cilindro, hundido en la tapa
    cx, rx, ry = 15, 8, 3                                                # el cristal: el liquido verde dentro, el fosil y las burbujas
    glass = [C("#5e8a86", 230), C("#7fb0aa", 220), C("#a9d6cf", 210), C("#d8f3ee", 220), C("#a9d6cf", 210), C("#7fb0aa", 220),
             C("#5e8a86", 220), C("#4a6e6b", 230)]
    cylinder(d, cx, rx, 10, 21, ry, glass)
    liquid = [C("#2f6f68"), C("#3f8a80"), C("#4fa39c"), C("#6cc2b8"), C("#4fa39c"), C("#3f8a80"), C("#2f6f68"), C("#26584f")]
    cylinder(d, cx, rx - 1, 17, 14, ry - 1, liquid, top=C("#8fdcd2"), outline=C("#2f6f68"))   # (su superficie, una elipse clara)
    col, dark, light = C("#cbbd9c"), C("#7c6c50"), C("#efe4c8")         # el fosil (concha en espiral), flotando
    d.ellipse((cx - 5, 19, cx + 5, 29), fill=col, outline=dark)
    d.arc((cx - 3, 21, cx + 3, 27), 200, 520, fill=dark); d.ellipse((cx - 1, 23, cx + 1, 25), outline=dark)
    d.line((cx - 4, 22, cx - 3, 21), fill=light); d.point((cx - 2, 20), fill=light)
    for x, y in ((10, 27), (19, 22), (12, 18), (20, 29)): d.point((x, y), fill=C("#e8fffb", 230))
    d.line((cx - 5, 11, cx - 5, 28), fill=C("#ffffff", 140))             # (el brillo del cristal)
    cylinder(d, cx, rx + 1, 6, 4, ry + 1, RAMP, top=STEEL["top"])         # la tapa de arriba, un cilindro de acero, con su piloto
    d.ellipse((cx - 2, 5, cx + 2, 7), fill=GLOW)
    d.line((cx + 6, 4, cx + 11, 0), fill=STEEL["line"]); d.line((cx + 7, 4, cx + 12, 0), fill=STEEL["mid"])   # (el cable, a la pared)
    return im


def arrows(d, cx, cy):                                                   # el holograma: dos flechas en circulo (cambiar de forma)
    hl, hl2 = C("#9ff0e6", 190), C("#e0953a", 170)
    d.arc((cx - 7, cy - 6, cx + 7, cy + 6), 200, 340, fill=hl); d.polygon([(cx + 7, cy - 4), (cx + 9, cy - 1), (cx + 4, cy - 1)], fill=hl)
    d.arc((cx - 7, cy - 6, cx + 7, cy + 6), 20, 160, fill=hl2); d.polygon([(cx - 7, cy + 4), (cx - 9, cy + 1), (cx - 4, cy + 1)], fill=hl2)
    d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), outline=hl)


def forma():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fy = box(d, 1, 30, 29, 9, 9)                                         # la base: en la tapa, la plataforma luminosa (elipse, en 3/4)
    d.ellipse((6, 30, 25, 37), fill=C("#2c4a4c"), outline=GLOW); d.ellipse((9, 31, 22, 36), fill=C("#3f8a80")); d.ellipse((12, 32, 19, 35), fill=C("#6cc2b8"))
    screen(d, 4, fy + 2, 12, fy + 6, 1)
    for k, c in enumerate((GLOW, ORANGE)): d.rectangle((21 + 3 * k, fy + 3, 22 + 3 * k, fy + 4), fill=c)
    for y in range(10, 31, 3): d.line((7, y, 24, y), fill=C("#7fe0d4", 55))   # el haz del escaner, entre los pilares
    arrows(d, 15, 20)
    for x0 in (2, 25):                                                   # los dos pilares, en 3/4: tapa pequena arriba y frente con pilotos
        box(d, x0, x0 + 4, 6, 2, 26)
        for y in (15, 21, 27): d.point((x0 + 2, y), fill=GLOW)
    fy2 = box(d, 2, 29, 2, 4, 5)                                         # el travesano de arriba, con su pantalla
    screen(d, 11, fy2, 20, fy2 + 4, 1)
    return im


def shadow(im):                                                          # su sombra al suelo, justo debajo (gris azulado, borde suave)
    out = Image.new("RGBA", (W, H + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rectangle((2, H - 1, W - 3, H + 1), fill=(40, 52, 60, 70)); d.rectangle((4, H + 2, W - 5, H + 2), fill=(40, 52, 60, 40))
    out.alpha_composite(im, (0, 0)); return out


if __name__ == "__main__":
    m1, m2 = shadow(fosil()), shadow(forma())
    lab = Image.open("work/blocks/lab_preview.png").convert("RGBA")
    for k, m in enumerate((m1, m2)):                                     # (en x 2-3 y 4-5, con los pies en la fila 3)
        lab.alpha_composite(m.resize((m.width * 2, m.height * 2), Image.NEAREST), ((2 + 2 * k) * 32, 4 * 32 - 96))
    view = Image.new("RGBA", (300 + 12 + W * 10 + 12, 360), (20, 24, 30, 255))
    view.alpha_composite(lab.crop((0, 0, 300, 360)), (0, 0))
    z = Image.new("RGBA", (W * 10 + 12, H * 5), (16, 30, 30, 255))
    z.alpha_composite(fosil().resize((W * 5, H * 5), Image.NEAREST), (0, 0)); z.alpha_composite(forma().resize((W * 5, H * 5), Image.NEAREST), (W * 5 + 12, 0))
    view.alpha_composite(z, (312, 60))
    view.save("work/capturas/maquinas_lab.png")
    if "--install" in sys.argv:
        m1.save("work/blocks/maquina_fosil.png"); m2.save("work/blocks/maquina_forma.png"); print("instaladas")
