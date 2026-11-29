#!/usr/bin/env python3
"""La ficha de entrenador ("Ficha de agente", menu del codec: ficha.rb), al estilo de la de Blanco/Negro (kit Essentials-BW)
en los verdes del codec. Dos caras: la tarjeta (los datos los escribe el juego) y la de los jefes, como las caras de los
lideres de B/N: una tira por jefe, sacada de su busto (Graphics/Trainers/busts/): en color si esta vencido, en sombra si se le
ha visto y vacia con "?" si aun no (o si aun no tiene busto). Salida: game/Graphics/UI/Ficha/ y una vista en work/capturas/.
Uso: python3 tools/ficha.py (las estrellas de los logros: tools/estrella.py)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = "referencias/essentials_bw/kit/Graphics/Pictures/TrainerCard/"
OUT = "game/Graphics/UI/Ficha/"
def codec(im):                                                         # azul del kit -> el verde apagado del codec (por la luz, como el halo
    im = im.convert("RGBA"); l = im.convert("L"); a = im.getchannel("A")   #   de los objetos clave y el fondo de las MO)
    return Image.merge("RGBA", (l.point(lambda v: int(v * 0.50)), l.point(lambda v: int(v * 0.80)), l.point(lambda v: int(v * 0.74)), a))
F = lambda n: ImageFont.truetype("game/Fonts/power clear.ttf", n)
os.makedirs(OUT, exist_ok=True)
codec(Image.open(K + "trainercardbg.png")).crop((0, 0, 512, 384)).save(OUT + "bg.png")
card = codec(Image.open(K + "trainercard0.PNG")); px = card.load()
# el rotulo: fuera "TRAINER CARD" (cada fila, del color de la barra junto a las letras) y "FICHA DE AGENTE" con la letra del kit, clara
# arriba y gris abajo, entre sus dos adornos
for y in range(19, 46):
    c = px[50, y]
    for x in range(48, 286): px[x, y] = c
txt = Image.new("RGBA", card.size, (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
f = ImageFont.truetype("game/Fonts/power clear bold.ttf", 30)
w = td.textlength("FICHA DE AGENTE", font=f); x0 = 48 + (238 - w) / 2
td.text((x0, 17), "FICHA DE AGENTE", font=f, fill=(255, 255, 255, 255))
ta = np.asarray(txt).copy(); ys = np.where(ta[..., 3].any(1))[0]
mid = (ys.min() + ys.max()) // 2 + 2
ta[mid:, :, :3] = np.where(ta[mid:, :, 3:4] > 0, [196, 210, 206], ta[mid:, :, :3])   # (la mitad de abajo, gris, como en el kit)
card.alpha_composite(Image.fromarray(ta))
card.save(OUT + "card.png")
# jefes (en orden): nombre que se ve y busto (centro x, arriba y y ancho del recorte de la cabeza, en sus pixeles); BUST, si su
# busto se llama distinto (el de su presentacion VS)
BUST = {"WOLF": "SNIPERWOLF"}
BOSSES = [("OCELOT", (45, 4, 40)), ("NINJA", (52, 4, 40)), ("MANTIS", (51, 0, 40)), ("WOLF", (53, 2, 40)), ("RAVEN", (62, 0, 48)),
          ("LIQUID", (66, 0, 48))]                                       # (FOX-HOUND, con el Ninja en vez de Decoy Octopus)
shape = Image.open(K + "leaderfaces.png").convert("RGBA").crop((0, 0, 64, 150)).getchannel("A")
def strip(name, crop):
    out = Image.new("RGBA", (64, 150), (0, 0, 0, 255))
    if crop:
        cx, top, w = crop; t = Image.open(f"game/Graphics/Trainers/busts/{BUST.get(name, name)}.png").convert("RGBA")
        out.alpha_composite(t.crop((cx - w // 2, top, cx - w // 2 + w, top + w * 150 // 64)).resize((64, 150), Image.NEAREST))
    else:
        out = Image.new("RGBA", (64, 150), (30, 50, 48, 255)); ImageDraw.Draw(out).text((32, 52), "?", font=F(48), fill=(66, 98, 94), anchor="ma")
    out.putalpha(shape); return out
strip("?", None).save(OUT + "strip_unknown.png")                        # (aun no se le ha visto)
for name, crop in BOSSES:
    s = strip(name, crop); key = name.replace(" ", "")
    s.save(OUT + f"strip_{key}.png")
    sh = codec(s); a = np.asarray(sh).astype(float); a[..., :3] *= 0.45; Image.fromarray(a.astype(np.uint8)).save(OUT + f"strip_{key}_off.png")   # en sombra
# la estrella de cada logro (ficha.rb: las cinco en fila; las que faltan, en sombra), la de tools/estrella.py, a x2
from estrella import star
st = star(); st.resize((st.width * 2, st.height * 2), Image.NEAREST).save(OUT + "star.png")
# vista de las dos caras (con datos de ejemplo)
v = Image.new("RGBA", (1034, 384), (0, 0, 0, 255)); bg = Image.open(OUT + "bg.png").convert("RGBA")
v.alpha_composite(bg); v.alpha_composite(bg, (522, 0)); v.alpha_composite(card, (8, 24))
for i, (name, crop) in enumerate(BOSSES):
    key = name.replace(" ", ""); v.alpha_composite(Image.open(OUT + f"strip_{key}{'' if name in ('OCELOT', 'NINJA', 'MANTIS') else '_off'}.png"), (522 + i * 64, 100))
v.save("work/capturas/ficha_juego.png"); print("ficha lista")
