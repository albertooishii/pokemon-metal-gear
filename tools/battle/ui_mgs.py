#!/usr/bin/env python3
"""Interfaz de combate al estilo de Blanco/Negro (la de los juegos de Eric Lostie parte del mismo kit) en los colores del codec:
los recuadros de vida del kit Essentials-BW (enemyBox, playerBox) recoloreados al acero verdoso, con nuestra etiqueta "PS" y su
"Lv." naranja traducido a "Nv."; los botones con la forma, la trama de puntos y el borde de color de los del kit (move_FIRE...),
a nuestro tamano; los paneles de abajo, oscuros y lisos. Las posiciones de lo que se escribe encima, en batalla_info.rb.
Uso: python3 tools/battle/ui_mgs.py [carpeta_salida]   (por defecto game/Graphics/UI/Battle/)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/UI/Battle").rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)
BOLD = ImageFont.truetype("game/Fonts/power clear bold.ttf", 26)
SMALL = ImageFont.truetype("game/Fonts/power clear.ttf", 13)
def hexc(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def mix(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (c1[3] if len(c1) > 3 else 255,)
def lighten(c, t): return mix(c, (255, 255, 255, 255), t)
def darken(c, t): return mix(c, (0, 0, 0, 255), t)

LINE = hexc("#4fd18a")                                      # filete verde codec
LINE_D = hexc("#1f5a3c")

def chamfer(x0, y0, x1, y1, c, left=True, right=True):
    """Poligono con las esquinas cortadas a 45 grados (como las barras de B/N)"""
    pts = []
    pts += [(x0 + c, y0)] if left else [(x0, y0)]
    pts += [(x1 - c, y0), (x1, y0 + c)] if right else [(x1, y0)]
    pts += [(x1, y1 - c), (x1 - c, y1)] if right else [(x1, y1)]
    pts += [(x0 + c, y1), (x0, y1 - c)] if left else [(x0, y1)]
    if left: pts += [(x0, y0 + c)]
    return pts

def label(d, xy, text, fill, outline, font=BOLD, anchor="mm"):
    x, y = xy
    if anchor == "mm":                                          # centro visual de las letras
        l, t, r, b = d.textbbox((0, 0), text, font=font)
        x, y, anchor = x - (l + r) / 2, y - (t + b) / 2, "la"
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.text((x + dx, y + dy), text, font=font, fill=outline, anchor=anchor)
    d.text((x, y), text, font=font, fill=fill, anchor=anchor)

# ---------------- botones (B/N): hexagono con las puntas a 45 grados, borde doble del color y la trama de puntos del kit; el
# seleccionado, con el borde encendido y la trama tenida del color
KIT = "referencias/essentials_bw/repo/Graphics/Pictures/BattleUI/"
DOTS = Image.open(KIT + "move_FIRE.png").convert("RGBA").crop((36, 8, 42, 14))   # (la trama de 6x6 del kit)
def hexmask(w, h, inset, top=5, bot=2):
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); y0, y1 = top + inset, h - bot - 1 - inset; s = (y1 - y0) // 2
    d.polygon([(s + inset + 1, y0), (w - s - inset - 2, y0), (w - inset - 2, y0 + s), (w - s - inset - 2, y1), (s + inset + 1, y1),
               (inset + 1, y0 + s)], fill=255)
    return m
def hexbutton(w, h, col, text, sel, txt_col=None):
    col = mix(col, hexc("#78827e"), 0.25)                       # (apagados, como todo el juego)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for inset, c in ((0, lighten(col, 0.6) if sel else darken(col, 0.65)), (2, lighten(col, 0.3) if sel else col),
                     (4, darken(col, 0.4)), (6, hexc("#141c1c"))):
        im.paste(c, (0, 0), hexmask(w, h, inset))
    fill = Image.new("RGBA", (w, h))
    for y in range(0, h, 6):
        for x in range(0, w, 6): fill.paste(DOTS, (x, y))
    lo, hi = (mix(hexc("#1a2424"), col, 0.35), mix(hexc("#3c504c"), col, 0.35)) if sel else (hexc("#1a2424"), hexc("#283634"))
    px = fill.load()
    for y in range(h):
        for x in range(w): px[x, y] = hi if px[x, y][0] > 50 else lo
    im.paste(fill, (0, 0), hexmask(w, h, 8))
    if text:
        d = ImageDraw.Draw(im); d.fontmode = "1"
        label(d, (w // 2, (5 + h - 2) // 2), text, hexc("#ffffff") if sel else (txt_col or lighten(col, 0.25)), darken(col, 0.75))
    return im

CMDS = [("LUCHAR", "#e04a3a"), ("POKéMON", "#4fbf6a"), ("MOCHILA", "#e8a838"), ("HUIR", "#4a8ad0"),
        ("LLAMAR", "#4a8ad0"), ("BALL", "#e04a3a"), ("PIEDRA", "#4fbf6a"), ("CEBO", "#e8a838"),
        ("BALL", "#e8a838"), ("CANCELAR", "#4a8ad0"), ("ÁNIMO", "#4a8ad0"), ("LANZAR", "#b07a38")]
sheet = Image.new("RGBA", (260, 46 * len(CMDS)), (0, 0, 0, 0))
for i, (t, c) in enumerate(CMDS):
    for sel in (0, 1): sheet.alpha_composite(hexbutton(130, 46, hexc(c), t, sel == 1), (sel * 130, i * 46))
sheet.save(OUT + "cursor_command.png")

# ---------------- botones de movimiento 192x46 por tipo (el nombre lo escribe el juego, en claro: batalla.rb)
TYPES = ["#a8a878", "#c03028", "#a890f0", "#a040a0", "#e0c068", "#b8a038", "#a8b820", "#705898", "#b8b8d0", "#68a090",
         "#f08030", "#6890f0", "#78c850", "#f8d030", "#f85888", "#98d8d8", "#7038f8", "#705848", "#ee99ac",
         "#3f2f5c"]                                                     # (el ultimo, Oscuro: los Pokemon Oscuros de Colosseum, para Mantis)
sheet = Image.new("RGBA", (384, 46 * len(TYPES)), (0, 0, 0, 0))
for i, c in enumerate(TYPES):
    for sel in (0, 1):
        b = hexbutton(192, 46, darken(hexc(c), 0.15), "", sel == 1)
        sheet.alpha_composite(b, (sel * 192, i * 46))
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
              "FUEGO", "AGUA", "PLANTA", "ELÉCTRICO", "PSÍQUICO", "HIELO", "DRAGÓN", "SINIESTRO", "HADA", "OSCURO"]
icons = Image.new("RGBA", (64, 28 * len(TYPES)), (0, 0, 0, 0))
for i, (name, c) in enumerate(zip(TYPE_NAMES, TYPES)):
    ic = Image.new("RGBA", (64, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(ic); d.fontmode = "1"; b = hexc(c)
    d.polygon(chamfer(1, 3, 62, 24, 6), fill=darken(b, 0.6)); d.polygon(chamfer(3, 5, 60, 22, 5), fill=b)
    d.polygon(chamfer(4, 6, 59, 12, 4), fill=lighten(b, 0.3))
    label(d, (32, 14), name, (255, 255, 255, 255), darken(b, 0.7), SMALL)
    icons.alpha_composite(ic, (0, i * 28))
icons.save(OUT + "../types.png")
# los cuadraditos (types_mini, los del [SV] Summary Screen: 12x12 a x2, cuadrado de color con las esquinas cortadas y el simbolo en blanco)
# con el de Oscuro al final: un aura en forma de llama, hueca por dentro
SHADOW_GLYPH = ["......#.....", ".....##.....", "....###..#..", "...####.##..", "..########..", "..###..###..",
                ".###....###.", ".##......##.", ".##......##.", "..##....##..", "...######...", "............"]
mini = Image.open("referencias/sv_summary/Base Plugin/Graphics/UI/types_mini.png").convert("RGBA")
ic = Image.new("RGBA", (12, 12), hexc(TYPES[-1]))
for x, y in ((0, 0), (11, 0), (0, 11), (11, 11)): ic.putpixel((x, y), (0, 0, 0, 0))
for y, row in enumerate(SHADOW_GLYPH):
    for x, ch in enumerate(row):
        if ch == "#": ic.putpixel((x, y), (248, 248, 248, 255))
out = Image.new("RGBA", (mini.width + 24, 24)); out.alpha_composite(mini); out.alpha_composite(ic.resize((24, 24), Image.NEAREST), (mini.width, 0))
out.save(OUT + "../types_mini.png")

# ---------------- recuadros de vida: los del kit de B/N recoloreados (grises -> acero del codec, nada negro), sin su "Lv" (va el
# "Nv." aparte) y con nuestra etiqueta "PS"; lienzo con 10 px arriba (el nombre, encima de la barra) y 16 abajo (el estado)
GRAY = {255: (214, 232, 226), 248: (214, 232, 226), 214: (176, 200, 192), 208: (176, 200, 192), 181: (140, 166, 158),
        99: (72, 96, 90), 96: (70, 94, 88), 49: (34, 46, 44), 33: (22, 30, 30), 32: (22, 30, 30)}
PS = Image.open("work/backup_sprites/UI_Battle_codec/databox_normal_foe_orig.png").convert("RGBA").crop((92, 38, 115, 48))
def kitbox(name, lv_x, ps_x):
    k = Image.open(KIT + name).convert("RGBA"); px = k.load()
    for y in range(k.height):
        for x in range(k.width):
            r, g, b, a = px[x, y]
            if not a: continue
            if r > 150 and b < 60 or y < 20 and lv_x <= x <= lv_x + 30: px[x, y] = (0, 0, 0, 0)   # (fuera el "Lv" naranja)
            elif r == g == b and r in GRAY: px[x, y] = GRAY[r] + (a,)
    k.alpha_composite(PS, (ps_x, 21))
    im = Image.new("RGBA", (k.width, k.height + 26)); im.alpha_composite(k, (0, 10))
    return im
foe, pl = kitbox("enemyBox.png", 160, 60), kitbox("playerBox.png", 152, 84)
foe.save(OUT + "databox_normal_foe.png"); pl.save(OUT + "databox_normal.png")
foe.crop((0, 0, foe.width, 54)).save(OUT + "databox_thin_foe.png")   # (los finos de los dobles: solo la barra; el estado, en lugar de
pl.crop((0, 0, pl.width, 54)).save(OUT + "databox_thin.png")         #  los tipos, y sin los PS en numero)
# el "Lv." naranja del kit, traducido: "Nv." como el suyo (letras de un pixel a x2, el contorno pegado a ellas, la sombra en la "v")
NV = ["######......", "#O##O#......", "#OO#O#######", "#O#OO#O#O###", "#O##O#ddd###", "#O##O##O##O#", "############"]
PAL = {"#": (22, 30, 30, 255), "O": (248, 168, 0, 255), "d": (160, 128, 40, 255)}
nv = Image.new("RGBA", (len(NV[0]), len(NV)))
for y, r in enumerate(NV):
    for x, c in enumerate(r):
        if c in PAL: nv.putpixel((x, y), PAL[c])
nv.resize((nv.width * 2, nv.height * 2), Image.NEAREST).save(OUT + "overlay_lv.png")
Image.open(KIT + "battleBoxOwned.png").convert("RGBA").save(OUT + "icon_own.png")
# barras: PS de 96x4 (el hueco del kit), con su brillo arriba; experiencia de 160x2
hp = Image.new("RGBA", (96, 12)); d = ImageDraw.Draw(hp)
for i, c in enumerate(("#4fd18a", "#e8c838", "#e8483a")):
    d.rectangle((0, i * 4, 95, i * 4 + 3), fill=darken(hexc(c), 0.2)); d.rectangle((0, i * 4, 95, i * 4 + 1), fill=hexc(c))
hp.save(OUT + "overlay_hp.png")
# el del rival jefe (el Hind D, REX: los jefes del DBK, batalla_info.rb): no es un Pokemon, solo su barra: la del rival, sin "PS", BOSS_EXTRA px mas
# larga, con el hueco de la vida a todo lo largo (del borde de la izquierda a la punta) y el doble de alto (dos filas de arte mas, las de su
# brillo); y su barra de PS a juego
BOSS_EXTRA = 40
def thick(im):
    """dos filas de arte mas (las del brillo del hueco, 34-35, dos veces mas)"""
    w, h = im.size; out = Image.new("RGBA", (w, h + 4))
    out.alpha_composite(im.crop((0, 0, w, 36)))
    out.alpha_composite(im.crop((0, 34, w, 36)), (0, 36)); out.alpha_composite(im.crop((0, 34, w, 36)), (0, 38))
    out.alpha_composite(im.crop((0, 36, w, h)), (0, 40))
    return out
def thick_tip(tip):
    """la punta, para la barra gruesa: su diagonal de arriba sigue bajando (un pixel de arte a la derecha cada dos filas) dos pasos mas y lo de
    abajo, desde la fila de la punta, baja y se corre lo mismo: la flecha, 4 px mas larga y con la punta en medio de la barra"""
    w, h = tip.size; out = Image.new("RGBA", (w + 4, h + 4))
    def row(y, dx):                                                              # (esa fila, corrida dx px: a la izquierda, el color del cuerpo)
        r = Image.new("RGBA", (w + 4, 1)); r.alpha_composite(tip.crop((0, y, w, y + 1)), (dx, 0))
        if dx: r.alpha_composite(Image.new("RGBA", (dx, 1), tip.getpixel((0, y))))
        return r
    for y in range(h + 4):
        out.alpha_composite(row(y, 0) if y < 38 else row(36 + y % 2, y - 36 - y % 2) if y < 42 else row(y - 4, 4), (0, y))
    return out
def boss_box(box):
    w, h = box.size
    cols = [box.crop((0, 0, 4, h)), box.crop((86, 0, 88, h))]                    # (el acero del borde y el borde del hueco)
    n = w + BOSS_EXTRA - 38                                                      # (lo de dentro del hueco)
    cols += [box.crop((120, 0, 121, h))] * n + [box.crop((184, 0, 190, h))]     # (su otro borde y un poco de acero)
    flat = Image.new("RGBA", (w + BOSS_EXTRA - 26, h)); x = 0
    for c in cols: flat.alpha_composite(c, (x, 0)); x += c.width
    im = Image.new("RGBA", (w + BOSS_EXTRA, h + 4))
    im.alpha_composite(thick(flat)); im.alpha_composite(thick_tip(box.crop((226, 0, w, h))), (flat.width, 0))   # (y la punta)
    return im, n
bb, BOSS_HP = boss_box(foe); bb.save(OUT + "databox_boss_foe.png")
hpb = Image.new("RGBA", (BOSS_HP, 24)); d = ImageDraw.Draw(hpb)
for i, c in enumerate(("#4fd18a", "#e8c838", "#e8483a")):
    d.rectangle((0, i * 8, hpb.width - 1, i * 8 + 7), fill=darken(hexc(c), 0.2)); d.rectangle((0, i * 8, hpb.width - 1, i * 8 + 3), fill=hexc(c))
hpb.save(OUT + "overlay_hp_boss.png")
ex = Image.new("RGBA", (160, 2)); d = ImageDraw.Draw(ex); d.rectangle((0, 0, 159, 1), fill=hexc("#3fb4e8")); ex.save(OUT + "overlay_exp.png")
# numeros (Nv y PS): digitos claros sobre el acero (se recolorea el original de Essentials)
if os.path.exists("tools/orig/UI_Battle/icon_numbers.png"):
    num = Image.open("tools/orig/UI_Battle/icon_numbers.png").convert("RGBA"); p = num.load()
    for y in range(num.height):
        for x in range(num.width):
            r, g, b, a = p[x, y]
            if a: p[x, y] = (232, 244, 236, a) if (r + g + b) < 400 else (24, 40, 32, a)
    num.save(OUT + "icon_numbers.png")

# ---------------- paneles inferiores 512x96: oscuros y lisos, con el filete verde arriba; el de lucha, con el recuadro del tipo y
# los PP (un boton verde del codec)
def panel():
    im = Image.new("RGBA", (512, 96), hexc("#101818")); d = ImageDraw.Draw(im)
    d.line((0, 0, 511, 0), fill=LINE); d.line((0, 1, 511, 1), fill=LINE_D)
    return im
panel().save(OUT + "overlay_message.png")
panel().save(OUT + "overlay_command.png")
im = panel(); im.alpha_composite(hexbutton(116, 90, LINE, "", False), (390, 3)); im.save(OUT + "overlay_fight.png")
print("interfaz de combate generada en", OUT)
