#!/usr/bin/env python3
"""Interfaz de combate estilo Pokemon B/N (mismas medidas que Essentials para no tocar su codigo):
botones de mando (ES), botones de movimiento por tipo, cajas de vida capsula, barras PS/EXP, fondos de menu y mensaje."""
from PIL import Image, ImageDraw, ImageFont
OUT = "game/Graphics/UI/Battle/"
FONT = ImageFont.truetype("game/Fonts/power clear bold.ttf", 26)
def hexc(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def mix(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)
def lighten(c, t): return mix(c, (255, 255, 255), t)
def darken(c, t): return mix(c, (0, 0, 0), t)

def outlined_text(d, xy, text, fill, outline, anchor="mm"):
    x, y = xy
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.text((x + dx, y + dy), text, font=FONT, fill=outline, anchor=anchor)
    d.text((x, y), text, font=FONT, fill=fill, anchor=anchor)

def button(w, h, base, label, selected):
    """Boton capsula B/N: borde oscuro, mitad superior clara con brillo, mitad inferior del color base."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = "1"
    b = lighten(base, 0.25) if selected else base
    r = (h - 6) // 2
    d.rounded_rectangle((2, 2, w - 3, h - 3), r, fill=darken(b, 0.55))
    d.rounded_rectangle((4, 4, w - 5, h - 5), r - 2, fill=b)
    d.rounded_rectangle((6, 6, w - 7, h // 2), r - 4, fill=lighten(b, 0.35))
    d.line((12, 7, w - 13, 7), fill=lighten(b, 0.7))
    if selected: d.rounded_rectangle((2, 2, w - 3, h - 3), r, outline=hexc("#ffffff"), width=2)
    if label: outlined_text(d, (w // 2, h // 2), label, hexc("#ffffff"), darken(b, 0.7))
    return im

# ---- botones de mando (fila = MODES del menu): 2 columnas (normal / seleccionado), 130x46
CMDS = [("LUCHAR", "#d8403a"), ("POKéMON", "#48a848"), ("MOCHILA", "#e0a030"), ("HUIR", "#3a78d0"),
        ("LLAMAR", "#3a78d0"), ("BALL", "#d8403a"), ("PIEDRA", "#48a848"), ("CEBO", "#e0a030"),
        ("BALL", "#e0a030"), ("CANCELAR", "#3a78d0"), ("ÁNIMO", "#3a78d0"), ("LANZAR", "#b07a38")]
sheet = Image.new("RGBA", (260, 46 * len(CMDS)), (0, 0, 0, 0))
for i, (t, c) in enumerate(CMDS):
    for sel in (0, 1): sheet.alpha_composite(button(130, 46, hexc(c), t, sel == 1), (sel * 130, i * 46))
sheet.save(OUT + "cursor_command.png")

# ---- botones de movimiento por tipo (fila = IconPosition), 192x46, sin texto (lo pinta el juego)
TYPES = ["#a8a878", "#c03028", "#a890f0", "#a040a0", "#e0c068", "#b8a038", "#a8b820", "#705898", "#b8b8d0", "#68a090",
         "#f08030", "#6890f0", "#78c850", "#f8d030", "#f85888", "#98d8d8", "#7038f8", "#705848", "#ee99ac"]
sheet = Image.new("RGBA", (384, 46 * len(TYPES)), (0, 0, 0, 0))
for i, c in enumerate(TYPES):
    for sel in (0, 1): sheet.alpha_composite(button(192, 46, darken(hexc(c), 0.3), "", sel == 1), (sel * 192, i * 46))
# El juego toma el color del nombre del movimiento del pixel (10, 34) de cada boton -> blanco (sombra gris clara del juego)
px = sheet.load()
for i in range(len(TYPES)):
    for sel in (0, 1): px[sel * 192 + 10, i * 46 + 34] = (248, 248, 248, 255)
sheet.save(OUT + "cursor_fight.png")

# ---- iconos de tipo (64x28 por fila, orden IconPosition) en espanol
TYPE_NAMES = ["NORMAL", "LUCHA", "VOLADOR", "VENENO", "TIERRA", "ROCA", "BICHO", "FANTASMA", "ACERO", "???",
              "FUEGO", "AGUA", "PLANTA", "ELÉCTRICO", "PSÍQUICO", "HIELO", "DRAGÓN", "SINIESTRO", "HADA"]
SMALL = ImageFont.truetype("game/Fonts/power clear.ttf", 13)
icons = Image.new("RGBA", (64, 28 * len(TYPES)), (0, 0, 0, 0))
for i, (name, c) in enumerate(zip(TYPE_NAMES, TYPES)):
    ic = Image.new("RGBA", (64, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(ic); d.fontmode = "1"; b = hexc(c)
    d.rounded_rectangle((1, 2, 62, 25), 6, fill=darken(b, 0.55)); d.rounded_rectangle((3, 4, 60, 23), 5, fill=b)
    d.rounded_rectangle((4, 5, 59, 13), 4, fill=lighten(b, 0.3))
    bx = SMALL.getbbox(name); tx = 32 - (bx[0] + bx[2]) // 2; ty = 14 - (bx[1] + bx[3]) // 2
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): d.text((tx + dx, ty + dy), name, font=SMALL, fill=darken(b, 0.7))
    d.text((tx, ty), name, font=SMALL, fill=(255, 255, 255, 255))
    icons.alpha_composite(ic, (0, i * 28))
icons.save("game/Graphics/UI/types.png")

# ---- cajas de vida (capsula clara, franja inferior oscura con la barra de PS)
PANEL_T, PANEL_B, EDGE, STRIP = hexc("#f6f7f9"), hexc("#c3c9d3"), hexc("#343a44"), hexc("#59616e")
def tiny(d, x, y, text, col):   # fuente 3x5 para "PS" y "Nv"
    G = {"P": ["111", "101", "111", "100", "100"], "S": ["111", "100", "111", "001", "111"], "N": ["101", "111", "111", "111", "101"],
         "v": ["000", "000", "101", "101", "010"], ".": ["0", "0", "0", "0", "1"]}
    for ch in text:
        g = G[ch]
        for yy, row in enumerate(g):
            for xx, v in enumerate(row):
                if v == "1": d.rectangle((x + xx * 2, y + yy * 2, x + xx * 2 + 1, y + yy * 2 + 1), fill=col)
        x += len(g[0]) * 2 + 2
def databox(w, h, base, foe, exp):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top, bot = 4, h - 4 - (0 if not exp else 0)
    x0, x1 = (0, w - 8) if foe else (base - 10, w)
    r = (bot - top) // 2
    shape = Image.new("L", (w, h), 0); sd = ImageDraw.Draw(shape)
    sd.rounded_rectangle((x0 - (r if foe else 0), top, x1 + (0 if foe else r), bot), r, fill=255)
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h): gd.line((0, y, w, y), fill=mix(PANEL_T, PANEL_B, max(0, y - top) / max(1, bot - top)))
    im.paste(grad, (0, 0), shape)
    d.rounded_rectangle((x0 - (r if foe else 0), top, x1 + (0 if foe else r), bot), r, outline=EDGE, width=2)
    d.line((x0 + (4 if foe else r), top + 3, x1 - (r if foe else 4), top + 3), fill=hexc("#ffffff"))   # brillo solo en el tramo recto
    hx = base + 102                                              # barra de PS en (hx, 40), 96x6
    d.rounded_rectangle((hx - 26, 36, hx + 99, 49), 3, fill=STRIP)
    d.rectangle((hx - 1, 38, hx + 96, 47), fill=hexc("#22272e")); d.rectangle((hx, 39, hx + 95, 46), fill=hexc("#3a414b"))
    d.rounded_rectangle((hx - 24, 38, hx - 4, 47), 2, fill=hexc("#f0a030")); tiny(d, hx - 21, 38, "PS", hexc("#ffffff"))
    if exp:                                                      # barra de EXP en (base+6, 74), 192x4
        ex = base + 6; d.rectangle((ex - 2, 72, ex + 193, 78), fill=STRIP); d.rectangle((ex, 74, ex + 191, 77), fill=hexc("#22272e"))
    return im
databox(260, 84, 34, False, True).save(OUT + "databox_normal.png")
databox(260, 62, 16, True, False).save(OUT + "databox_normal_foe.png")
databox(260, 62, 34, False, False).save(OUT + "databox_thin.png")
databox(260, 62, 16, True, False).save(OUT + "databox_thin_foe.png")
lv = Image.new("RGBA", (22, 14), (0, 0, 0, 0)); tiny(ImageDraw.Draw(lv), 0, 2, "Nv", hexc("#343a44")); lv.save(OUT + "overlay_lv.png")
hp = Image.new("RGBA", (96, 18)); d = ImageDraw.Draw(hp)
for i, c in enumerate(("#48d060", "#f8c830", "#f05838")):
    d.rectangle((0, i * 6, 95, i * 6 + 5), fill=hexc(c)); d.line((0, i * 6 + 1, 95, i * 6 + 1), fill=lighten(hexc(c), 0.5)); d.line((0, i * 6 + 5, 95, i * 6 + 5), fill=darken(hexc(c), 0.3))
hp.save(OUT + "overlay_hp.png")
ex = Image.new("RGBA", (192, 4)); d = ImageDraw.Draw(ex); d.rectangle((0, 0, 191, 3), fill=hexc("#40a8f8")); d.line((0, 0, 191, 0), fill=hexc("#a8dcff")); ex.save(OUT + "overlay_exp.png")

# ---- fondos inferiores (512x96): panel oscuro con rayas diagonales + caja de texto blanca
def panel():
    im = Image.new("RGBA", (512, 96)); d = ImageDraw.Draw(im)
    for y in range(96): d.line((0, y, 511, y), fill=mix(hexc("#3c4450"), hexc("#262b33"), y / 95))
    for x in range(-96, 512, 8): d.line((x, 95, x + 95, 0), fill=hexc("#434c59"))
    d.line((0, 0, 511, 0), fill=hexc("#8994a3")); d.line((0, 1, 511, 1), fill=hexc("#1a1e24"))
    return im, d
def textbox(d, x0, y0, x1, y1):
    d.rounded_rectangle((x0, y0, x1, y1), 8, fill=hexc("#1a1e24")); d.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), 7, fill=hexc("#fbfbfb"))
    d.rounded_rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), 5, outline=hexc("#d4d8de"))
im, d = panel(); textbox(d, 6, 6, 505, 89); im.save(OUT + "overlay_message.png")
im, d = panel(); textbox(d, 6, 6, 246, 89); im.save(OUT + "overlay_command.png")
im, d = panel()
for i in range(4): x, y = 4 + (i % 2) * 192, 2 + (i // 2) * 44; d.rounded_rectangle((x + 4, y + 4, x + 187, y + 41), 16, fill=hexc("#20252c"))
textbox(d, 392, 6, 505, 89); im.save(OUT + "overlay_fight.png")
print("interfaz B/N generada")
