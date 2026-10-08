#!/usr/bin/env python3
"""Interfaz de combate propia: formas de Pokemon Blanco/Negro (barras en angulo, botones hexagonales de colores)
con estetica de Metal Gear Solid (acero oscuro, filetes verde codec, esquineras, lineas de barrido).
Mismas medidas y posiciones que Essentials v21 (no hay que tocar su codigo; los colores de texto los ajusta el
plugin batalla.rb). Uso: python3 tools/battle/ui_mgs.py [carpeta_salida]   (por defecto game/Graphics/UI/Battle/)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/UI/Battle").rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)
BOLD = ImageFont.truetype("game/Fonts/power clear bold.ttf", 26)
SMALL = ImageFont.truetype("game/Fonts/power clear.ttf", 13)
TAG = ImageFont.truetype("game/Fonts/power clear bold.ttf", 13)
def text_c(d, cx, cy, t, font, fill):           # centra por la tinta real: Power Clear deja hueco arriba y "mm" lo baja
    x0, y0, x1, y1 = d.textbbox((0, 0), t, font=font, anchor="lt")
    d.text((cx - (x0 + x1) / 2, cy - (y0 + y1) / 2), t, font=font, fill=fill, anchor="lt")
def hexc(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def mix(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (c1[3] if len(c1) > 3 else 255,)
def lighten(c, t): return mix(c, (255, 255, 255, 255), t)
def darken(c, t): return mix(c, (0, 0, 0, 255), t)

STEEL_T, STEEL_B = hexc("#2c3540"), hexc("#151a20")       # acero: degradado de arriba abajo
LINE = hexc("#4fd18a")                                      # filete verde codec
LINE_D = hexc("#1f5a3c")
SCAN = (0, 0, 0, 40)

def chamfer(x0, y0, x1, y1, c, left=True, right=True):
    """Poligono con las esquinas cortadas a 45 grados (como las barras de B/N)"""
    pts = []
    pts += [(x0 + c, y0)] if left else [(x0, y0)]
    pts += [(x1 - c, y0), (x1, y0 + c)] if right else [(x1, y0)]
    pts += [(x1, y1 - c), (x1 - c, y1)] if right else [(x1, y1)]
    pts += [(x0 + c, y1), (x0, y1 - c)] if left else [(x0, y1)]
    if left: pts += [(x0, y0 + c)]
    return pts

def steel(im, poly, alpha=235, scan=True):
    """Relleno de acero con degradado y lineas de barrido, recortado al poligono"""
    w, h = im.size
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).polygon(poly, fill=alpha)
    g = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(g)
    ys = [p[1] for p in poly]; y0, y1 = min(ys), max(ys)
    for y in range(h):
        c = mix(STEEL_T, STEEL_B, min(1, max(0, (y - y0) / max(1, y1 - y0))))
        if scan and y % 2: c = darken(c, 0.18)
        gd.line((0, y, w, y), fill=c)
    im.paste(g, (0, 0), mask)

def brackets(d, x0, y0, x1, y1, n=6, col=LINE):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((x, y, x + n * sx, y), fill=col); d.line((x, y, x, y + n * sy), fill=col)

def label(d, xy, text, fill, outline, font=BOLD, anchor="mm"):
    x, y = xy
    if anchor == "mm":                                          # centro visual de las letras
        l, t, r, b = d.textbbox((0, 0), text, font=font)
        x, y, anchor = x - (l + r) / 2, y - (t + b) / 2, "la"
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.text((x + dx, y + dy), text, font=font, fill=outline, anchor=anchor)
    d.text((x, y), text, font=font, fill=fill, anchor=anchor)

# ---------------- botones de mando 130x46 (2 columnas: normal / seleccionado; filas = MODES de Essentials)
def hexbutton(w, h, col, text, sel, txt_col=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = "1"
    c = h // 2 - 4
    outer = chamfer(2, 5, w - 3, h - 2, c); inner = chamfer(5, 8, w - 6, h - 5, c - 2)
    d.polygon(outer, fill=darken(col, 0.55))
    if sel:                                                     # seleccionado: relleno del color, brillo y borde blanco
        d.polygon(inner, fill=col)
        hl = Image.new("L", (w, h), 0); hd = ImageDraw.Draw(hl); hd.polygon(inner, fill=255)
        hd.rectangle((0, h // 2 + 2, w, h), fill=0)                                   # solo la mitad de arriba
        im.paste(Image.new("RGBA", (w, h), lighten(col, 0.25)), (0, 0), hl); d = ImageDraw.Draw(im); d.fontmode = "1"
        d.line(outer + [outer[0]], fill=hexc("#ffffff"), width=2)
        if text: label(d, (w // 2, (5 + h - 2) // 2), text, hexc("#ffffff"), darken(col, 0.65))
    else:                                                       # normal: acero oscuro con filete del color
        steel(im, inner, 255); d = ImageDraw.Draw(im); d.fontmode = "1"
        d.line(inner + [inner[0]], fill=col, width=2)
        if text: label(d, (w // 2, (5 + h - 2) // 2), text, txt_col or lighten(col, 0.15), hexc("#0b0e12"))
    return im

CMDS = [("LUCHAR", "#e04a3a"), ("POKéMON", "#4fbf6a"), ("MOCHILA", "#e8a838"), ("HUIR", "#4a8ad0"),
        ("LLAMAR", "#4a8ad0"), ("BALL", "#e04a3a"), ("PIEDRA", "#4fbf6a"), ("CEBO", "#e8a838"),
        ("BALL", "#e8a838"), ("CANCELAR", "#4a8ad0"), ("ÁNIMO", "#4a8ad0"), ("LANZAR", "#b07a38")]
sheet = Image.new("RGBA", (260, 46 * len(CMDS)), (0, 0, 0, 0))
for i, (t, c) in enumerate(CMDS):
    for sel in (0, 1): sheet.alpha_composite(hexbutton(130, 46, hexc(c), t, sel == 1), (sel * 130, i * 46))
sheet.save(OUT + "cursor_command.png")

# ---------------- botones de movimiento 192x46 por tipo (el nombre lo escribe el juego)
TYPES = ["#a8a878", "#c03028", "#a890f0", "#a040a0", "#e0c068", "#b8a038", "#a8b820", "#705898", "#b8b8d0", "#68a090",
         "#f08030", "#6890f0", "#78c850", "#f8d030", "#f85888", "#98d8d8", "#7038f8", "#705848", "#ee99ac"]
sheet = Image.new("RGBA", (384, 46 * len(TYPES)), (0, 0, 0, 0))
for i, c in enumerate(TYPES):
    for sel in (0, 1):
        b = hexbutton(192, 46, darken(hexc(c), 0.15), "", sel == 1)
        sheet.alpha_composite(b, (sel * 192, i * 46))
px = sheet.load()                                              # color del nombre: pixel (10, 34) de cada boton
for i in range(len(TYPES)):
    for sel in (0, 1): px[sel * 192 + 10, i * 46 + 34] = (240, 248, 244, 255)
sheet.save(OUT + "cursor_fight.png")

# ---------------- objetivo en combates dobles (cursor_target): 2 columnas de 236 (normal / seleccionado),
# filas = tipo*2 + pequeno: 0 sin objetivo, 1 rival, 2 aliado; los pequenos (triples) miden 170 de ancho
sheet = Image.new("RGBA", (472, 46 * 6), (0, 0, 0, 0))
for t, col in enumerate(("#5a6470", "#e04a3a", "#4fbf6a")):
    for small in (0, 1):
        for sel in (0, 1):
            sheet.alpha_composite(hexbutton(170 if small else 236, 46, hexc(col), "", sel == 1), (sel * 236, (t * 2 + small) * 46))
sheet.save(OUT + "cursor_target.png")

# ---------------- iconos de tipo (64x28, en espanol)
TYPE_NAMES = ["NORMAL", "LUCHA", "VOLADOR", "VENENO", "TIERRA", "ROCA", "BICHO", "FANTASMA", "ACERO", "???",
              "FUEGO", "AGUA", "PLANTA", "ELÉCTRICO", "PSÍQUICO", "HIELO", "DRAGÓN", "SINIESTRO", "HADA"]
icons = Image.new("RGBA", (64, 28 * len(TYPES)), (0, 0, 0, 0))
for i, (name, c) in enumerate(zip(TYPE_NAMES, TYPES)):
    ic = Image.new("RGBA", (64, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(ic); d.fontmode = "1"; b = hexc(c)
    d.polygon(chamfer(1, 3, 62, 24, 6), fill=darken(b, 0.6)); d.polygon(chamfer(3, 5, 60, 22, 5), fill=b)
    d.polygon(chamfer(4, 6, 59, 12, 4), fill=lighten(b, 0.3))
    label(d, (32, 14), name, (255, 255, 255, 255), darken(b, 0.7), SMALL)
    icons.alpha_composite(ic, (0, i * 28))
icons.save(OUT + "../types.png")

# ---------------- cajas de vida (misma geometria que Essentials: nombre en (base+8,12), Nv en (base+140,16),
# barra PS en (base+102,40) 96x6, numeros PS en (base+80,52), EXP en (base+6,74) 192x4)
def tiny(d, x, y, text, col):
    G = {"P": ["111", "101", "111", "100", "100"], "S": ["111", "100", "111", "001", "111"], "N": ["101", "111", "111", "111", "101"],
         "v": ["000", "000", "101", "101", "010"]}
    for ch in text:
        g = G[ch]
        for yy, row in enumerate(g):
            for xx, v in enumerate(row):
                if v == "1": d.rectangle((x + xx * 2, y + yy * 2, x + xx * 2 + 1, y + yy * 2 + 1), fill=col)
        x += len(g[0]) * 2 + 2

def databox(w, h, base, foe, exp):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bot = h - 3 if exp else h - 6
    # barra principal en angulo: el rival entra por la izquierda, el jugador por la derecha (como en B/N)
    x0, x1 = (0, w - 6) if foe else (base - 12, w)
    poly = chamfer(x0, 4, x1, bot, 12, left=not foe, right=foe)
    steel(im, poly)
    d = ImageDraw.Draw(im)
    d.line(poly + [poly[0]], fill=LINE_D, width=3); d.line(poly + [poly[0]], fill=LINE, width=1)
    d.line((x0 + (14 if not foe else 2), 7, x1 - (14 if foe else 2), 7), fill=lighten(STEEL_T, 0.25))   # brillo superior
    # parte visible: el rival entra 16 px por la izquierda; el jugador asoma 16 px por la derecha (spriteX de Essentials)
    bx0, bx1 = (base + 2, base + 212) if foe else (base + 2, 240)
    brackets(d, bx0, 8, bx1, (70 if exp else bot - 3), 5)
    hx = base + 102
    d.rectangle((hx - 28, 37, hx + 99, 48), fill=hexc("#0b0e12"))                  # pista de la barra de PS
    d.rectangle((hx - 26, 38, hx - 4, 47), fill=LINE); d.fontmode = "1"
    text_c(d, hx - 15, 42.5, "PS", TAG, hexc("#0b0e12"))
    d.rectangle((hx - 1, 38, hx + 96, 47), fill=hexc("#05070a")); d.rectangle((hx, 39, hx + 95, 46), fill=hexc("#1b232b"))
    for gx in range(hx + 8, hx + 96, 8): d.line((gx, 39, gx, 46), fill=hexc("#232d37"))   # rejilla de radar
    if exp:
        ex = base + 6
        d.rectangle((ex - 2, 72, ex + 193, 78), fill=hexc("#0b0e12")); d.rectangle((ex, 74, ex + 191, 77), fill=hexc("#1b232b"))
    return im
databox(260, 84, 34, False, True).save(OUT + "databox_normal.png")
databox(260, 62, 16, True, False).save(OUT + "databox_normal_foe.png")
databox(260, 62, 34, False, False).save(OUT + "databox_thin.png")
databox(260, 62, 16, True, False).save(OUT + "databox_thin_foe.png")
lv = Image.new("RGBA", (22, 14), (0, 0, 0, 0)); ld = ImageDraw.Draw(lv); ld.fontmode = "1"
text_c(ld, 11, 6.5, "Nv", TAG, LINE); lv.save(OUT + "overlay_lv.png")
hp = Image.new("RGBA", (96, 18)); d = ImageDraw.Draw(hp)
for i, c in enumerate(("#4fd18a", "#e8c838", "#e8483a")):
    d.rectangle((0, i * 6, 95, i * 6 + 5), fill=hexc(c)); d.line((0, i * 6 + 1, 95, i * 6 + 1), fill=lighten(hexc(c), 0.5))
    d.line((0, i * 6 + 5, 95, i * 6 + 5), fill=darken(hexc(c), 0.35))
hp.save(OUT + "overlay_hp.png")
ex = Image.new("RGBA", (192, 4)); d = ImageDraw.Draw(ex); d.rectangle((0, 0, 191, 3), fill=hexc("#3fb4e8")); d.line((0, 0, 191, 0), fill=hexc("#b4e6ff")); ex.save(OUT + "overlay_exp.png")
# numeros (Nv y PS): digitos claros sobre el acero (se recolorea el original de Essentials)
if os.path.exists("tools/orig/UI_Battle/icon_numbers.png"):
    num = Image.open("tools/orig/UI_Battle/icon_numbers.png").convert("RGBA"); p = num.load()
    for y in range(num.height):
        for x in range(num.width):
            r, g, b, a = p[x, y]
            if a: p[x, y] = (232, 244, 236, a) if (r + g + b) < 400 else (24, 40, 32, a)
    num.save(OUT + "icon_numbers.png")

# ---------------- paneles inferiores 512x96: acero con rejilla de radar, marco de codec con esquineras
def panel():
    im = Image.new("RGBA", (512, 96)); steel(im, [(0, 0), (511, 0), (511, 95), (0, 95)], 255)
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 16): d.line((x, 2, x, 95), fill=(40, 70, 52, 255))
    for y in range(8, 96, 16): d.line((0, y, 511, y), fill=(40, 70, 52, 255))
    d.line((0, 0, 511, 0), fill=LINE); d.line((0, 1, 511, 1), fill=LINE_D)
    return im, d
def msgbox(im, x0, y0, x1, y1, corners=True):
    d = ImageDraw.Draw(im)
    poly = chamfer(x0, y0, x1, y1, 8)
    d.polygon(poly, fill=hexc("#07090c", 235)); d.line(poly + [poly[0]], fill=LINE_D, width=3); d.line(poly + [poly[0]], fill=LINE, width=1)
    if corners: brackets(d, x0 + 5, y0 + 5, x1 - 5, y1 - 5, 7, lighten(LINE, 0.4))
im, d = panel(); msgbox(im, 6, 6, 505, 89); im.save(OUT + "overlay_message.png")
im, d = panel(); msgbox(im, 6, 6, 246, 89); im.save(OUT + "overlay_command.png")
im, d = panel(); msgbox(im, 392, 6, 505, 89, False); im.save(OUT + "overlay_fight.png")   # recuadro pequeno: sin esquineras (rozaban el PP)
print("interfaz MGS x B/N generada en", OUT)
