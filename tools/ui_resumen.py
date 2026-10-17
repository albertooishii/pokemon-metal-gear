#!/usr/bin/env python3
"""El resumen de los Pokemon ([SV] Summary Screen sobre Modular UI Scenes) en los colores del codec, a la manera B aprobada: cada gris se pasa por una rampa (casi negro -> verde medio -> verde claro) y los
acentos amarillos, al verde brillante del codec; asi los paneles quedan oscuros con su filete verde y el fondo en verde medio. Los iconos con color propio (Poke Ball, tipos,
sexos, marcas, cintas, barras) se quedan como estan. Los colores del texto los cambia resumen.rb al dibujar.
La Pokedex con sus pestanas nuevas y la pagina de datos (Pokedex Data Page), como el resto de nuestra Pokedex (tools/ui_bw/summary.py).
Fuentes: referencias/sv_summary (el SV original, Eevee Expo) y referencias/base_de_sky (La Base de Sky: Enhanced Pokemon UI, Pokedex Data Page, tipos). Uso: python3 tools/ui_resumen.py"""
import os
from PIL import Image
RAMP = [(0, (8, 14, 14)), (90, (18, 30, 30)), (140, (28, 48, 46)), (190, (44, 80, 70)), (225, (70, 130, 105)), (255, (150, 225, 185))]
def ramp(v):
    for (a, c1), (b, c2) in zip(RAMP, RAMP[1:]):
        if v <= b:
            t = (v - a) / max(1, b - a); return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
LUT = [ramp(v) for v in range(256)]
# los azules del SV original (fondo, paneles, cabecera, filetes), por su luminosidad: fondo en verde medio, paneles oscuros y filetes claros
BLUE = [(0, (8, 14, 14)), (25, (12, 22, 22)), (31, (18, 30, 30)), (37, (28, 48, 46)), (48, (44, 80, 70)), (108, (70, 130, 105)), (200, (150, 225, 185)), (255, (150, 225, 185))]
def blue(v):
    for (a, c1), (b, c2) in zip(BLUE, BLUE[1:]):
        if v <= b:
            t = (v - a) / max(1, b - a); return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
import colorsys
N_GLYPH = ["##..##", "###.##", "######", "##.###", "##..##", "##..##"]   # (N en la letra de pixel del "Lv.", 2x2 px)
def nv(im):                                                                 # "Lv." impreso en los fondos del SV -> "Nv."
    if im.size != (512, 384): return im
    px = im.load(); X0, Y0, BG = 10, 306, px[8, 306]
    if px[X0, Y0][:3] != (248, 248, 248): return im
    white = lambda c, r: px[X0 + c * 2, Y0 + r * 2][:3] == (248, 248, 248)
    w = {(c + 3, r) for c in range(4, 11) for r in range(6) if white(c, r)}   # (la "v." y el punto, 3 columnas mas a la derecha)
    w |= {(c, r) for r, row in enumerate(N_GLYPH) for c, ch in enumerate(row) if ch == "#"}
    shadow = px[X0 + 4, Y0][:4]
    for c in range(0, 16):
        for r in range(0, 7):
            col = (248, 248, 248, 255) if (c, r) in w else shadow if {(c - 1, r), (c, r - 1), (c - 1, r - 1)} & w else BG
            for dx in (0, 1):
                for dy in (0, 1): px[X0 + c * 2 + dx, Y0 + r * 2 + dy] = col
    return im

def codec(src, dst):
    im = nv(Image.open(src).convert("RGBA")); l = im.convert("L").load(); a = im.getchannel("A").load(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if sat > 0.55 and v > 0.5 and 0.05 < h < 0.17:                 # (los acentos amarillos, como la pestana activa: verde del codec)
                k = v; px[x, y] = (int(79 * k), int(209 * k), int(138 * k), al)
            elif b > r + 30 and b >= g:
                px[x, y] = blue(l[x, y]) + (al,)
            else:
                px[x, y] = LUT[l[x, y]] + (al,)
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst)
SV = "referencias/sv_summary/"                                              # (el original de Eevee Expo, con sus compatibilidades)
SRC = [SV + "Base Plugin/Graphics/UI/Summary/", SV + "Plugin Compatibilities/Enhanced Pokemon UI/Graphics/UI/Summary/",
       SV + "Plugin Compatibilities/Generation 9 Pack/Graphics/UI/Summary/"]
KEEP = ("icon_", "ribbons", "overlay_hp", "overlay_exp", "overlay_shadow", "overlay_marking", "overlay_ribbon")
n = 0
import shutil
for A in SRC:
    for f in sorted(os.listdir(A)):
        if not f.lower().endswith(".png"): continue
        if f.startswith(KEEP) and f != "icon_numbers.png": shutil.copy(A + f, "game/Graphics/UI/Summary/" + f)
        else: codec(A + f, "game/Graphics/UI/Summary/" + f)
        n += 1
shutil.copy("game/Graphics/UI/Summary/icon_shiny.png", "game/Graphics/UI/Summary/icon_super_shiny.png")   # (el plugin lo pide y no lo trae)
for f in ("bg", "cursor", "buttons"):                                       # (el recordador de movimientos del SV)
    codec(f"{SV}Base Plugin/Graphics/UI/Move Reminder/{f}.png", f"game/Graphics/UI/Move Reminder/{f}.png"); n += 1
# Enhanced Pokemon UI: los de La Base de Sky, con los del historial del SV y el fondo y las flechas al codec
EP, LB = "game/Graphics/Plugins/Enhanced Pokemon UI/", "referencias/base_de_sky/Graphics/Plugins/Enhanced Pokemon UI/"
shutil.copytree(LB, EP, dirs_exist_ok=True)
for f in ("arrows_legacy", "bg_legacy", "happy_meter"):
    g = f"{SV}Plugin Compatibilities/Enhanced Pokemon UI/Graphics/Plugins/Enhanced Pokemon UI/{f}.png"
    (shutil.copy(g, EP + f + ".png") if f == "happy_meter" else codec(g, EP + f + ".png")); n += 1
# la Pokedex va con el resto de nuestra Pokedex (tools/ui_bw/summary.py, que hay que lanzar antes): la pagina de datos, sobre el papel
# de la de informacion con los paneles de la de La Base de Sky pasados por summary.py; las pestanas, solo texto, como las que tenia; y sus flechas
import subprocess, tempfile
import numpy as np
from PIL import ImageDraw, ImageFont
D = "game/Graphics/UI/Pokedex/"
EDGE, MID, MID_D, PAPER = (18, 46, 32), (150, 196, 168), (104, 152, 124), (222, 242, 230)
with tempfile.TemporaryDirectory() as tmp:
    src = "referencias/base_de_sky/Graphics/UI/Pokedex/bg_data.png"
    Image.open(src).save(tmp + "/bg_data.png")
    subprocess.run(["python3", "tools/ui_bw/summary.py", tmp, tmp], check=True, stdout=subprocess.DEVNULL)
    o = np.asarray(Image.open(src).convert("RGB")).astype(int)
    fondo = (o[..., 2] > o[..., 0] + 6) & (o.max(-1) < 60)                  # (el fondo de rejilla oscura del original)
    fondo[:36] = True                                                       # (su cabecera: la nuestra)
    info = np.asarray(Image.open(D + "bg_info.png").convert("RGBA"))
    ys, xs = np.indices(info.shape[:2]); xs = 38 + (xs - 38) % 64        # (el papel con su rejilla, sin los recuadros de la de informacion)
    ys = np.where(ys < 32, ys, np.where(ys < 50, ys, 70 + (ys - 70) % 64)); xs[:32] = np.indices(info.shape[:2])[1][:32]
    base = info[ys, xs].copy()
    base[~fondo] = np.asarray(Image.open(tmp + "/bg_data.png").convert("RGBA"))[~fondo]
    Image.fromarray(base).save(D + "bg_data.png"); n += 1
Image.open("referencias/base_de_sky/Graphics/UI/Pokedex/icon_types.png").save(D + "icon_types.png"); n += 1   # (los tipos en espanol)
Image.open("referencias/base_de_sky/Graphics/UI/Battle/types_ico.png").save("game/Graphics/UI/Battle/types_ico.png"); n += 1   # (los del combate)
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
