#!/usr/bin/env python3
"""El Kit de cria (objeto clave: hasta 6 huevos que eclosionan al andar, sin ocupar sitio en el equipo, y una guarderia para 2 Pokemon; incubadora.rb), con los graficos
del plugin "Incubator" (Kyu, Clara, Turner, Bergium; referencias/incubadora/) pasados al verde apagado del codec (como la ficha, el halo
de los objetos clave y el fondo de las MO). La barra de progreso conserva sus tres colores, apagados.
Salida, con --install: Graphics/UI/Incubadora/ e Items/INCUBATOR.png.
Uso: python3 tools/incubadora.py [--install]"""
import os, sys
from PIL import Image, ImageDraw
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
# la guarderia (Kit de cria): dos paneles abajo, sobre la franja de huevos, como el de la derecha (dibujados a la mitad y a x2, con sus
# pixeles enteros); el cursor de los paneles, y el huevo de B/N quieto y a su tamano, entre ellos cuando han dejado uno
def panel(w, h):
    im = Image.new("RGBA", (w // 2, h // 2)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w // 2 - 1, h // 2 - 1), 5, fill=(43, 68, 63, 255)); d.rounded_rectangle((2, 2, w // 2 - 3, h // 2 - 3), 3, fill=(72, 116, 107, 255))
    return im.resize((w, h), Image.NEAREST)
DAYCARE = [(24, 284), (292, 284)]
for x, y in DAYCARE: files["incubator_bg"].alpha_composite(panel(196, 88), (x, y))
sel = Image.new("RGBA", (102, 48)); d = ImageDraw.Draw(sel)
d.rounded_rectangle((0, 0, 101, 47), 6, outline=(200, 230, 222, 255)); d.rounded_rectangle((1, 1, 100, 46), 5, outline=(28, 46, 43, 255))
files["daycare_sel"] = sel.resize((204, 96), Image.NEAREST)
e = strip.crop((0, 0, 98, 98)); files["egg_small"] = e.crop(e.getbbox())
if "--install" in sys.argv:
    os.makedirs(OUT, exist_ok=True)
    for n, im in files.items(): im.save(OUT + n + ".png")
    icon.save("game/Graphics/Items/INCUBATOR.png")
print("kit de cria listo")
