#!/usr/bin/env python3
"""Plano esquematico del Canon (MGS1, cap. 7), para aprobar la distribucion antes del arte. De sur a norte: la salida de
la puerta de carga del Hangar, las rocas con los Voltorb enterrados, el campo nevado con lomas y la explanada del tanque
de Vulcan Raven, ante la fachada del Almacen de Cabezas Nucleares. Salida: work/capturas/canon_plano.png.
Uso: python3 tools/canon_plan.py"""
from PIL import Image, ImageDraw, ImageFont
T, W, H = 18, 34, 58
F = ImageFont.truetype("game/Fonts/power clear.ttf", 15)
im = Image.new("RGB", (W * T + 420, H * T), (26, 28, 32)); d = ImageDraw.Draw(im, "RGBA")
def box(x0, y0, x1, y1, fill, label="", out=None, fc=(20, 20, 24)):
    d.rectangle((x0 * T, y0 * T, (x1 + 1) * T - 1, (y1 + 1) * T - 1), fill=fill, outline=out)
    if label:
        d.multiline_text(((x0 + x1 + 1) * T / 2, (y0 + y1 + 1) * T / 2), label, font=F, fill=fc, anchor="mm", align="center")
CLIFF, SNOW, DRIFT, ROCK = (70, 74, 82), (214, 220, 228), (176, 186, 198), (110, 112, 118)
box(0, 0, W - 1, H - 1, CLIFF)
# suelo de nieve por tramos (de x0 a x1): explanada, campo nevado (se estrecha) y la zona de las rocas
for y in range(7, 23): box(4, y, 29, y, SNOW)
for y, (x0, x1) in zip(range(23, 37), [(6, 27), (7, 26), (7, 26), (8, 25), (8, 25), (9, 24), (9, 24), (9, 24), (9, 24), (8, 25), (8, 25), (7, 26), (6, 27), (6, 27)]):
    box(x0, y, x1, y, SNOW)
for y in range(37, 55): box(5, y, 28, y, SNOW)
for y in range(55, 57): box(13, y, 20, y, SNOW)
# Almacen de Cabezas Nucleares: fachada y su puerta (al norte)
box(9, 1, 24, 6, (120, 126, 136), "ALMACÉN DE CABEZAS NUCLEARES\n(fachada)", fc=(240, 240, 240))
box(15, 5, 18, 6, (40, 44, 50), "puerta", fc=(230, 230, 230))
# explanada del tanque: deposito cilindrico con tuberias (NE) y casetas a los lados
box(23, 9, 25, 13, (150, 156, 164), "depósito")
box(20, 12, 22, 13, (130, 136, 144), "tubos")
box(4, 19, 6, 21, (120, 110, 96), "caseta", fc=(240, 240, 240))
box(27, 21, 29, 23, (120, 110, 96), "caseta", fc=(240, 240, 240))
box(14, 12, 18, 16, (96, 104, 74), "TANQUE M1\n(Raven)", fc=(235, 235, 235))
# lomas de nieve del campo (no se cruzan: hay que rodearlas por sus huecos)
for (x0, x1, y) in ((7, 13, 26), (17, 25, 26), (9, 17, 30), (21, 24, 30), (6, 11, 34), (15, 26, 34)):
    box(x0, y, x1, y, DRIFT, "loma" if x1 - x0 > 4 else "")
# rocas del sur (como MGS1: dos a la izquierda, una a la derecha y una en el centro)
box(10, 40, 14, 43, ROCK, "roca", fc=(235, 235, 235)); box(9, 46, 13, 48, ROCK, "roca", fc=(235, 235, 235))
box(24, 41, 27, 46, ROCK, "roca", fc=(235, 235, 235)); box(17, 38, 20, 40, ROCK, "roca", fc=(235, 235, 235))
# salida a la puerta de carga (la compuerta del Hangar)
box(15, 57, 18, 57, (150, 120, 80), "a la puerta de carga", fc=(240, 240, 240))
# Voltorb enterrados (V), objetos camuflados (O) y objetos a la vista (R racion, Ch chaff, Gr granada, Pb Poke Balls)
for (x, y) in ((14, 51), (19, 50), (16, 47), (21, 45), (15, 44), (22, 49), (18, 42)):
    box(x, y, x, y, (232, 88, 70), "V", fc=(255, 255, 255))
for (x, y) in ((12, 52), (25, 50)):
    box(x, y, x, y, (240, 200, 70), "O")
for (x, y, t) in ((7, 45, "R"), (21, 10, "R"), (27, 10, "Ch"), (27, 13, "Gr"), (8, 9, "Gr"), (6, 16, "Gr"), (26, 19, "Gr")):
    box(x, y, x, y, (90, 190, 110), t)
box(16, 54, 17, 54, (255, 255, 255), "Snake ↑")
box(13, 21, 20, 21, (255, 255, 255, 60), "Raven se presenta aquí")
x0L = W * T + 12; L = lambda i, t: d.multiline_text((x0L, 10 + i * 64), t, font=F, fill=(235, 235, 235), spacing=4)
L(0, "PLANO del Cañón (34x58).\nBlanco: nieve. Gris oscuro: paredes de roca\ndel cañón (no se pasan).")
L(1, "Sur: sales de la puerta de carga entre rocas.\nV = Voltorb enterrados (detector / gafas),\nO = objetos camuflados.")
L(2, "Al llegar llama Garganta Profunda (sin cara,\nsolo ruido): «¡Cuidado, Snake! Hay minas...»\ny avisa del tanque.")
L(3, "Centro: campo nevado que se estrecha, con\nlomas que hay que rodear (las huellas del\ntanque van por el medio).")
L(4, "Norte: explanada del combate con el tanque de\nVulcan Raven; depósito con tuberías (NE) y una\ncaseta a cada lado.")
L(5, "R ración, Ch chaff, Gr granadas (como en MGS1).\nAl fondo, la puerta del Almacén de Cabezas\nNucleares.")
L(6, "Raven sale con el tanque por la explanada y se\npresenta: «Este es territorio de Raven».")
L(7, "Pendiente de decidir: cómo es el combate con\nel tanque (minijuego tipo Ocelot + combate\nPokémon).")
im.save("work/capturas/canon_plano.png")
print("plano del Canon listo")
