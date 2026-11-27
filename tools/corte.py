#!/usr/bin/env python3
"""Los cortes de espada en el mapa (MGSlash, escenas.rb: el Ninja contra REX, el pasillo de los muertos, Ocelot...): un tajo en arco que
se abre de un extremo al otro y se apaga, grueso en medio y afilado en las puntas, dibujado en pixeles de arte (x2), sin girar la imagen:
la forma se calcula ya en su angulo. Dos direcciones: horizontal (h) y diagonal (d, de arriba a la izquierda abajo a la derecha; la
otra diagonal, en espejo). Dos versiones:
  A: blanco con el borde y un halo azul palido (la hoja de alta frecuencia)
  B: blanco con el borde gris, sin halo, y unas chispas al final
Salida: work/capturas/corte_variantes.gif y .png (sobre una captura del hangar) y, con --install <v>, Graphics/Pictures/corte_h.png y
corte_d.png (tiras de FRAMES fotogramas de 192x192). Uso: python3 tools/corte.py [--install A]"""
import sys
import numpy as np
from PIL import Image, ImageDraw

S, FRAMES = 96, 6                                                               # (lienzo de arte por fotograma; x2 en el juego)
OPEN = [0.35, 0.7, 1, 1, 1, 1]                                                  # cuanto del arco se ve (se abre de un extremo al otro)
THICK = [1, 1, 1, 0.7, 0.45, 0.22]                                              # y su grosor (se apaga adelgazando)
FADE = [1, 1, 1, 0.9, 0.75, 0.5]

def arc(angle):
    t = np.linspace(0, 1, 220)
    x, y = (t - 0.5) * 84, 8 - 32 * (t - 0.5) ** 2                              # (un arco suave y largo: 84 px de cuerda, combado 8 px; el autor:
                                                                                #   "mas finos y largos")
    a = np.radians(angle); c, s = np.cos(a), np.sin(a)
    return t, x * c - y * s + S / 2, x * s + y * c + S / 2

def frame(v, angle, f, rng):
    t, xs, ys = arc(angle)
    keep = t <= OPEN[f]; t, xs, ys = t[keep], xs[keep], ys[keep]
    w = 1.7 * THICK[f] * np.sin(np.pi * t) ** 0.8                              # (grueso en medio y afilado en las puntas)
    yy, xx = np.mgrid[0:S, 0:S]
    d = np.sqrt((xx[..., None] - xs) ** 2 + (yy[..., None] - ys) ** 2) - w     # (distancia al borde del tajo)
    d = d.min(-1)
    im = np.zeros((S, S, 4), np.uint8); fa = FADE[f]
    if v == "A":
        im[d <= 2.5] = (150, 205, 245, int(70 * fa))                           # el halo
        im[d <= 1.0] = (196, 236, 255, int(230 * fa))                          # el borde
    else:
        im[d <= 1.0] = (196, 202, 214, int(230 * fa))
    im[d <= 0] = (255, 255, 255, int(255 * fa))                                # el filo, blanco
    if v == "B" and f >= 3:                                                     # (chispas, al final)
        for _ in range(4):
            i = rng.integers(len(xs)); px, py = int(xs[i] + rng.integers(-5, 6)), int(ys[i] + rng.integers(-5, 6))
            if 0 <= px < S and 0 <= py < S: im[py, px] = (255, 250, 220, int(255 * fa))
    return Image.fromarray(im).resize((S * 2, S * 2), Image.NEAREST)

def strip(v, angle):
    rng = np.random.default_rng(7); out = Image.new("RGBA", (S * 2 * FRAMES, S * 2), (0, 0, 0, 0))
    for f in range(FRAMES): out.alpha_composite(frame(v, angle, f, rng), (f * S * 2, 0))
    return out

ANGLES = {"h": 0, "d": 40}
if __name__ == "__main__":
    bg = Image.open("work/capturas/fox_2.png").convert("RGBA")
    gif, sheet = [], Image.new("RGBA", (512 * 2 + 16, 384), (30, 30, 30, 255))
    for i, v in enumerate("AB"):
        for f in range(FRAMES):
            fr = Image.new("RGBA", (512 * 2 + 16, 384), (30, 30, 30, 255))
            for j, w in enumerate("AB"):
                b = bg.copy()
                b.alpha_composite(frame(w, ANGLES["h"], f, np.random.default_rng(7)), (60, 100))
                b.alpha_composite(frame(w, ANGLES["d"], f, np.random.default_rng(7)).transpose(Image.FLIP_LEFT_RIGHT), (280, -20))
                b.alpha_composite(frame(w, ANGLES["d"], f, np.random.default_rng(7)), (300, 170))
                ImageDraw.Draw(b).text((6, 4), w, fill="white"); fr.alpha_composite(b, (j * 528, 0))
                if f == 2: sheet.alpha_composite(b, (j * 528, 0))
            gif.append(fr.convert("RGB"))
        break
    gif[0].save("work/capturas/corte_variantes.gif", save_all=True, append_images=gif[1:] + [gif[-1]] * 3, duration=70, loop=0)
    sheet.save("work/capturas/corte_variantes.png")
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]
        for k, a in ANGLES.items(): strip(v, a).save(f"game/Graphics/Pictures/corte_{k}.png")
