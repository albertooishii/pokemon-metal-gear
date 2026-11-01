#!/usr/bin/env python3
"""Snake atado en la maquina de tortura (MGS1, cap. 14: le capturan tras la emboscada de Wolf): su sprite de frente (snake_walk.png)
con los brazos abiertos a la altura de los hombros, como el Jefe DARPA en el recuerdo de la fuga (tools/anderson_arms.py). Se quitan los
brazos caidos y se dibujan extendidos con los mismos colores, con la mano al final. Dos variantes:
  A: con el traje de infiltracion (manga azul y guante gris)
  B: sin la parte de arriba del traje (MGS1: "No tiene la parte superior de su traje"): torso y brazos en piel, con el cinturon y el
     pantalon del traje.
Charset con el mismo fotograma en todo. Salida: work/capturas/snake_atado_<v>.png y, sobre la maquina (subido como en la sala,
tortura_events STRAP_Y), work/capturas/snake_atado_maquina.png; con --install <v>, Characters/snake_atado.png.
Uso: python3 tools/snake_atado.py [--install A|B]"""
import sys
import numpy as np
from PIL import Image

OUT = (2, 1, 3, 255)
SUIT = ((50, 68, 93, 255), (44, 59, 84, 255), (36, 48, 74, 255))          # manga: luz, medio, sombra (los del traje)
GLOVE, GLOVE_D = (93, 92, 91, 255), (60, 58, 58, 255)
SKIN = ((222, 180, 154, 255), (210, 165, 139, 255), (172, 126, 101, 255))   # piel: luz, medio (la de su cara), sombra
SKIN_LINE = (140, 96, 76, 255)                                             # (los pliegues del pecho y del vientre)
src = np.asarray(Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA"))[0:64:2, 0:64:2].copy()   # (x2 -> arte)


def frame(v):
    f = src.copy()
    f[18:24, :12] = 0; f[18:24, 20:] = 0                                    # fuera los brazos caidos (y las manos)
    for y in range(19, 24):                                                 # costados del tronco, ya sin brazos
        for x, inner in ((11, 12), (20, 19)):
            if f[y, inner, 3]: f[y, x] = OUT
    if v == "B":                                                            # sin la parte de arriba: los hombros y el tronco, en piel (hasta el
        for x in (9, 10, 21, 22): f[16, x] = SKIN[0] if x < 16 else SKIN[2] #   cinturon, fila 23); su contorno, el de siempre
        for y in range(17, 23):
            for x in range(12, 20):
                if y == 17 and 14 <= x <= 17: continue                      # (el cuello, como esta)
                if f[y, x, 3] and f[y, x, 0] > 10:
                    f[y, x] = SKIN[0] if x <= 13 else SKIN[2] if x >= 18 else SKIN[1]
        f[19, 13:15] = SKIN_LINE; f[19, 17:19] = SKIN_LINE                  # el pecho
        f[20:23, 15] = SKIN_LINE[:3] + (255,); f[21, 14] = SKIN[2]; f[21, 17] = SKIN[2]   # y el vientre
    tones = SKIN if v == "B" else SUIT
    hand, hand_d = (SKIN[1], SKIN[2]) if v == "B" else (GLOVE, GLOVE_D)
    for side in (-1, 1):                                                    # brazos extendidos: filas 17-21 (contorno, tres tonos, contorno)
        xs = range(3, 12) if side < 0 else range(20, 29)
        for x in xs:
            f[17, x] = OUT; f[18, x] = tones[0]; f[19, x] = tones[1]; f[20, x] = tones[2]; f[21, x] = OUT
        hx = 0 if side < 0 else 29                                          # la mano, al final (redondeada)
        f[17:22, hx:hx + 3] = OUT
        f[18:21, hx + (1 if side < 0 else 0):hx + (3 if side < 0 else 2)] = hand
        f[20, hx + (1 if side < 0 else 0):hx + (3 if side < 0 else 2)] = hand_d
        for yy in (17, 21): f[yy, hx if side < 0 else hx + 2] = 0
    for x in (9, 10, 21, 22): f[17, x] = tones[0]                          # (el hombro sigue en el brazo, sin raya entre los dos)
    return Image.fromarray(f, "RGBA").resize((64, 64), Image.NEAREST)


def sheet(fr):
    s = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4): s.alpha_composite(fr, (c * 64, r * 64))
    return s


if "--install" in sys.argv:
    v = sys.argv[sys.argv.index("--install") + 1]
    sheet(frame(v)).save("game/Graphics/Characters/snake_atado.png"); print("game/Graphics/Characters/snake_atado.png")
else:
    room = Image.open("work/blocks/tortura_preview.png").convert("RGBA")
    G = 32; mx, my, dy = 7, 5, -42                                          # (la maquina y lo que sube: tortura_events.rb)
    shots = []
    for v in ("A", "B"):
        fr = frame(v); sheet(fr).save(f"work/capturas/snake_atado_{v}.png")
        r = room.copy(); r.alpha_composite(fr, (mx * G + G // 2 - 32, (my + 1) * G - 64 + dy))
        shots.append(r.crop((4 * G, 1 * G, 11 * G, 7 * G)).resize((7 * G * 3, 6 * G * 3), Image.NEAREST))
    out = Image.new("RGBA", (shots[0].width * 2 + 24, shots[0].height), (22, 26, 30, 255))
    out.alpha_composite(shots[0], (0, 0)); out.alpha_composite(shots[1], (shots[0].width + 24, 0))
    out.convert("RGB").save("work/capturas/snake_atado_maquina.png"); print("work/capturas/snake_atado_maquina.png")
