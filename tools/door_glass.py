#!/usr/bin/env python3
"""Puerta de cristal de las oficinas del laboratorio (almacen de cabezas nucleares B2): una sola hoja de cristal, de una casilla
(18x28 de arte sobre 2 de umbral, como door_b1), que al abrirse corre hacia la IZQUIERDA por su carril y se queda visible sobre el
muro (no se mete dentro). Charset 4x4 de fotogramas de 54x30 de arte (x2): la hoja va en el centro y, abierta, ha corrido 17 px
(una casilla) hacia la izquierda, por encima del muro de al lado. Filas = cerrada, abriendo, abriendo, abierta (las que usa
OPEN_LEAF: turn_left, turn_right, turn_up). Salida: work/blocks/door_glass.png y la animacion work/capturas/puerta_cristal.gif
(sobre el muro del B2); con --install, a Graphics/Characters (solo con el visto bueno del autor).
Uso: python3 tools/door_glass.py [--install]"""
import sys
from PIL import Image, ImageDraw
CW, FH, LW, LH = 54, 30, 18, 28
SHIFTS = (0, 5, 11, 17)
def hexa(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)

def leaf():
    im = Image.new("RGBA", (LW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    for y in range(LH):                                                          # el cristal: verde azulado claro, algo mas oscuro abajo
        f = y / (LH - 1); R(1, y, LW - 1, y + 1, (int(168 - 44 * f), int(214 - 36 * f), int(212 - 34 * f), int(96 + 36 * f)))
    R(1, 9, LW - 1, 14, (214, 238, 236, 118)); R(1, 9, LW - 1, 10, (236, 250, 248, 150)); R(1, 13, LW - 1, 14, (150, 190, 190, 120))   # franja esmerilada
    d.line((12, 7, 5, 23), fill=(255, 255, 255, 120)); d.line((13, 7, 6, 23), fill=(255, 255, 255, 60))    # reflejos: dos rayas en diagonal
    d.line((15, 14, 11, 22), fill=(255, 255, 255, 90))
    R(0, 0, LW, 2, hexa("#aab6bd")); R(0, 0, LW, 1, hexa("#d3dce1")); R(0, 2, LW, 3, hexa("#6a767e"))      # marco: arriba (carril) con luz
    R(0, 0, 2, LH, hexa("#9aa6ad")); R(0, 0, 1, LH, hexa("#c4ced4")); R(LW - 2, 0, LW, LH, hexa("#5b676f")); R(LW - 1, 0, LW, LH, hexa("#3c474e"))
    R(0, LH - 4, LW, LH, hexa("#7b8890")); R(0, LH - 4, LW, LH - 3, hexa("#a6b1b8")); R(0, LH - 1, LW, LH, hexa("#3c474e"))   # zocalo de acero
    return im

def frame(shift):
    fr = Image.new("RGBA", (CW, FH), (0, 0, 0, 0)); fr.alpha_composite(leaf(), ((CW - LW) // 2 - shift, 0)); return fr
sheet = Image.new("RGBA", (CW * 4, FH * 4), (0, 0, 0, 0))
for row, sh in enumerate(SHIFTS):
    for col in range(4): sheet.alpha_composite(frame(sh), (col * CW, row * FH))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
sheet.save("work/blocks/door_glass.png")
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/door_glass.png")

# animacion de muestra sobre el muro del B2 (la puerta de la sala 1 de la izquierda: x 22, pie 25)
base = Image.open("work/blocks/almacen_b2_preview.png").convert("RGBA")
X0, Y0, X1, Y1 = 18 * 32, 21 * 32, 28 * 32, 28 * 32
bg = base.crop((X0, Y0, X1, Y1))
cx, yb = 22, 25
frames = []
for sh in (0, 0, 5, 11, 17, 17, 17, 17, 11, 5, 0):
    f = bg.copy(); f.alpha_composite(frame(sh).resize((CW * 2, FH * 2), Image.NEAREST), (cx * 32 + 16 - CW - X0, (yb + 1) * 32 - FH * 2 - Y0))
    frames.append(f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
frames[0].save("work/capturas/puerta_cristal.gif", save_all=True, append_images=frames[1:], loop=0, disposal=2,
               duration=[700, 700, 90, 90, 90, 90, 90, 900, 90, 90, 90])
strip = Image.new("RGBA", (4 * bg.width // 2 + 12, bg.height // 2 + 0), (0, 0, 0, 255))     # las cuatro posturas, una al lado de otra
for k, sh in enumerate(SHIFTS):
    f = bg.copy(); f.alpha_composite(frame(sh).resize((CW * 2, FH * 2), Image.NEAREST), (cx * 32 + 16 - CW - X0, (yb + 1) * 32 - FH * 2 - Y0))
    f = f.crop((44, 72, 244, 202)).resize((400, 260), Image.NEAREST)
    if k == 0: strip = Image.new("RGBA", (4 * 404, 260), (0, 0, 0, 255))
    strip.paste(f, (k * 404, 0))
strip.convert("RGB").save("work/capturas/puerta_cristal_posturas.png")
print("puerta de cristal lista")
