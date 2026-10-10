#!/usr/bin/env python3
"""La ficha de entrenador ("Ficha de agente", menu del codec: ficha.rb), al estilo de la de Blanco/Negro (kit Essentials-BW)
en los verdes del codec. Dos caras: la tarjeta (los datos los escribe el juego) y la de los jefes, como las caras de los
lideres de B/N: una tira por jefe, sacada de su busto (Graphics/Trainers/busts/): en color si esta vencido, en sombra si se le
ha visto y vacia con "?" si aun no (o si aun no tiene busto). Salida: game/Graphics/UI/Ficha/ y una vista en work/capturas/.
Uso: python3 tools/ficha.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = "referencias/essentials_bw/kit/Graphics/Pictures/TrainerCard/"
OUT = "game/Graphics/UI/Ficha/"
GREENS = [(10, 26, 18), (24, 60, 40), (52, 110, 74), (110, 170, 120), (190, 235, 195)]
def codec(im):                                                         # azul del kit -> verdes del codec, por la luz
    a = np.asarray(im.convert("RGBA")).astype(float); l = (a[..., :3] @ [0.3, 0.59, 0.11]) / 255
    idx = np.clip(l * (len(GREENS) - 1), 0, len(GREENS) - 1.001); i = idx.astype(int); f = (idx - i)[..., None]
    g = np.array(GREENS, float); a[..., :3] = g[i] * (1 - f) + g[i + 1] * f
    return Image.fromarray(a.astype(np.uint8))
F = lambda n: ImageFont.truetype("game/Fonts/power clear.ttf", n)
os.makedirs(OUT, exist_ok=True)
codec(Image.open(K + "trainercardbg.png")).crop((0, 0, 512, 384)).save(OUT + "bg.png")
card = codec(Image.open(K + "trainercard0.PNG")); d = ImageDraw.Draw(card)
d.rectangle((40, 18, 300, 46), fill=GREENS[1] + (255,)); d.text((46, 16), "FICHA DE AGENTE", font=F(28), fill=GREENS[4])
card.save(OUT + "card.png")
# jefes (en orden): nombre que se ve y busto (centro x, arriba y y ancho del recorte de la cabeza, en sus pixeles)
BOSSES = [("OCELOT", (45, 4, 40)), ("NINJA", None), ("MANTIS", None), ("WOLF", None), ("RAVEN", (62, 0, 40)),
          ("LIQUID", None)]                                              # (FOX-HOUND, con el Ninja en vez de Decoy Octopus)
shape = Image.open(K + "leaderfaces.png").convert("RGBA").crop((0, 0, 64, 150)).getchannel("A")
def strip(name, crop):
    out = Image.new("RGBA", (64, 150), (0, 0, 0, 255))
    if crop:
        cx, top, w = crop; t = Image.open(f"game/Graphics/Trainers/busts/{name}.png").convert("RGBA")
        out.alpha_composite(t.crop((cx - w // 2, top, cx - w // 2 + w, top + w * 150 // 64)).resize((64, 150), Image.NEAREST))
    else:
        out = Image.new("RGBA", (64, 150), GREENS[1] + (255,)); ImageDraw.Draw(out).text((32, 52), "?", font=F(48), fill=GREENS[2], anchor="ma")
    out.putalpha(shape); return out
strip("?", None).save(OUT + "strip_unknown.png")                        # (aun no se le ha visto)
for name, crop in BOSSES:
    s = strip(name, crop); key = name.replace(" ", "")
    s.save(OUT + f"strip_{key}.png")
    sh = codec(s); a = np.asarray(sh).astype(float); a[..., :3] *= 0.45; Image.fromarray(a.astype(np.uint8)).save(OUT + f"strip_{key}_off.png")   # en sombra
# vista de las dos caras (con datos de ejemplo)
v = Image.new("RGBA", (1034, 384), (0, 0, 0, 255)); bg = Image.open(OUT + "bg.png").convert("RGBA")
v.alpha_composite(bg); v.alpha_composite(bg, (522, 0)); v.alpha_composite(card, (8, 24))
for i, (name, crop) in enumerate(BOSSES):
    key = name.replace(" ", ""); v.alpha_composite(Image.open(OUT + f"strip_{key}{'' if name in ('OCELOT', 'RAVEN') else '_off'}.png"), (522 + i * 64, 100))
v.save("work/capturas/ficha_juego.png"); print("ficha lista")
