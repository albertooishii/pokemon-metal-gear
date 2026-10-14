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
CW, FH, LW, LH, TOP = 54, 30, 16, 22, 6                                          # hoja de 16x22: cabe justo en el hueco del muro bajo (2 filas), bajo su carril
SHIFTS = (0, 5, 11, 17)
def hexa(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)

GLYPHS = {"1": ("010", "110", "010", "010", "111"), "3": ("110", "001", "010", "001", "110"), "4": ("101", "101", "111", "001", "001"), "6": ("011", "100", "110", "101", "010"), "5": ("111", "100", "110", "001", "110")}
def leaf(lv, mirror):                                                            # lv: el nivel de la tarjeta, grabado en una placa de acero inoxidable
    im = Image.new("RGBA", (LW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)       #   sobre el cristal (mirror: visto desde dentro, el numero sale al reves)
    T = TOP
    def R(x0, y0, x1, y1, c): d.rectangle((x0, T + y0, x1 - 1, T + y1 - 1), fill=c)
    for y in range(LH):                                                          # el cristal: verde azulado claro, algo mas oscuro abajo
        f = y / (LH - 1); R(2, y, LW - 2, y + 1, (int(168 - 44 * f), int(214 - 36 * f), int(212 - 34 * f), int(96 + 36 * f)))
    R(2, 12, LW - 2, 16, (214, 238, 236, 112)); R(2, 12, LW - 2, 13, (236, 250, 248, 140)); R(2, 15, LW - 2, 16, (150, 190, 190, 110))   # franja esmerilada
    d.line((11, T + 14, 5, T + 19), fill=(255, 255, 255, 110)); d.line((12, T + 14, 6, T + 19), fill=(255, 255, 255, 55))                  # reflejos
    for k, c in enumerate((hexa("#b9c4ca"), hexa("#7f8c94"))):                    # marco igual por los cuatro lados: aluminio claro fuera y un filo mas oscuro dentro
        d.rectangle((k, T + k, LW - 1 - k, T + LH - 1 - k), outline=c)
    px0, py0 = (LW - 9) // 2, 3                                                  # placa de acero inoxidable de 9x9: cepillada, con filo y canto de luz
    for y in range(9):
        for x in range(9): im.putpixel((px0 + x, T + py0 + y), hexa("#d2d7da") if (y + (x // 3)) % 2 == 0 else hexa("#c3c9cd"))
    R(px0, py0, px0 + 9, py0 + 1, hexa("#eef1f2")); R(px0, py0 + 8, px0 + 9, py0 + 9, hexa("#8d969b")); R(px0 + 8, py0, px0 + 9, py0 + 9, hexa("#8d969b"))
    d.rectangle((px0 - 1, T + py0 - 1, px0 + 9, T + py0 + 9), outline=hexa("#5f686d"))
    for r_, row in enumerate(GLYPHS[str(lv)]):                                   # el nivel, grabado en oscuro
        row = row[::-1] if mirror else row
        for c_, bit in enumerate(row):
            if bit == "1": im.putpixel((px0 + 3 + c_, T + py0 + 2 + r_), hexa("#3a4147"))
    return im

def frame(shift, into=False, lv=4, mirror=False):                               # into: la hoja se mete en el muro (queda oculta al abrir)
    fr = Image.new("RGBA", (CW, FH), (0, 0, 0, 0)); x = (CW - LW) // 2 - shift
    if not into:                                                                 # la hoja, delante del muro, le echa una sombra suave abajo y a la derecha
        sh = Image.new("RGBA", (CW, FH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((x + 1, TOP + 2, x + LW, TOP + LH + 1), fill=(8, 12, 22, 70)); fr.alpha_composite(sh)
    fr.alpha_composite(leaf(lv, mirror), (x, 0))
    if into and shift:
        h0 = (CW - LW) // 2 + 1                                                  # (el hueco: lo que pasa de su canto izquierdo ya esta dentro del muro)
        fr.paste((0, 0, 0, 0), (0, 0, h0, FH))
    return fr
# las de las salas con la puerta abajo (se ven desde el pasillo: el numero, derecho; la hoja abierta, sobre el muro): niveles 1 y 4; las de las
# salas con la puerta arriba (se ven desde dentro: el numero, al reves; la hoja se mete en el muro): niveles 3, 4, 5 (el B1) y 6
VARIANTS = [(f"door_glass_{lv}", False, lv, False) for lv in (1, 3, 4)] + [(f"door_glass_in_{lv}", True, lv, True) for lv in (3, 4, 5, 6)]
for name, into, lv, mir in VARIANTS:
    sheet = Image.new("RGBA", (CW * 4, FH * 4), (0, 0, 0, 0))
    for row, sh in enumerate(SHIFTS):
        for col in range(4): sheet.alpha_composite(frame(sh, into, lv, mir), (col * CW, row * FH))
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    sheet.save(f"work/blocks/{name}.png")
    if "--install" in sys.argv: sheet.save(f"game/Graphics/Characters/{name}.png")

# animacion de muestra sobre el muro del B2: arriba, la de una sala cuya puerta esta abajo (la hoja abierta se ve sobre el muro, a la
# izquierda); abajo, la de una cuya puerta esta arriba (x 22, pie 27: la hoja se mete en el muro y no se ve)
base = Image.open("work/blocks/almacen_b2_preview.png").convert("RGBA")
def shot(cx, yb, sh, into, box):
    bg = base.crop(box); bg.alpha_composite(frame(sh, into, 4, into).resize((CW * 2, FH * 2), Image.NEAREST), (cx * 32 + 16 - CW - box[0], (yb + 1) * 32 - FH * 2 - box[1]))
    return bg
A_BOX, B_BOX = (18 * 32 + 44, 22 * 32 - 40, 18 * 32 + 244, 22 * 32 + 90), (18 * 32 + 44, 26 * 32 - 40, 18 * 32 + 244, 26 * 32 + 90)
seq = (0, 0, 5, 11, 17, 17, 17, 17, 11, 5, 0)
frames = []
for sh in seq:
    a, b = shot(22, 23, sh, False, A_BOX), shot(22, 27, sh, True, B_BOX)
    f = Image.new("RGBA", (a.width, a.height * 2 + 6), (0, 0, 0, 255)); f.paste(a, (0, 0)); f.paste(b, (0, a.height + 6))
    frames.append(f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
frames[0].save("work/capturas/puerta_cristal.gif", save_all=True, append_images=frames[1:], loop=0, disposal=2, duration=[700, 700, 90, 90, 90, 90, 90, 900, 90, 90, 90])
strip = Image.new("RGB", (4 * 404, 2 * 266), (0, 0, 0))                          # las cuatro posturas de cada una, una al lado de otra
for k, sh in enumerate(SHIFTS):
    strip.paste(shot(22, 23, sh, False, A_BOX).convert("RGB").resize((400, 260), Image.NEAREST), (k * 404, 0))
    strip.paste(shot(22, 27, sh, True, B_BOX).convert("RGB").resize((400, 260), Image.NEAREST), (k * 404, 266))
strip.save("work/capturas/puerta_cristal_posturas.png")
nums = Image.new("RGBA", (len(VARIANTS) * 120, 190), (70, 84, 92, 255))                      # las cinco, cerradas, ampliadas: 1 y 4 (derechas) y 3, 4 y 6 (al reves)
for k, (name, into, lv, mir) in enumerate(VARIANTS): nums.alpha_composite(frame(0, into, lv, mir).crop((18, 0, 36, 30)).resize((108, 180), Image.NEAREST), (k * 120 + 6, 5))
nums.convert("RGB").save("work/capturas/puerta_cristal_numeros.png")
print("puerta de cristal lista")
