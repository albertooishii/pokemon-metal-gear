#!/usr/bin/env python3
"""Propuesta de la ficha de entrenador al estilo Blanco/Negro (la del kit Essentials-BW) adaptada a Metal Gear: la tarjeta en
los verdes del codec, datos de Snake con el contador de placas y, como las caras de los lideres de B/N, los 8 jefes de
FOX-HOUND (en color los vencidos, en sombra los que faltan). Salida: work/capturas/ficha_propuesta.png"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = "referencias/essentials_bw/kit/Graphics/Pictures/TrainerCard/"
GREENS = [(10, 26, 18), (24, 60, 40), (52, 110, 74), (110, 170, 120), (190, 235, 195)]
def codec(im):                                                         # azul del kit -> verdes del codec, por la luz
    a = np.asarray(im.convert("RGBA")).astype(float); l = (a[..., :3] @ [0.3, 0.59, 0.11]) / 255
    idx = np.clip(l * (len(GREENS) - 1), 0, len(GREENS) - 1.001); i = idx.astype(int); f = (idx - i)[..., None]
    g = np.array(GREENS, float); a[..., :3] = g[i] * (1 - f) + g[i + 1] * f
    return Image.fromarray(a.astype(np.uint8))
F = lambda n: ImageFont.truetype("game/Fonts/power clear.ttf", n)
scr = Image.new("RGBA", (512, 384 * 2), (0, 0, 0, 255))
bg = codec(Image.open(K + "trainercardbg.png")).crop((0, 0, 512, 384))
for y in (0, 384): scr.alpha_composite(bg, (0, y))
card = codec(Image.open(K + "trainercard0.PNG")); d = ImageDraw.Draw(card)
d.rectangle((40, 18, 300, 46), fill=GREENS[1] + (255,)); d.text((46, 16), "FICHA DE AGENTE", font=F(28), fill=GREENS[4])
rows = [("Nombre", "Solid Snake"), ("Código", "00451"), ("Placas", "23"), ("Pokédex", "41/58"), ("Tiempo", "6h 12m"), ("Inicio", "Feb 2005")]
for k, (a, b) in enumerate(rows):
    y = 64 + k * 40
    d.text((30, y), a, font=F(26), fill=GREENS[4]); d.text((290, y), b, font=F(26), fill=GREENS[4], anchor="ra")
snake = Image.open("game/Graphics/Trainers/SNAKE.png").convert("RGBA")
card.alpha_composite(snake.crop(snake.getbbox()).resize((150, 150), Image.NEAREST), (318, 36))
scr.alpha_composite(card, (8, 24))
# las caras de los jefes (como los lideres de B/N): Ocelot y Raven de sus sprites de combate; el resto, por dibujar (silueta)
faces = Image.open(K + "leaderfaces.png").convert("RGBA")
names = ["OCELOT", "NINJA", "MANTIS", "WOLF", "RAVEN", "HIND D", "REX", "LIQUID"]
for i, n in enumerate(names):
    x = i * 64; strip = codec(faces.crop((i * 64, 150, (i + 1) * 64, 300)))   # (marco en sombra del kit)
    src = {"OCELOT": "OCELOT", "RAVEN": "RAVEN"}.get(n)
    if src:
        t = Image.open(f"game/Graphics/Trainers/{src}.png").convert("RGBA"); bb = t.getbbox()
        head = t.crop((bb[0], bb[1], bb[2], bb[1] + (bb[2] - bb[0]))).resize((60, 60), Image.NEAREST)
        strip = Image.new("RGBA", (64, 150), GREENS[1] + (255,)); strip.alpha_composite(head, (2, 20))
    sd = ImageDraw.Draw(strip); sd.text((32, 128), n, font=F(16), fill=GREENS[4], anchor="ma")
    scr.alpha_composite(strip, (x, 384 + 40))
ImageDraw.Draw(scr).text((256, 384 + 210), "Jefes vencidos (en sombra, los que faltan)", font=F(22), fill=GREENS[4], anchor="ma")
scr.save("work/capturas/ficha_propuesta.png"); print("hecho")
