#!/usr/bin/env python3
"""Icono del Ketchup (objeto clave: el bote que trae Otacon a la celda, MGS1), al estilo de los de Pokemon B/N: 24x24 de arte, x2, con su
contorno gris oscuro y la luz de arriba a la izquierda, como el Agua Fresca (FRESHWATER). Tres versiones:
  A: bote de apretar, el tapon blanco arriba, la etiqueta blanca con un tomate
  B: el mismo, boca abajo (el tapon abajo, como los de ahora)
  C: el de A sin etiqueta: rojo entero con su brillo
Salida: work/capturas/icono_ketchup.png (las tres) y work/iconos/ketchup_<v>.png; --install <v>: Graphics/Items/KETCHUP.png
Uso: python3 tools/icono_ketchup.py [--install A]"""
import sys
from PIL import Image
O, W, w, g = (48, 48, 48), (248, 248, 248), (208, 208, 216), (160, 160, 176)
L, R, r, D = (248, 120, 104), (216, 56, 48), (168, 32, 32), (112, 24, 24)
G, GD = (112, 176, 96), (64, 128, 48)

def bottle(label=True):
    # cuerpo redondeado: por filas, de donde a donde va (sin el contorno), de los hombros al culo
    rows = {6: (9, 14), 7: (8, 15), 8: (7, 16)} | {y: (7, 16) for y in range(9, 19)} | {19: (7, 16), 20: (8, 15), 21: (9, 14)}
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); p = im.load()
    def put(x, y, c): p[x, y] = c + (255,)
    for x in (11, 12): put(x, 0, O)                                  # boquilla y tapon ancho de bisagra (redondeado, con luz a la izquierda)
    put(10, 1, O); put(11, 1, W); put(12, 1, w); put(13, 1, O)
    for x in range(9, 15): put(x, 2, O)
    put(8, 3, O); [put(9 + i, 3, c) for i, c in enumerate((W, W, W, W, w, g))]; put(15, 3, O)
    put(8, 4, O); [put(9 + i, 4, c) for i, c in enumerate((W, W, w, w, w, g))]; put(15, 4, O)
    put(8, 5, O); [put(9 + i, 5, c) for i, c in enumerate((g, g, g, g, g, (136, 136, 152)))]; put(15, 5, O)
    for y, (x0, x1) in rows.items():                                 # el cuerpo: luz a la izquierda, sombra a la derecha y abajo
        put(x0 - 1, y, O); put(x1 + 1, y, O)
        for x in range(x0, x1 + 1):
            k = (x - 7) / 9
            c = L if 0.05 < k < 0.25 else R if k < 0.7 else r if k < 0.9 else D
            if y >= 19 and c == R: c = r
            put(x, y, c)
    for x in range(9, 15): put(x, 22, O)
    put(7, 7, O); put(16, 7, O); put(6, 8, O); put(17, 8, O); put(7, 20, O); put(16, 20, O); put(8, 21, O); put(15, 21, O)
    if label:
        for y in range(11, 17):                                      # etiqueta blanca (curvada: en sombra a la derecha)
            for x in range(7, 17): put(x, y, W if x < 13 else w if x < 15 else g)
        for x in range(7, 17): put(x, 11, w if x < 14 else g); put(x, 16, g if x < 14 else (136, 136, 152))
        for (x, y) in ((11, 12), (10, 13), (11, 13), (12, 13), (13, 13), (10, 14), (11, 14), (12, 14), (13, 14), (11, 15), (12, 15)):
            put(x, y, R)                                             # el tomate (redondo, con su brillo y su sombra)
        put(10, 13, L); put(13, 14, r); put(12, 15, r); put(13, 13, R)
        put(11, 12, G); put(12, 12, GD); put(12, 11, GD)              # sus hojas
    for y in (8, 9, 17, 18): put(9, y, (255, 176, 160))               # (el brillo del plastico)
    return im

V = {"A": bottle(), "B": bottle().transpose(Image.FLIP_TOP_BOTTOM), "C": bottle(label=False)}
for k, im in V.items(): im.resize((48, 48), Image.NEAREST).save(f"work/iconos/ketchup_{k}.png")
# las tres juntas, con iconos de Pokemon al lado (el Agua Fresca y el Refresco), x4
from PIL import ImageDraw, ImageFont
f = ImageFont.truetype("game/Fonts/power clear.ttf", 22)
cmp = [("A", V["A"]), ("B", V["B"]), ("C", V["C"]), ("Agua", Image.open("game/Graphics/Items/FRESHWATER.png").convert("RGBA").resize((24, 24), Image.NEAREST)),
       ("Refresco", Image.open("game/Graphics/Items/SODAPOP.png").convert("RGBA").resize((24, 24), Image.NEAREST))]
out = Image.new("RGBA", (len(cmp) * 112, 136), (90, 90, 110, 255)); d = ImageDraw.Draw(out)
for i, (n, im) in enumerate(cmp):
    out.alpha_composite(im.resize((96, 96), Image.NEAREST), (i * 112 + 8, 32)); d.text((i * 112 + 8, 4), n, font=f, fill=(255, 230, 120))
out.save("work/capturas/icono_ketchup.png")
if "--install" in sys.argv:
    v = sys.argv[sys.argv.index("--install") + 1]; V[v].resize((48, 48), Image.NEAREST).save("game/Graphics/Items/KETCHUP.png"); print("instalado", v)
