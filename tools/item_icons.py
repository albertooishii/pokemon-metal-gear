#!/usr/bin/env python3
"""Iconos de los objetos de Metal Gear (24x24 de arte, x2 = 48x48) y charset de Snake dentro de la caja (snake_box).
Cada icono se dibuja en colores planos y luego se sombrea como los de Pokemon (shade): luz arriba a la izquierda,
sombra abajo a la derecha, un degradado suave de arriba abajo y el contorno en un tono oscuro del propio objeto (nada negro).
Salida: work/capturas/iconos/ (y, con --install, Graphics/Items/<ID>.png y Graphics/Characters/snake_box.png)
Uso: python3 tools/item_icons.py [--install]"""
import sys, os
from PIL import Image, ImageDraw
OL = "#1a1410"
INSTALL = "--install" in sys.argv
os.makedirs("work/capturas/iconos", exist_ok=True)

def _mul(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)
def shade(im):
    src = im.load(); out = im.copy(); px = out.load(); W, H = im.size; ol = tuple(int(OL[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    def at(x, y): return src[x, y] if 0 <= x < W and 0 <= y < H else (0, 0, 0, 0)
    for y in range(H):
        for x in range(W):
            c = src[x, y]
            if c[3] == 0: continue
            if c == ol:                                                  # contorno: el tono oscuro del color de al lado
                nb = [at(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
                nb = [n for n in nb if n[3] and n != ol]
                base = max(set(nb), key=nb.count) if nb else (90, 80, 70, 255)
                px[x, y] = _mul(base, 0.38); continue
            f = 1.10 - 0.20 * y / (H - 1)                                # degradado de arriba abajo
            edge = lambda n: n[3] == 0 or n == ol                        # (el borde de la pieza: contorno o fuera)
            if edge(at(x, y - 1)) or edge(at(x - 1, y)): f += 0.18       # canto con luz (arriba / izquierda)
            elif edge(at(x, y + 1)) or edge(at(x + 1, y)): f -= 0.18     # canto en sombra (abajo / derecha)
            px[x, y] = _mul(c, f)
    return out

def icon(name, draw):
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); draw(ImageDraw.Draw(im))
    im = shade(im).resize((48, 48), Image.NEAREST)
    im.save(f"work/capturas/iconos/{name}.png")
    if INSTALL: im.save(f"game/Graphics/Items/{name}.png")

def box(letter, x0=3, y0=6, x1=20, y1=20):                                       # con la letra y el rotulo de estarcido, como la del
    def dr(d):                                                                   #   mapa (snake_box: LETTERS, mas abajo)
        d.polygon([(x0, y0 + 3), (x0 + 4, y0), (x1 + 1, y0), (x1 - 3, y0 + 3)], fill="#d9b27a", outline=OL)     # tapa
        d.rectangle((x0, y0 + 3, x1 - 3, y1), fill="#b98b54", outline=OL)                                       # frente
        d.polygon([(x1 - 3, y0 + 3), (x1 + 1, y0), (x1 + 1, y1 - 3), (x1 - 3, y1)], fill="#94683a", outline=OL)  # lado
        for y, row in enumerate(LETTERS[letter]):
            for x, ch in enumerate(row):
                if ch == "#": d.point((x0 + 2 + x, y0 + 6 + y), fill="#5e3f22")
        for k in range(3): d.line((x0 + 8, y0 + 7 + k * 2, x0 + 12, y0 + 7 + k * 2), fill="#6e4b2a")
    return dr
LETTERS = {"A": [".##.", "#..#", "####", "#..#", "#..#"], "B": ["###.", "#..#", "###.", "#..#", "###."],
           "C": [".###", "#...", "#...", "#...", ".###"]}
icon("CARDBOARDBOXA", box("A")); icon("CARDBOARDBOXB", box("B")); icon("CARDBOARDBOXC", box("C"))

# Llave PAL (MGS1): tarjeta "Permissive Action Link Key" en gris muy oscuro con su emblema y su franja de color (referencias/llaves_pal.png).
# La misma llave cambia con la temperatura: normal (amarilla), caliente (roja) y fria (azul)
CARD = "#30343c"
def pal(col, dk, kind):
    def dr(d):
        d.rounded_rectangle((0, 3, 23, 19), radius=1, fill=CARD, outline=OL)
        d.rectangle((14, 4, 22, 18), fill=col)                                     # la franja de color de la derecha
        d.line((3, 17, 11, 17), fill="#8a8f98")                                    # el texto (Permissive Action Link Key)
        x0, y0, x1, y1 = 2, 5, 12, 15                                              # el emblema de arriba a la izquierda
        if kind == "y":                                                            # cuadro con una L invertida y una raya en medio
            d.rectangle((x0, y0, x1, y1), outline=col)
            d.line((x0 + 2, y0 + 2, x0 + 2, y1), fill=col); d.line((x0 + 2, y0 + 2, x1, y0 + 2), fill=col); d.line((x0 + 4, y0 + 4, x1, y0 + 4), fill=col)
            for k in (0, 2): d.line((16 + k, 6 + k, 16 + k, 18), fill=dk); d.line((16 + k, 6 + k, 22, 6 + k), fill=dk)
            d.line((20, 12, 22, 12), fill=dk)
        if kind == "r":                                                            # cuadro con la diagonal, bajando de izquierda a derecha
            d.rectangle((x0, y0, x1, y1), outline=col); d.line((x0, y0, x1, y1), fill=col)
            d.line((15, 5, 21, 5), fill=dk); d.line((15, 17, 21, 17), fill=dk); d.line((15, 5, 21, 17), fill=dk)   # (una Z invertida;
            d.point((16, 6), fill=col); d.point((15, 6), fill=dk)                                  #   arriba, de esquina con la raya)
        if kind == "b":                                                            # cuadro con la W
            d.rectangle((x0, y0, x1, y1), outline=col)
            for j, row in enumerate(["#...#...#", "#...#...#", "#...#...#", ".#..#..#.", ".#.#.#.#.", ".#.#.#.#.", "..#...#..", "..#...#..", "..#...#.."]):   # (en diagonal, de arriba
                for i, c in enumerate(row):                                                                              #   abajo del todo)
                    if c == "#": d.point((x0 + 1 + i, y0 + 1 + j), fill=col)
            W = ["#...#...#"] * 4 + [".#..#..#."] * 2 + [".#.#.#.#."] * 3 + ["..#...#.."] * 4   # (la de la franja, como la del emblema)
            for j, row in enumerate(W):
                for i, c in enumerate(row):
                    if c == "#": d.point((14 + i, 5 + j), fill=dk)
    return dr
icon("PALKEY", pal("#e3c23a", "#7a6418", "y")); icon("PALKEY_HOT", pal("#d8473a", "#7a2018", "r")); icon("PALKEY_COLD", pal("#39b9cf", "#145f6e", "b"))

def grenade(body, band):
    def dr(d):
        d.ellipse((5, 7, 18, 21), fill=body, outline=OL); d.rectangle((9, 3, 14, 8), fill="#6d7686", outline=OL)
        d.line((14, 4, 19, 8), fill="#c9d1dc", width=2); d.rectangle((6, 13, 17, 15), fill=band); d.point((8, 10), fill="#ffffff")
    return dr
icon("CHAFFGRENADE", grenade("#7f8c99", "#e8d24a"))
icon("STUNGRENADE", grenade("#4d5a3a", "#d94a3a"))

# detector de minas: el Zahori de Pokemon (Dowsing Machine) tal cual
d_icon = Image.open("game/Graphics/Items/DOWSINGMACHINE.png").convert("RGBA"); d_icon.save("work/capturas/iconos/MINEDETECTOR.png")
if INSTALL: d_icon.save("game/Graphics/Items/MINEDETECTOR.png")


# tarjetas de acceso: el icono del Ticket Aurora de Pokemon, recoloreado por nivel (gris, azul, verde, amarillo, naranja,
# rojo y morado); se queda su sombreado
import colorsys
def recolor(src, fn):
    im = Image.open(f"game/Graphics/Items/{src}.png").convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a: continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); new = fn(h, l, s)
            if new: px[x, y] = tuple(int(v * 255) for v in colorsys.hls_to_rgb(*new)) + (a,)
    return im
def save_icon(name, im):
    im.save(f"work/capturas/iconos/{name}.png")
    if INSTALL: im.save(f"game/Graphics/Items/{name}.png")
LV = [(0.0, 0.0), (0.55, 0.85), (0.33, 0.85), (0.15, 0.85), (0.08, 0.85), (0.0, 0.85), (0.78, 0.85)]   # (tono, saturacion)
for n in range(1, 8):
    hue, sat = LV[n - 1]
    save_icon(f"KEYCARD{n}", recolor("AURORATICKET", lambda h, l, s, hue=hue, sat=sat: (hue, l, s * sat) if s > 0.2 else None))

# charset: Snake dentro de la caja, en 3/4 como en Blanco/Negro (tapa con luz y sus solapas, frente en sombra con la
# "A" de estarcido, sombra gris azulada al suelo). La caja es igual en todas las direcciones: lo que dice hacia donde va
# son las botas de Snake, que asoman por debajo (las de su charset aprobado, snake_walk); al andar se balancea un pixel
S = 32
def lerp_c(c0, c1, f): return tuple(int(a + (b - a) * f) for a, b in zip(c0, c1)) + (255,)
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def box_map(fr, X0, Y0, X1, Y1, letter):
    d = ImageDraw.Draw(fr); LID = 7                                              # filas de tapa (vista desde arriba)
    for y in range(Y0, Y0 + LID):                                                # tapa: carton con luz, algo mas claro arriba
        d.line((X0, y, X1, y), fill=lerp_c(hx("#e3bf86"), hx("#d2a96d"), (y - Y0) / LID))
    mid = Y0 + LID // 2
    d.line((X0, mid, X1, mid), fill=hx("#b98c55"))                               # union de las dos solapas
    d.line((X0 + 1, mid + 1, X1 - 1, mid + 1), fill=hx("#efd4a4"))               # (canto con luz de la de delante)
    cx = (X0 + X1) // 2; d.rectangle((cx - 2, Y0, cx + 2, Y0 + LID - 1), fill=hx("#c9b48c"))   # cinta de embalar
    d.line((cx - 2, Y0, cx - 2, Y0 + LID - 1), fill=hx("#d9c7a2"))
    d.line((X0, Y0 + LID, X1, Y0 + LID), fill=hx("#f2dcb0"))                     # canto iluminado entre tapa y frente
    for y in range(Y0 + LID + 1, Y1 + 1):                                        # frente: en sombra, mas oscuro abajo
        d.line((X0, y, X1, y), fill=lerp_c(hx("#b0814c"), hx("#835b33"), (y - Y0 - LID - 1) / max(1, Y1 - Y0 - LID - 1)))
    d.line((X0, Y0 + LID + 1, X0, Y1), fill=hx("#bf9260")); d.line((X1, Y0 + LID + 1, X1, Y1), fill=hx("#74502c"))   # cantos
    ax, ay = X0 + 4, Y0 + LID + 3                                                # la letra de estarcido (Caja A, B o C)
    for y, row in enumerate(LETTERS[letter]):
        for x, ch in enumerate(row):
            if ch == "#": fr.putpixel((ax + x, ay + y), hx("#5e3f22") + (255,))
    for k in range(3): d.line((X1 - 8, ay + 1 + k * 2, X1 - 3, ay + 1 + k * 2), fill=hx("#6e4b2a"))   # rotulo
    d.rectangle((X0 - 1, Y0 - 1, X1 + 1, Y1 + 1), outline=hx("#4a3018"))         # contorno: marron oscuro (nada negro)
walk = Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA").resize((S * 4, S * 4), Image.NEAREST)
X0, X1, BOT = 6, 25, 25                                                          # caja de 20 de ancho; botas por debajo
for letter, name in (("A", "snake_box"), ("B", "snake_box_b"), ("C", "snake_box_c")):   # (B y C: las que salen mas adelante)
    sheet = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    for row in range(4):
        for col in range(4):
            fr = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dy = 1 if col % 2 else 0
            sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((X0 - 1, BOT + 2, X1 + 1, BOT + 6), fill=(40, 48, 66, 90))
            fr.alpha_composite(sh)
            cell = walk.crop((col * S, row * S, (col + 1) * S, (row + 1) * S)); a = cell.getchannel("A")
            bottom = max(y for y in range(S) if any(a.getpixel((x, y)) for x in range(S)))
            feet = cell.crop((0, bottom - 4, S, bottom + 1))                         # las botas (las 5 filas de abajo)
            fr.alpha_composite(feet, (0, BOT + 5 - 4))
            box_map(fr, X0, 9 - dy, X1, BOT - dy, letter)
            sheet.alpha_composite(fr, (col * S, row * S))
    sheet.resize((S * 4 * 2, S * 4 * 2), Image.NEAREST).save(f"work/capturas/iconos/{name}.png")
    if INSTALL: sheet.resize((S * 8, S * 8), Image.NEAREST).save(f"game/Graphics/Characters/{name}.png")
    still = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))                        # quieto (objetos.rb): Snake se agacha y la caja
    for row in range(4):                                                         #   queda en el suelo, sin que asomen las botas
        for col in range(4):
            fr = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((X0 - 1, BOT + 1, X1 + 1, BOT + 6), fill=(40, 48, 66, 90))
            fr.alpha_composite(sh); box_map(fr, X0, 9 + 3, X1, BOT + 3, letter)
            still.alpha_composite(fr, (col * S, row * S))
    still.resize((S * 4 * 2, S * 4 * 2), Image.NEAREST).save(f"work/capturas/iconos/{name}_quieta.png")
    if INSTALL: still.resize((S * 8, S * 8), Image.NEAREST).save(f"game/Graphics/Characters/{name}_quieta.png")
print("iconos y caja listos")

# Raciones (Pocion, Super, Hiper y Max) al estilo de la racion de MGS: paquete de campana verde oliva con etiqueta
def ration(label, stars):
    def dr(d):
        d.rectangle((3, 7, 20, 19), fill="#5d6b3e", outline=OL)                 # paquete
        d.rectangle((4, 8, 19, 9), fill="#7c8a55")                              # brillo superior
        d.polygon([(3, 7), (6, 4), (17, 4), (20, 7)], fill="#6f7d4a", outline=OL)  # cierre termosellado
        for x in range(7, 17, 2): d.point((x, 5), fill="#4a5632")
        d.rectangle((5, 11, 18, 16), fill="#efe7cf", outline=OL)                # etiqueta
        d.rectangle((6, 12, 17, 13), fill=label)
        for k in range(stars): d.rectangle((7 + k * 3, 15, 8 + k * 3, 15), fill="#3a2e1e")
    return dr
for name, label, stars in (("POTION", "#d94a3a", 1), ("SUPERPOTION", "#3a7ad9", 2), ("HYPERPOTION", "#e0902a", 3), ("MAXPOTION", "#d9b82a", 4)):
    icon(name, ration(label, stars))
print("raciones listas")

# la camara de vigilancia se genera aparte: tools/camera_sprite.py

def cigs(d):                                                   # cajetilla con un cigarrillo asomando
    d.rectangle((6, 7, 17, 21), fill="#d8d4c8", outline=OL); d.rectangle((6, 7, 17, 11), fill="#c0392b")
    d.rectangle((8, 3, 10, 8), fill="#f4f0e8", outline=OL); d.rectangle((8, 3, 10, 4), fill="#d98a3a")
    d.rectangle((8, 14, 15, 17), fill="#b9b2a0")
icon("CIGARETTES", cigs)

def c4(d):                                                     # C4: bloque de explosivo plastico con cinta, cables y detonador
    d.polygon([(3, 11), (8, 7), (21, 7), (16, 11)], fill="#e6dcb8", outline=OL)          # tapa
    d.rectangle((3, 11, 16, 20), fill="#cbbf92", outline=OL)                             # frente
    d.polygon([(16, 11), (21, 7), (21, 16), (16, 20)], fill="#a89c70", outline=OL)       # lado
    for x0 in (6, 12):                                                                  # dos vueltas de cinta
        d.rectangle((x0, 11, x0 + 1, 20), fill="#4d5638"); d.polygon([(x0, 11), (x0 + 5, 7), (x0 + 6, 7), (x0 + 1, 11)], fill="#4d5638")
    d.rectangle((8, 13, 11, 15), fill="#efe7cf"); d.point((9, 14), fill="#7a6a4a")      # etiqueta
    d.rectangle((13, 3, 18, 8), fill="#5f6878", outline=OL); d.rectangle((14, 4, 15, 5), fill="#e35548")   # detonador con piloto
    d.point((17, 4), fill="#9fd8a8"); d.line((18, 3, 21, 0), fill=OL)                   # y su antena
    d.line((4, 18, 1, 22), fill="#c0392b"); d.line((5, 19, 3, 23), fill="#3a6fb0")       # cables
icon("C4", c4)


# visores (prismaticos, gafas termicas): el Silph Scope de Pokemon recoloreado (carcasa, lentes y correa)
def visor(body, lens, strap):
    def fn(h, l, s):
        if s < 0.18 and l > 0.35: nh, ns, lf = body                              # carcasa (blanca)
        elif s >= 0.18 and (0.55 <= h <= 0.75 or h <= 0.08 or h >= 0.9): nh, ns, lf = lens   # lentes
        elif 0.15 <= h <= 0.55: nh, ns, lf = strap                               # correa
        else: return None
        return (nh, max(0, min(1, l * lf)), ns)
    return recolor("SILPHSCOPE", fn)
save_icon("BINOCULARS", visor((0.58, 0.08, 0.62), (0.57, 0.55, 1.0), (0.6, 0.06, 0.8)))      # acero gris, lentes azules
save_icon("THERMALGOGGLES", visor((0.19, 0.2, 0.5), (0.02, 0.8, 1.0), (0.12, 0.25, 0.7)))    # oliva oscuro, lentes rojas
save_icon("NIGHTVISIONGOGGLES", visor((0.19, 0.2, 0.42), (0.33, 0.5, 0.95), (0.12, 0.25, 0.6)))   # oliva oscuro, lentes verdes
def gas_mask():                                                                  # mascara de gas de los soldados Genoma de MGS1 (diseno de Gemini, redibujado a mano
    im = Image.new("RGBA", (24, 24)); d = ImageDraw.Draw(im)                     #   a 24x24, ya sombreado): correas, careta con orejetas, visores ambar,
    O, D, M, L, H = "#22241d", "#3b3e34", "#545849", "#6c715d", "#868b73"         #   valvula del lado y el filtro de rosca con su rejilla
    d.line((5, 7, 2, 9), fill="#2c2e27", width=2); d.line((2, 9, 2, 14), fill="#2c2e27", width=2); d.line((18, 5, 21, 2), fill="#2c2e27", width=2)
    d.polygon([(6, 2), (7, 0), (9, 2), (14, 2), (16, 0), (17, 2), (18, 5), (18, 9), (16, 13), (7, 13), (5, 9), (5, 5)], fill=M, outline=O)
    d.line((8, 3, 15, 3), fill=L); d.line((6, 5, 6, 8), fill=L); d.point((7, 1), fill=H); d.point((16, 1), fill=L)
    d.line((17, 6, 17, 9), fill=D); d.line((8, 12, 15, 12), fill=D); d.line((11, 9, 11, 11), fill=D); d.line((12, 9, 12, 11), fill=L)
    for ex in (6, 12):
        d.ellipse((ex, 4, ex + 5, 9), fill="#8f9188", outline=O); d.ellipse((ex + 1, 5, ex + 4, 8), fill="#c47c22")
        d.point((ex + 1, 5), fill="#f5c879"); d.point((ex + 2, 5), fill="#e8a443"); d.point((ex + 1, 6), fill="#e8a443"); d.point((ex + 4, 8), fill="#93520f")
    d.rectangle((16, 9, 20, 12), fill=D, outline=O); d.line((18, 9, 18, 12), fill="#a3a59b"); d.point((17, 10), fill=L)
    d.ellipse((6, 12, 17, 23), fill="#45483e", outline=O); d.arc((6, 12, 17, 23), 200, 340, fill="#6a6f5c"); d.line((7, 16, 16, 16), fill="#585c4d")
    d.ellipse((8, 16, 15, 23), fill="#2e302a", outline=O)
    for x0, y0, x1, y1 in ((11, 17, 12, 22), (9, 19, 14, 20), (9, 21, 14, 18)): d.line((x0, y0, x1, y1), fill="#596050")
    return im.resize((48, 48), Image.NEAREST)
save_icon("GASMASK", gas_mask())
save_icon("OPTICALDISC", Image.open("game/Graphics/Items/machine_STEEL.png").convert("RGBA"))   # disco optico de Baker: el disco de MT de acero de Pokemon
# la Poke Ball de las MT en el suelo (Characters/Object ball tm): la de siempre, con el rojo pasado a amarillo dorado
ball = Image.open("game/Graphics/Characters/Object ball.png").convert("RGBA"); bp = ball.load()
for y in range(ball.height):
    for x in range(ball.width):
        r, g, b, a = bp[x, y]
        if not a: continue
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s > 0.3 and (h < 0.06 or h > 0.92): bp[x, y] = tuple(int(v * 255) for v in colorsys.hls_to_rgb(0.13, min(1, l * 1.12), s * 0.95)) + (a,)
ball.save("work/capturas/iconos/Object ball tm.png")
if INSTALL: ball.save("game/Graphics/Characters/Object ball tm.png")
print("C4, visores, disco y bola de MT listos")
