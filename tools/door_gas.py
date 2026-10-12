#!/usr/bin/env python3
"""Puerta del gas del almacen B2 (de la camara estanca del ascensor al pasillo electrificado): dos hojas de cristal verdoso, como las de las
oficinas (door_glass.py) pero de 16x28 de arte, para el hueco de dos casillas del muro de acero. Al abrirse, cada hoja corre hacia su lado
y se queda visible sobre el muro. Charset 4x4 de fotogramas de 64x32 de arte (x2); filas = cerrada, abriendo, abriendo, abierta (OPEN_LEAF).
Salida: work/blocks/door_gas.png, la animacion work/capturas/puerta_gas.gif y las posturas work/capturas/puerta_gas_posturas.png;
con --install, a Graphics/Characters (solo con el visto bueno del autor).
Uso: python3 tools/door_gas.py [--install]"""
import sys
from PIL import Image, ImageDraw
CW, FH, LW, LH, TOP = 80, 32, 16, 28, 2                                         # (8 px de margen a la izquierda: el evento va en la casilla izquierda del hueco y la puerta, centrada entre las dos)
MID = CW // 2 + 8
SHIFTS = (0, 5, 11, 16)
def hexa(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)

def leaf(mirror):                                                                # una hoja de cristal verdoso con su marco de aluminio
    im = Image.new("RGBA", (LW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); T = TOP
    def R(x0, y0, x1, y1, c): d.rectangle((x0, T + y0, x1 - 1, T + y1 - 1), fill=c)
    for y in range(LH):                                                          # el cristal: verde claro, algo mas oscuro abajo, transparente
        f = y / (LH - 1); R(2, y, LW - 2, y + 1, (int(150 - 40 * f), int(206 - 34 * f), int(160 - 30 * f), int(96 + 40 * f)))
    R(2, 15, LW - 2, 19, (206, 236, 212, 112)); R(2, 15, LW - 2, 16, (232, 250, 236, 140)); R(2, 18, LW - 2, 19, (140, 186, 150, 110))   # franja esmerilada
    for k in (0, 1):                                                             # reflejos en diagonal
        x0 = 10 - k if not mirror else 5 + k
        d.line((x0, T + 4, x0 - 5, T + 11), fill=(228, 248, 234, 200 - 70 * k)); d.line((x0 + 1, T + 20, x0 - 3, T + 25), fill=(228, 248, 234, 170 - 60 * k))
    for k, c in enumerate((hexa("#b9c4ca"), hexa("#7f8c94"))):                    # marco: aluminio claro fuera y un filo mas oscuro dentro
        d.rectangle((k, T + k, LW - 1 - k, T + LH - 1 - k), outline=c)
    x = LW - 3 if not mirror else 1                                              # tirador, en el canto de en medio
    R(x, 10, x + 2, 18, hexa("#8d969b")); R(x, 10, x + 1, 18, hexa("#d2d7da"))
    return im

def frame(shift):
    fr = Image.new("RGBA", (CW, FH), (0, 0, 0, 0)); xl, xr = MID - LW - shift, MID + shift
    sh = Image.new("RGBA", (CW, FH), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)      # sombra suave de las hojas sobre el muro, abajo a la derecha
    for x in (xl, xr):
        if shift: sd.rectangle((x + 1, TOP + 2, x + LW, TOP + LH + 1), fill=(8, 12, 22, 70))
    fr.alpha_composite(sh); fr.alpha_composite(leaf(False), (xl, 0)); fr.alpha_composite(leaf(True), (xr, 0))
    return fr

sheet = Image.new("RGBA", (CW * 4, FH * 4), (0, 0, 0, 0))
for row, s_ in enumerate(SHIFTS):
    for col in range(4): sheet.alpha_composite(frame(s_), (col * CW, row * FH))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
sheet.save("work/blocks/door_gas.png")
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/door_gas.png")

# muestra sobre el mapa: el hueco de la puerta del gas (x 29-30, pie 16), con la camara estanca arriba y el pasillo abajo
base = Image.open("work/blocks/almacen_b2_preview.png").convert("RGBA")
BOX = (25 * 32, 11 * 32, 35 * 32, 20 * 32)
def shot(s_):
    bg = base.crop(BOX); bg.alpha_composite(frame(s_).resize((CW * 2, FH * 2), Image.NEAREST), (29 * 32 + 16 - CW - BOX[0], 15 * 32 - BOX[1]))
    return bg
seq = (0, 0, 5, 11, 16, 16, 16, 16, 11, 5, 0)
frames = [shot(s_).resize((640, 576), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for s_ in seq]
frames[0].save("work/capturas/puerta_gas.gif", save_all=True, append_images=frames[1:], loop=0, disposal=2, duration=[700, 700, 90, 90, 90, 900, 90, 90, 90, 90, 90])
strip = Image.new("RGB", (4 * 324, 290), (0, 0, 0))
for k, s_ in enumerate(SHIFTS): strip.paste(shot(s_).convert("RGB"), (k * 324, 0))
strip.save("work/capturas/puerta_gas_posturas.png")
print("puerta del gas lista")
