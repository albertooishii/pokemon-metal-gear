#!/usr/bin/env python3
"""Taquilla de acero de MGS1 (en la que uno se esconde): una persona de alta (1 casilla de ancho, 2 de alto) y una puerta con la bisagra
siempre a la izquierda. Charset de 4 filas (como las puertas de hoja: abajo cerrada, izquierda entreabierta, derecha casi abierta, arriba
abierta), la misma en las 4 columnas. En 3/4 de Blanco/Negro: tapa con luz, frente en sombra que se oscurece hacia abajo, rejillas arriba,
tirador a la derecha; al abrirse, la puerta gira hacia fuera sobre la bisagra y deja ver el hueco en sombra (pared del fondo y un colgador).
Salida: work/capturas/taquilla.gif y, con --install, Graphics/Characters/taquilla.png.
Uso: python3 tools/locker_sprite.py [--install]"""
import sys
from PIL import Image, ImageDraw
AW, AH = 32, 48                                                         # vineta de arte (x2 en el juego): mas alta que la de los personajes
X0, X1, TOP, BOT = 8, 23, 8, 47                                         # la taquilla: 16 de ancho, 40 de alto (algo mas alta que Snake), de pie en la casilla
LID = 5
OUT, LID_C, LID_HI, EDGE = (60, 69, 73), (174, 184, 188), (200, 208, 211), (210, 218, 221)
FRONT0, FRONT1, DARK, BACK0, BACK1 = (143, 154, 159), (106, 117, 122), (78, 88, 93), (34, 40, 44), (52, 60, 65)

def lerp(c0, c1, f): return tuple(int(a + (b - a) * f) for a, b in zip(c0, c1))

def frame(open_k):                                                      # open_k: 0 cerrada ... 3 abierta
    im = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=c + (255,) if len(c) == 3 else c)
    R(X0, TOP, X1, TOP + LID - 1, LID_C); R(X0, TOP, X1, TOP, LID_HI)   # tapa con luz
    R(X0, TOP + LID, X1, TOP + LID, EDGE)                               # canto iluminado
    F0 = TOP + LID + 1
    for y in range(F0, BOT + 1):                                        # el hueco de dentro (se ve al abrir): el fondo en sombra
        R(X0 + 1, y, X1 - 1, y, lerp(BACK1, BACK0, (y - F0) / (BOT - F0)))
    R(X0 + 3, F0 + 3, X1 - 3, F0 + 3, (96, 104, 108)); R(X0 + 7, F0 + 4, X0 + 8, F0 + 7, (120, 128, 132))   # barra y colgador
    R(X0 + 1, BOT - 2, X1 - 1, BOT - 1, (26, 30, 33))                   # el suelo de dentro
    w = [14, 9, 5, 2][open_k]                                           # ancho de la puerta vista de frente (gira sobre la bisagra izquierda)
    px0, px1 = X0 + 1, X0 + w
    if open_k == 3: px0, px1 = X0 - 2, X0                               # (abierta del todo: su canto, por fuera, a la izquierda)
    for y in range(F0, BOT):
        R(px0, y, px1, y, lerp(FRONT0, FRONT1, (y - F0) / (BOT - F0)) if open_k < 2 else lerp(DARK, BACK1, (y - F0) / (BOT - F0)))
    if open_k < 2:                                                      # rejillas y tirador (a la derecha de la puerta)
        for k in range(3): R(px0 + 2, F0 + 3 + k * 2, px1 - 2, F0 + 3 + k * 2, DARK)
        R(px1 - 2, F0 + 15, px1 - 1, F0 + 21, (70, 80, 85)); R(px1 - 2, F0 + 15, px1 - 2, F0 + 21, (196, 204, 207))
    d.rectangle((X0, TOP, X1, BOT), outline=OUT + (255,))               # contorno en un tono oscuro del acero (nada negro)
    if open_k < 3:                                                      # (las bisagras, a la izquierda)
        for hy in (F0 + 4, BOT - 6): R(X0 + 1, hy, X0 + 1, hy + 2, (196, 204, 207))
    if open_k == 3: d.rectangle((px0 - 1, F0, px1, BOT - 1), outline=OUT + (255,)); R(px0, F0 + 1, px1 - 1, BOT - 2, (122, 132, 137))
    elif open_k: d.line((px1 + 1, F0, px1 + 1, BOT - 1), fill=OUT + (255,))   # (el canto de la puerta, sobre el hueco)
    return im

frames = [frame(k) for k in range(4)]
sheet = Image.new("RGBA", (AW * 4, AH * 4), (0, 0, 0, 0))
for r, k in enumerate((0, 1, 2, 3)):                                    # filas: abajo, izquierda, derecha, arriba (OPEN_LEAF)
    for c in range(4): sheet.alpha_composite(frames[k], (c * AW, r * AH))
sheet = sheet.resize((AW * 8, AH * 8), Image.NEAREST)
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/taquilla.png")
# vista para el autor: dos taquillas juntas (la de la derecha abriendose y cerrandose), sobre la moqueta del laboratorio
bg = Image.open("work/blocks/lab_preview.png").convert("RGBA").crop((8 * 32, 0 * 32, 13 * 32, 6 * 32))
gif = []
for k in (0, 0, 1, 2, 3, 3, 3, 2, 1, 0):
    f = bg.copy()
    f.alpha_composite(frames[0].resize((64, 96), Image.NEAREST), (1 * 32 - 16, 4 * 32 - 96))
    f.alpha_composite(frames[k].resize((64, 96), Image.NEAREST), (2 * 32 - 16, 4 * 32 - 96))
    gif.append(f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("RGB"))
gif[0].save("work/capturas/taquilla.gif", save_all=True, append_images=gif[1:], duration=180, loop=0)
print("taquilla lista")
