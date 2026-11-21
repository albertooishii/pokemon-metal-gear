#!/usr/bin/env python3
"""La senal de Liquid en el codec (la llamada de Miller tras la tercera terminal PAL): sin su cara, la interferencia que se adueña del
retrato de Miller. Variantes (80x96, como los retratos), en el fondo del codec:
  A: ruido blanco con el tinte verde del codec (lo de ahora, mas apagado)
  B: el retrato de Miller roto en franjas desplazadas, medio comido por el ruido
  C: una silueta anonima (cabeza y hombros, sin rasgos) a contraluz tras el ruido
Uso: python3 tools/codec_liquid.py [--install A|B|C] -> work/capturas/codec_liquid_variantes.png"""
import sys, random
from PIL import Image, ImageDraw
random.seed(7)
W, H = 80, 96
GREEN = (120, 200, 150)

def noise(alpha=255, dark=0.0):
    im = Image.new("RGBA", (W, H)); px = im.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            v = random.randint(20, 200) * (1 - dark)
            c = (int(v * GREEN[0] / 255 * 0.9 + 10), int(v * GREEN[1] / 255 + 10), int(v * GREEN[2] / 255 * 0.9 + 10), alpha)
            for dy in (0, 1):
                for dx in (0, 1): px[x + dx, y + dy] = c
    return im

def scan(im):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 3): d.line((0, y, W - 1, y), fill=(0, 20, 10, 60))
    return im

def var_a(): return scan(noise())

def var_b():
    m = Image.open("game/Graphics/Pictures/codec_miller.png").convert("RGBA")
    out = Image.new("RGBA", (W, H))
    y = 0
    while y < H:                                                     # franjas desplazadas a los lados
        h = random.choice((2, 3, 4, 6, 8)); dx = random.choice((0, 0, 0, -2, 2, -4, 5))
        out.paste(m.crop((0, y, W, min(H, y + h))), (dx, y)); y += h
    n = noise(170)
    mask = Image.new("L", (W, H)); md = ImageDraw.Draw(mask)
    for _ in range(7):                                              # el ruido se lo va comiendo a bandas
        yy = random.randint(0, H - 1); md.rectangle((0, yy, W, yy + random.randint(2, 6)), fill=200)
    out = Image.composite(n, out, mask)
    return scan(out)

def var_c():
    im = noise(255, dark=0.15)
    sil = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(sil)
    col = (8, 22, 14, 250)
    d.ellipse((24, 14, 56, 52), fill=col)                            # cabeza, sin rasgos
    d.rectangle((34, 48, 46, 60), fill=col)                          # cuello
    d.pieslice((4, 54, 76, 140), 180, 360, fill=col)                 # hombros
    rim = Image.new("RGBA", (W, H)); rd = ImageDraw.Draw(rim)        # contraluz: el borde de arriba, algo claro
    rd.arc((24, 14, 56, 52), 200, 340, fill=(150, 220, 175, 200), width=1)
    rd.arc((4, 54, 76, 140), 200, 340, fill=(120, 190, 150, 160), width=1)
    im.alpha_composite(sil); im.alpha_composite(rim)
    im.alpha_composite(noise(40))                                    # el ruido, tambien por encima
    return scan(im)

V = {"A": var_a(), "B": var_b(), "C": var_c()}
if __name__ == "__main__":
    bg = Image.open("game/Graphics/Pictures/codec_bg.png").convert("RGBA")
    Z = 2; cells = []
    for k, v in V.items():
        v.save(f"work/gemini/codec_liquid/{k}.png")
        b = bg.copy(); b.alpha_composite(v, (64, 70))
        b.alpha_composite(Image.open("game/Graphics/Pictures/codec_snake.png").convert("RGBA"), (368, 70))
        cells.append((k, b.crop((40, 50, 472, 190)).resize((432 * Z, 140 * Z), Image.NEAREST), v.resize((W * 4, H * 4), Image.NEAREST)))
    out = Image.new("RGBA", (432 * Z + W * 4 + 30, len(cells) * (H * 4 + 30) + 10), (30, 34, 40, 255)); d = ImageDraw.Draw(out)
    for i, (k, full, big) in enumerate(cells):
        y = 10 + i * (H * 4 + 30)
        d.text((10, y), k, fill=(240, 240, 240)); out.alpha_composite(full, (10, y + 16)); out.alpha_composite(big, (432 * Z + 20, y + 16))
    out.save("work/capturas/codec_liquid_variantes.png"); print("work/capturas/codec_liquid_variantes.png")
    if "--install" in sys.argv:
        k = sys.argv[sys.argv.index("--install") + 1]; V[k].save("game/Graphics/Pictures/codec_liquid.png"); print("->", k)
