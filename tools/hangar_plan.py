#!/usr/bin/env python3
"""Plano esquematico del Hangar de tanques 1F (v2), para aprobar la distribucion antes del arte.
Salida: work/capturas/hangar_plano_v2.png. Uso: python3 tools/hangar_plan.py"""
from PIL import Image, ImageDraw, ImageFont
T, W, H = 24, 36, 30
F = ImageFont.truetype("game/Fonts/power clear.ttf", 16)
im = Image.new("RGB", (W * T, H * T + 150), (26, 28, 32)); d = ImageDraw.Draw(im, "RGBA")
def box(x0, y0, x1, y1, fill, label="", out=None, fc=(20, 20, 24)):
    d.rectangle((x0 * T, y0 * T, (x1 + 1) * T - 1, (y1 + 1) * T - 1), fill=fill, outline=out)
    if label:
        cx, cy = (x0 + x1 + 1) * T / 2, (y0 + y1 + 1) * T / 2
        d.multiline_text((cx, cy), label, font=F, fill=fc, anchor="mm", align="center")
WALL, FLOOR, CAT, STAIR, DOOR = (64, 70, 80), (118, 126, 132), (150, 164, 196), (204, 202, 140), (196, 84, 74)
box(0, 0, W - 1, H - 1, WALL)
box(2, 6, 33, 27, FLOOR)                                                       # suelo 1F
box(14, 1, 21, 5, (92, 170, 220), "ASCENSOR\n1 / B1 / B2")
box(15, 28, 20, 29, (150, 120, 80), "portón (cerrado)", fc=(235, 235, 235))
# pasarelas 2F (anillo)
box(2, 6, 4, 21, CAT, "pasarela\n2F")
box(5, 6, 6, 6, CAT)                                                           # descanso de la escalera oeste
box(31, 6, 33, 21, CAT, "pasarela\n2F")
box(22, 5, 33, 8, CAT, "pasarela norte 2F")
d.rectangle((2 * T, 22 * T, 34 * T - 1, 24 * T - 1), fill=CAT + (170,), outline=(70, 80, 110))
d.text((17 * T, 22.5 * T), "pasarela sur 2F = PUENTE (se pasa por encima y por debajo)", font=F, fill=(20, 20, 24), anchor="mm")
for px in (8, 14, 21, 27): box(px, 23, px, 23, (70, 78, 96))                    # pilares (bloquean abajo)
box(5, 7, 6, 8, STAIR, "esc.")                                                 # escaleras: suben hacia arriba hasta su descanso
box(29, 9, 30, 10, STAIR, "esc.")
# puertas con tarjeta
box(0, 9, 1, 11, DOOR, "1", fc=(240, 240, 240)); box(34, 12, 35, 14, DOOR, "2", fc=(240, 240, 240))
box(25, 3, 28, 4, (120, 90, 140), "Cañón", fc=(240, 240, 240))
# centro (como MGS1)
box(8, 12, 12, 16, (96, 104, 74), "tanque\nM1", fc=(235, 235, 235))
box(15, 13, 16, 15, (160, 124, 76), "cajas")
cx, cy, r = 24.5, 16.5, 3.3
d.ellipse(((cx - r) * T, (cy - r * 0.8) * T, (cx + r) * T, (cy + r * 0.8) * T), outline=(210, 214, 220), width=3)
box(23, 14, 25, 17, (120, 104, 112), "grúa", fc=(240, 240, 240))
d.text((cx * T, (cy + 2.9) * T), "plataforma giratoria", font=F, fill=(40, 40, 44), anchor="mm")
# objetos, camaras, guardias, conductos
for (x, y, t, c) in ((23, 6, "R", (90, 190, 110)), (23, 8, "C", (90, 190, 110)), (12, 7, "P", (90, 190, 110)),
                     (8, 6, "cam", (230, 200, 60)), (26, 11, "cam", (230, 200, 60)),
                     (19, 10, "G", (210, 60, 60)), (7, 19, "G", (210, 60, 60)), (27, 20, "G", (210, 60, 60))):
    box(x, y, x, y, c, t, fc=(20, 20, 24))
box(32, 6, 32, 6, (255, 255, 255), "↓"); box(30, 17, 30, 17, (255, 255, 255), "←")
d.rectangle((31 * T, 16 * T, 34 * T - 1, 18 * T - 1), outline=(255, 255, 255), width=2)          # tramo de la pasarela este que va como puente
y0 = H * T + 8; L = lambda i, t: d.text((10, y0 + i * 22), t, font=F, fill=(235, 235, 235))
L(0, "PLANO v2 Hangar de tanques 1F (36x30). Gris: suelo. Azul claro: pasarelas 2F (anillo oeste-sur-este-norte), con barandilla.")
L(1, "Pasarela sur: puente con pilares; por debajo se llega al portón. Amarillo: escaleras (2 filas, suben hacia arriba a su descanso).")
L(2, "Rojo: puertas con tarjeta (1 al almacén oeste y 2 al este, a la altura de la pasarela). Morado: puerta al Cañón (norte).")
L(3, "Blanco: ↓ cae Snake del conducto de arriba (NE); ← sale el de abajo a ras de suelo, bajo la pasarela este (ahí, puente).")
L(4, "R/C/P: ración, chaff, Poké Balls. cam: cámaras. G: guardias del suelo. Centro como MGS1: tanque M1, cajas y grúa en la giratoria.")
im.save("work/capturas/hangar_plano_v2.png")
