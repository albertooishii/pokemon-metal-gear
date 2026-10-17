#!/usr/bin/env python3
"""El resumen de los Pokemon (SV Summary de Pokemon Añil sobre Modular UI Scenes) en los colores del codec, a la manera B aprobada: cada gris se pasa por una rampa (casi negro -> verde medio -> verde claro) y los
acentos amarillos, al verde brillante del codec; asi los paneles quedan oscuros con su filete verde y el fondo en verde medio. Los iconos con color propio (Poke Ball, tipos,
sexos, marcas, cintas, barras) se quedan como estan. Los colores del texto los cambia resumen.rb al dibujar.
La Pokedex con sus pestanas nuevas y la pagina de datos (Pokedex Data Page), como el resto de nuestra Pokedex (tools/ui_bw/summary.py).
Fuentes: referencias/anil (Summary, Pokedex) y referencias/base_de_sky (Pokedex Data Page). Uso: python3 tools/ui_resumen.py"""
import os
from PIL import Image
RAMP = [(0, (8, 14, 14)), (90, (18, 30, 30)), (140, (28, 48, 46)), (190, (44, 80, 70)), (225, (70, 130, 105)), (255, (150, 225, 185))]
def ramp(v):
    for (a, c1), (b, c2) in zip(RAMP, RAMP[1:]):
        if v <= b:
            t = (v - a) / max(1, b - a); return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
LUT = [ramp(v) for v in range(256)]
import colorsys
def codec(src, dst):
    im = Image.open(src).convert("RGBA"); l = im.convert("L").load(); a = im.getchannel("A").load(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if sat > 0.55 and v > 0.5 and 0.05 < h < 0.17:                 # (los acentos amarillos, como la pestana activa: verde del codec)
                k = v; px[x, y] = (int(79 * k), int(209 * k), int(138 * k), al)
            else:
                px[x, y] = LUT[l[x, y]] + (al,)
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst)
A = "referencias/anil/Pokemon Anil v4.14/Graphics/UI/Summary/"
KEEP = ("icon_", "markings", "ribbons", "overlay_hp", "overlay_exp", "overlay_shadow", "overlay_marking", "overlay_ribbon")
n = 0
for f in sorted(os.listdir(A)):
    if f.startswith(KEEP) or not f.lower().endswith(".png"): continue
    codec(A + f, "game/Graphics/UI/Summary/" + f); n += 1
# la Pokedex va con el resto de nuestra Pokedex (tools/ui_bw/summary.py, que hay que lanzar antes): la pagina de datos, sobre el papel
# de la de informacion con los paneles de la de Añil pasados por summary.py; las pestanas, solo texto, como las que tenia; y sus flechas
import subprocess, tempfile
import numpy as np
from PIL import ImageDraw, ImageFont
D = "game/Graphics/UI/Pokedex/"
EDGE, MID, MID_D, PAPER = (18, 46, 32), (150, 196, 168), (104, 152, 124), (222, 242, 230)
with tempfile.TemporaryDirectory() as tmp:
    src = "referencias/anil/Pokemon Anil v4.14/Graphics/UI/Pokedex/bg_data.png"
    Image.open(src).save(tmp + "/bg_data.png")
    subprocess.run(["python3", "tools/ui_bw/summary.py", tmp, tmp], check=True, stdout=subprocess.DEVNULL)
    o = np.asarray(Image.open(src).convert("RGB")).astype(int)
    fondo = (o[..., 2] > o[..., 0] + 6) & (o.max(-1) < 60)                  # (el fondo de rejilla oscura de Añil)
    fondo[:36] = True                                                       # (su cabecera: la nuestra)
    info = np.asarray(Image.open(D + "bg_info.png").convert("RGBA"))
    ys, xs = np.indices(info.shape[:2]); xs = 38 + (xs - 38) % 64        # (el papel con su rejilla, sin los recuadros de la de informacion)
    ys = np.where(ys < 32, ys, np.where(ys < 50, ys, 70 + (ys - 70) % 64)); xs[:32] = np.indices(info.shape[:2])[1][:32]
    base = info[ys, xs].copy()
    base[~fondo] = np.asarray(Image.open(tmp + "/bg_data.png").convert("RGBA"))[~fondo]
    Image.fromarray(base).save(D + "bg_data.png"); n += 1
A_DEX = "referencias/anil/Pokemon Anil v4.14/Graphics/UI/Pokedex/"
Image.open(A_DEX + "icon_types.png").save(D + "icon_types.png"); n += 1   # (los tipos en espanol, de la familia de los del combate)
egg = Image.open("referencias/base_de_sky/Graphics/Plugins/Pokedex Data Page/egg_groups.png").convert("RGBA"); e = egg.load()
def glyph(x, y):                                                            # (letra blanca o su sombra gris, no el fondo de color)
    r, g, b, _ = e[x, y]; return max(r, g, b) - min(r, g, b) < 24
h, a = 9 * 28, 12 * 28                                                      # (HUMAN -> HUMANO: sus letras 4 px a la izquierda y la O de AMORFO)
src = {(x - 4, y): e[x, h + y] for x in range(6, 60) for y in range(3, 25) if glyph(x, h + y)}
src.update({(x + 2, y): e[x, a + y] for x in range(50, 60) for y in range(3, 25) if glyph(x, a + y)})
for y in range(3, 25):
    bg = e[4, h + y]
    for x in range(2, 61): e[x, h + y] = src.get((x, y), bg)
os.makedirs("game/Graphics/Plugins/Pokedex Data Page", exist_ok=True); egg.save("game/Graphics/Plugins/Pokedex Data Page/egg_groups.png"); n += 1
subprocess.run(["python3", "tools/ui_bw/summary.py", "game/Graphics/Plugins/Pokedex Data Page",   # (su lista de movimientos)
                "referencias/base_de_sky/Graphics/Plugins/Pokedex Data Page"], check=True, stdout=subprocess.DEVNULL)
f = ImageFont.truetype("game/Fonts/power clear bold.ttf", 22)
for page, word in (("info", "INFO"), ("area", "ÁREA"), ("forms", "FORMAS"), ("data", "DATOS")):
    im = Image.new("RGBA", (86, 56)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for fr, col in ((0, MID), (1, (248, 248, 248))):                         # (arriba, sin elegir; abajo, la elegida)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)): d.text((43 + dx, 28 * fr + 15 + dy), word, font=f, fill=EDGE, anchor="mm")
        d.text((43, 28 * fr + 15), word, font=f, fill=col, anchor="mm")
    im.save(f"{D}page_{page}.png"); n += 1
im = Image.new("RGBA", (38, 48)); d = ImageDraw.Draw(im)
for fr, col in ((0, MID_D), (1, PAPER)):                                    # (arriba, sin mas paginas; abajo, con mas)
    y = 24 * fr
    d.polygon([(13, y + 4), (13, y + 20), (4, y + 12)], fill=col, outline=EDGE)
    d.polygon([(25, y + 4), (25, y + 20), (34, y + 12)], fill=col, outline=EDGE)
im.save(D + "page_arrows.png"); n += 1
print(n, "graficos al codec")
