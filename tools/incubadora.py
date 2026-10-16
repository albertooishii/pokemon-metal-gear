#!/usr/bin/env python3
"""La incubadora (objeto clave: hasta 6 huevos que eclosionan al andar, sin ocupar sitio en el equipo; incubadora.rb), con los graficos
del plugin "Incubator" (Kyu, Clara, Turner, Bergium; referencias/incubadora/) pasados al verde apagado del codec (como la ficha, el halo
de los objetos clave y el fondo de las MO). La barra de progreso conserva sus tres colores, apagados.
Salida: work/capturas/incubadora_previa.png y, con --install, Graphics/UI/Incubadora/ e Items/INCUBATOR.png.
Uso: python3 tools/incubadora.py [--install]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
SRC = "referencias/incubadora/extraido/v20.1 - Incubator/Graphics/"
OUT = "game/Graphics/UI/Incubadora/"
def codec(im, k=1.0):
    im = im.convert("RGBA"); l = im.convert("L"); a = im.getchannel("A")
    return Image.merge("RGBA", (l.point(lambda v: int(v * 0.50 * k)), l.point(lambda v: int(v * 0.80 * k)), l.point(lambda v: int(v * 0.74 * k)), a))
def muted(im):                                                          # (la barra: sus colores, mas apagados)
    im = im.convert("RGBA"); g = im.convert("L").convert("RGBA")
    out = Image.blend(im, g, 0.45); out.putalpha(im.getchannel("A")); return out
files = {n: codec(Image.open(SRC + "Pictures/" + n + ".png")) for n in ("incubator_bg", "namebar", "namebarend", "selection", "incubator_meter_bg")}
# las capsulas: fuera los recuadros de cada hueco (el fondo, liso, del color del panel) y la cupula sacada aparte, el doble de grande, con el
# cristal transparente para que se vea el huevo dentro (el juego pinta el huevo y encima la cupula)
SLOTS = [(46 + 80 * (i % 3), 46 if i < 3 else 158) for i in range(6)]
orig = Image.open(SRC + "Pictures/incubator_bg.png").convert("RGBA")
bgp = orig.copy(); panel = orig.getpixel((40, 40))
for sx, sy in SLOTS: bgp.paste(panel, (sx - 2, sy - 2, sx + 74, sy + 106))
files["incubator_bg"] = codec(bgp)
cap = orig.crop((46 + 18, 46 + 17, 46 + 50, 46 + 61)); cp = cap.load(); W, H = cap.size
LINE = {(48, 48, 48), (90, 90, 90)}
def edge(c): return c[:3] in LINE or (c[0] > 150 and c[1] < 90)
out, todo = set(), [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
while todo:                                                             # (lo de fuera del contorno: desde los bordes del recorte)
    x, y = todo.pop()
    if (x, y) in out or not (0 <= x < W and 0 <= y < H) or edge(cp[x, y]): continue
    out.add((x, y)); todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
for (x, y) in out: cp[x, y] = (0, 0, 0, 0)
for y in range(H):
    for x in range(W):
        c = cp[x, y]
        if c[3] and y <= 29 and not edge(c):                           # el cristal de la cupula: transparente, mas en el centro
            cp[x, y] = c[:3] + ((120,) if sum(c[:3]) > 690 else (36,))
files["capsule"] = muted(cap).resize((W * 2, H * 2), Image.NEAREST)        # (con sus colores, apagados: el cristal azulado y la base roja)
files["incubator_meter"] = muted(Image.open(SRC + "Pictures/incubator_meter.png"))
icon = codec(Image.open(SRC + "Items/Incubator.png"))
# el huevo de Blanco/Negro (kit Essentials-BW: Battlers/Eggs/egg.png, 25 fotogramas de 98x98 de su balanceo, ya a la escala de la pantalla);
# en la incubadora se mueve cada vez mas segun le falta menos
strip = Image.open("referencias/essentials_bw/repo/Graphics/Battlers/Eggs/egg.png").convert("RGBA")
files["egg"] = strip.resize((strip.width * 3 // 2, strip.height * 3 // 2), Image.NEAREST)   # (a 1,5: sus pixeles de 2 quedan de 3, enteros)
if "--install" in sys.argv:
    os.makedirs(OUT, exist_ok=True)
    for n, im in files.items(): im.save(OUT + n + ".png")
    icon.save("game/Graphics/Items/INCUBATOR.png")
# vista previa: dos huevos, el primero elegido, con su texto y su barra
F = lambda n: ImageFont.truetype("game/Fonts/power clear.ttf", n)
v = files["incubator_bg"].copy(); d = ImageDraw.Draw(v)
nb = files["namebar"].crop((0, 0, 170, 36)); v.alpha_composite(nb, (24, 6)); v.alpha_composite(files["namebarend"], (194, 6))
for dx, dy, c in ((2, 2, (40, 72, 68)), (0, 0, (248, 248, 248))): d.text((40 + dx, 10 + dy), "Incubadora", font=F(26), fill=c)
egg = files["egg"].crop((26, 26, 122, 122))
capw, caph = files["capsule"].size
for i, (x, y) in enumerate(SLOTS):                                     # (el huevo dentro de la cupula; los pasos, en el panel de la derecha)
    cx, cy = x + 36 - capw // 2, y + 52 - caph // 2
    if i < 2: v.alpha_composite(egg, (x + 36 - 47, cy + 32 - 61))     # (el centro del huevo, en el de la cupula)
    v.alpha_composite(files["capsule"], (cx, cy))
v.alpha_composite(files["selection"], (44, 44))
txt = "Se mueve de vez en cuando. Puede que falte poco para que eclosione."
def wrap(t, w):                                                        # (el texto, partido al ancho del panel)
    lines, cur = [], ""
    for word in t.split():
        nxt = (cur + " " + word).strip()
        if d.textlength(nxt, font=F(22)) <= w: cur = nxt
        else: lines.append(cur); cur = word
    return "\n".join(lines + [cur])
info = wrap("Se mueve de vez en cuando. Puede que falte poco para que eclosione.", 148) + "\n\n" + "Pasos: 2450"
for dx, dy, c in ((2, 2, (40, 72, 68)), (0, 0, (248, 248, 248))): d.multiline_text((302 + dx, 62 + dy), info, font=F(22), fill=c, spacing=4)
v.alpha_composite(files["incubator_meter_bg"], (300, 218)); v.alpha_composite(files["incubator_meter"].crop((0, 26, 120, 52)), (304, 218))
for dx, dy, c in ((2, 2, (40, 72, 68)), (0, 0, (248, 248, 248))): d.text((392 + dx, 224 + dy), "71%", font=F(22), fill=c, anchor="ra")
o = Image.new("RGBA", (512 * 2 + 10, 384), (0, 0, 0, 255)); o.alpha_composite(Image.open(SRC + "Pictures/incubator_bg.png").convert("RGBA"), (0, 0)); o.alpha_composite(v, (522, 0))
o.save("work/capturas/incubadora_previa.png"); print("incubadora lista")
