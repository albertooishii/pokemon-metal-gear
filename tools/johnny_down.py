#!/usr/bin/env python3
"""Johnny Sasaki tirado en el suelo de la celda, sin uniforme (MGS1: la mujer le ha quitado la ropa): el soldado caido de
interior (genome_down_interior.png, con sus estrellitas) recoloreado: pelo y cara al aire y el cuerpo en piel, desnudo, con
los pixeles de censura (mosaico animado, cambia en cada fotograma) en la entrepierna.
Por zonas del fotograma (cabeza a la izquierda, boca arriba): nuca -> pelo, resto de la cabeza -> cara; el resto -> piel. Salida: Characters/johnny_down.png. Uso: python3 tools/johnny_down.py [--preview]"""
import sys
import numpy as np
from PIL import Image

SRC = "game/Graphics/Characters/genome_down_interior.png"
SKIN = [(236, 198, 168), (214, 162, 130), (176, 122, 96), (128, 84, 68)]     # de luz a sombra
HAIR = [(98, 74, 56), (74, 54, 42), (54, 40, 32)]
MOSAIC = [(250, 220, 196), (176, 120, 96), (240, 192, 166), (138, 90, 72), (246, 208, 182)]   # censura: bloques de 2x2 que contrasten con la piel
CENSOR, CW, CH = (30, 19), 2, 3                                              # esquina del mosaico y bloques de ancho y alto (4x6 de arte; las piernas, a la vista)
HAIR_X, HEAD_X, HIP_X, STARS_Y = 16, 24, (31, 33), 14                          # columnas del fotograma (arte, 48 de ancho); encima, las estrellitas

def lum(c): return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
def pick(ramp, c, lo, hi):                                                   # tono de la rampa segun la luz del pixel original
    k = int((1 - min(max((lum(c) - lo) / (hi - lo), 0), 1)) * (len(ramp) - 1) + 0.5)
    return ramp[k]

def recolor(frame):
    a = frame.copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            r, g, b, al = (int(v) for v in a[y, x])
            if al < 255 or (r, g, b) == (0, 0, 0): continue                     # sombra y contorno, igual
            if y < STARS_Y: continue                                                  # estrellitas
            if (r, g, b) in ((248, 248, 240), (248, 248, 248), (232, 224, 216)) or (r > 180 and g < 170 and x < HEAD_X): continue   # ojos y boca
            if x < HAIR_X: new = pick(HAIR, (r, g, b), 30, 100)
            elif x < HEAD_X: new = SKIN[2] if x == HAIR_X else SKIN[1]              # cara lisa (sin las costuras del pasamontanas)
            elif x < HIP_X[0]: new = SKIN[1] if 16 < y < 27 else SKIN[0]             # tronco liso (sin el chaleco); los brazos, a la luz
            else: new = pick(SKIN, (r, g, b), 30, 150)
            a[y, x, :3] = new
    return a

def censor(a, k):                                                            # mosaico: 2x2 bloques de 2x2, cada fotograma distinto
    cx, cy = CENSOR
    for by in range(CH):
        for bx in range(CW):
            a[cy + by * 2:cy + by * 2 + 2, cx + bx * 2:cx + bx * 2 + 2] = MOSAIC[(k * 2 + bx * 3 + by * 4 + bx * by) % len(MOSAIC)] + (255,)
    return a

im = np.asarray(Image.open(SRC).convert("RGBA"))[::2, ::2]                   # (x2 -> arte)
FW, FH = im.shape[1] // 4, im.shape[0] // 4
out = im.copy()
for r in range(4):
    for c in range(4):
        out[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = censor(recolor(im[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW]), c)
big = Image.fromarray(out, "RGBA").resize((out.shape[1] * 2, out.shape[0] * 2), Image.NEAREST)
if "--preview" in sys.argv:
    big.save("work/capturas/johnny_down.png")
else:
    big.save("game/Graphics/Characters/johnny_down.png")
print("johnny_down", big.size)
