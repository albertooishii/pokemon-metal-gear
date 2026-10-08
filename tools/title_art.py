#!/usr/bin/env python3
"""Fondo de la pantalla de titulo (PULSA START) al estilo de la de MGS1 en pixel art B/N: paneles de datos rojizos
y cara de Snake en sombra. El logo lo dibuja el juego (MGIntro.draw_title), identico al de la intro del submarino.
Arte a 256x192, escalado x2. Salida: game/Graphics/Titles/title.png y start.png"""
import random
from PIL import Image, ImageDraw, ImageFont
W, H = 256, 192
FONT = "game/Fonts/power green.ttf"
random.seed(7)

def font(size): return ImageFont.truetype(FONT, size)
def text_layer(txt, size, fill, outline=None, ow=1, bold=False):
    f = font(size); l, t, r, b = f.getbbox(txt); w, h = r - l + 2 * ow + 2, b - t + 2 * ow + 2
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.text((ow - l, ow - t), txt, font=f, fill=255)
    if bold: d.text((ow - l + 1, ow - t), txt, font=f, fill=255)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if outline:
        o = Image.new("L", (w, h), 0)
        for dx in range(-ow, ow + 1):
            for dy in range(-ow, ow + 1): o.paste(m, (dx, dy), m)
        img.paste(Image.new("RGBA", (w, h), outline), (0, 0), o)
    fill_img = fill(w, h) if callable(fill) else Image.new("RGBA", (w, h), fill)
    img.paste(fill_img, (0, 0), m)
    return img

img = Image.new("RGBA", (W, H), (10, 4, 6, 255)); d = ImageDraw.Draw(img)
# rejilla tenue
for x in range(0, W, 8): d.line((x, 0, x, H), fill=(26, 8, 10))
for y in range(0, H, 8): d.line((0, y, W, y), fill=(26, 8, 10))
# paneles de datos: marcos y "lineas de texto" en rojos y naranjas
PAL = [(120, 30, 24), (170, 60, 30), (210, 110, 50), (90, 20, 20)]
for _ in range(26):
    x, y = random.randrange(0, W - 30), random.randrange(0, H - 16); w, h = random.randrange(24, 90), random.randrange(10, 46)
    c = random.choice(PAL)
    if random.random() < 0.5: d.rectangle((x, y, x + w, y + h), fill=(c[0] // 4, c[1] // 5, c[2] // 6))
    if random.random() < 0.6: d.rectangle((x, y, x + w, y + h), outline=c)
    for yy in range(y + 2, y + h - 1, 3):
        xx = x + 2
        while xx < x + w - 3:
            n = random.randrange(2, 9)
            if random.random() < 0.8: d.line((xx, yy, min(xx + n, x + w - 3), yy), fill=random.choice(PAL))
            xx += n + random.randrange(1, 4)
for _ in range(10):                                        # trazos de circuito
    x, y = random.randrange(W), random.randrange(H); c = random.choice(PAL[1:3])
    x2 = x + random.choice((-1, 1)) * random.randrange(20, 70); y2 = y + random.randrange(-30, 30)
    d.line((x, y, x2, y), fill=c); d.line((x2, y, x2, y2), fill=c)
img = img.resize((W * 2, H * 2), Image.NEAREST); W, H = W * 2, H * 2   # a partir de aqui, resolucion de pantalla
# cara de Snake en sombra: su retrato del codec (Gemini, a resolucion completa), pixelado y tenido de rojo
import sys; sys.path.insert(0, "tools/gemini")
from extract_figures import mask_of, pixelate
src = Image.open("referencias/codec/snake_pokemon.png").convert("RGBA")
src.putalpha(Image.fromarray(mask_of(src).astype("uint8") * 255))
face = pixelate(src, 128 / src.width).resize((256, 256 * src.height // src.width), Image.NEAREST); px = face.load()
for yy in range(face.height):
    for xx in range(face.width):
        r, g, b, a = px[xx, yy]
        if a: l = (r + g + b) // 3; px[xx, yy] = (50 + l // 2, 14 + l // 7, 12 + l // 9, 190)
img.alpha_composite(face, ((W - face.width) // 2, 40))           # ojos en el centro, barbilla sobre PULSA START
v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(v)                  # vineta
for i in range(36): vd.rectangle((i, i, W - 1 - i, H - 1 - i), outline=(0, 0, 0, 160 - i * 4))
img.alpha_composite(v)
# logo con la fuente de los creditos del submarino (Power Green, negrita simulada como en el juego)
def metal(w, h):
    g = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(g)
    for y in range(h):
        k = y / max(h - 1, 1); c = (240, 240, 244) if k < 0.48 else (140, 150, 164) if k < 0.58 else (200, 206, 216)
        gd.line((0, y, w, y), fill=c + (255,))
    return g
def place(layer, y): img.alpha_composite(layer, ((W - layer.width) // 2, y))
# el logo (POKÉMON METAL GEAR + TACTICAL ESPIONAGE RPG) lo dibuja el juego igual que en la intro: MGIntro.draw_title
img.save("game/Graphics/Titles/title.png")
# PULSA START (parpadea; Essentials la coloca en y = 322)
st = text_layer("PULSA START", 28, (236, 56, 44, 255), (30, 0, 0, 255), ow=2)
s = Image.new("RGBA", (W, st.height), (0, 0, 0, 0)); s.alpha_composite(st, ((W - st.width) // 2, 0))
s.save("game/Graphics/Titles/start.png")
prev = Image.open("game/Graphics/Titles/title.png").copy(); prev.alpha_composite(Image.open("game/Graphics/Titles/start.png"), (0, 322)); prev.save("work/title_preview.png")
