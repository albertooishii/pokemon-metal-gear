#!/usr/bin/env python3
"""Puerta corredera de una salida lateral (Floor.side_exit: la puerta 6 de la sala de tortura, por la que se va Wolf, su reflejo en el
B1 y la del aseo), en el hueco de la pared, vista desde arriba: la hoja de acero (de las correderas de los almacenes) de dos casillas
que sube y se mete en el muro (en la mitad de fuera del hueco), y su panel en el muro de encima (como el de la puerta doble del ala),
con la pantallita roja cerrada y verde abierta, justo debajo de la placa del nivel (Room.plaque) y centrado con ella. Fotograma de 1x4
casillas (el panel, en las de arriba): fila abajo =
cerrada, izquierda/derecha = abriendose, arriba = abierta (OPEN_LEAF /
CLOSE_LEAF, evlib.rb). Salida: work/blocks/door_side.png y door_side_l.png, su reflejo para el muro izquierdo (las copian
tools/tortura.rb y tools/b1.rb). Uso: python3 tools/door_side.py"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
A = 16; FW, FH = A, 4 * A                                                       # fotograma en pixeles de arte
def frame(h, on):                                                               # h: lo que queda de hoja a la vista
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
    PY = A - 4                                                                  # panel, bajo la placa (la de la casilla de arriba: Y + 1..Y + 10),
    R(4, PY, 12, PY + 12, "#26323e"); R(5, PY + 2, 11, PY + 5, "#6fd0c4" if on else "#c25a4c")   #   de su mismo centro (tambien en el
    R(5, PY + 7, 11, PY + 8, "#4f5b63")                                                          #   reflejo)
    if h:                                                                       # la hoja, en la mitad de fuera del hueco (en la de dentro,
        Y = 2 * A                                                               #   el umbral y medio felpudo): cantos con luz y en sombra
        R(8, Y, A, Y + h, "#5d6b79"); R(8, Y, 10, Y + h, "#8794a1"); R(A - 1, Y, A, Y + h, "#3a454f")
        R(8, Y + h - 1, A, Y + h, "#2f3740")
    return im
sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
for row, h in enumerate((2 * A, 21, 10, 0)):                                    # abajo, izquierda, derecha, arriba
    for col in range(4): sheet.alpha_composite(frame(h, row == 3), (col * FW, row * FH))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST); sheet.save("work/blocks/door_side.png")
sheet.transpose(Image.FLIP_LEFT_RIGHT).save("work/blocks/door_side_l.png")      # la del muro izquierdo (la puerta 6 del B1), su reflejo
print("door_side.png, door_side_l.png")

# la puerta helada (la de la pasarela entre las torres, en el piso 3 de la Torre A: MGS1, "esa puerta a veces se hiela"): cerrada y
# cubierta de hielo, en tres versiones (python3 tools/door_side.py --helada [A|B|C]: work/capturas/puerta_helada.png y, con la letra,
# work/blocks/door_side_ice.png): A, escarcha a parches y carambanos colgando del dintel; B, una capa de hielo entera con grietas;
# C, solo escarcha por los cantos y carambanos pequenos. La elegida, la A (con el acero apenas teñido de hielo)
import random, sys
ICE = [hexc(c) for c in ("#e6f0f7", "#c4dcec", "#9ec3dc", "#7aa6c4")]           # de claro a oscuro (sin blanco puro)
def frozen(v):
    im = frame(2 * A, False); d = ImageDraw.Draw(im); r = random.Random(7)
    def P(x, y, c): im.putpixel((x, y), c)
    X0, X1, Y0, Y1 = 8, A, 2 * A, 4 * A                                          # la hoja (la mitad de fuera del hueco)
    if v == "B":                                                                 # una capa de hielo entera, con brillo y grietas
        for y in range(Y0, Y1):
            for x in range(X0, X1): P(x, y, ICE[1] if (x + y) % 7 else ICE[0])
        d.line((X0 + 1, Y0 + 2, X1 - 1, Y0 + 10), fill=ICE[0]); d.line((X0, Y1 - 3, X1, Y1 - 3), fill=ICE[2])
        for x0, y0 in ((10, 40), (13, 52)): d.line((x0, y0, x0 + 3, y0 + 5), fill=ICE[3]); d.line((x0 + 3, y0 + 5, x0 + 1, y0 + 9), fill=ICE[3])
    else:
        if v == "A":                                                             # el acero de la hoja, con un tono helado (apenas)
            for y in range(Y0, Y1):
                for x in range(X0, X1):
                    c = im.getpixel((x, y))
                    if c[3]: P(x, y, tuple(int(a * 0.72 + b * 0.28) for a, b in zip(c[:3], ICE[1])) + (255,))
        n = 26 if v == "A" else 0
        for _ in range(n):                                                       # escarcha a parches por la hoja
            x, y = r.randrange(X0, X1 - 1), r.randrange(Y0, Y1 - 1)
            P(x, y, ICE[0]); P(x + 1, y, ICE[1]); P(x, y + 1, ICE[2])
        for y in range(Y0, Y1):                                                  # y por los cantos
            if r.random() < (0.9 if v == "C" else 0.6): P(X0, y, ICE[1]); P(X0 + 1, y, ICE[2])
            if r.random() < 0.5: P(X1 - 1, y, ICE[2])
        for x in range(X0, X1):
            P(x, Y1 - 1, ICE[1]); P(x, Y1 - 2, ICE[2] if r.random() < 0.7 else im.getpixel((x, Y1 - 2)))
    for x in range(X0, X1, 2):                                                   # carambanos colgando del dintel
        L = r.randrange(2, 7 if v != "C" else 4)
        for k in range(L): P(x, Y0 + k, ICE[0] if k == 0 else ICE[1] if k < L - 1 else ICE[2])
    d.rectangle((X0, Y0 - 2, X1 - 1, Y0 - 1), fill=ICE[0])                       # (la nieve del dintel)
    PY = A - 4; d.rectangle((5, PY + 2, 10, PY + 4), fill=hexc("#3a4652"))       # el panel, apagado (helado)
    for x, y in ((4, PY), (5, PY), (11, PY), (11, PY + 1)): P(x, y, ICE[1])
    return im

if "--helada" in sys.argv:
    from PIL import ImageFont
    vs = {v: frozen(v) for v in "ABC"}
    pick = sys.argv[sys.argv.index("--helada") + 1] if len(sys.argv) > sys.argv.index("--helada") + 1 else None
    if pick:
        sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
        for row in range(4):
            for col in range(4): sheet.alpha_composite(vs[pick], (col * FW, row * FH))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("work/blocks/door_side_ice.png"); print("door_side_ice.png:", pick)
    # muestra: en su sitio del piso 3 (la vista previa del mapa de los pisos), a x2 y de cerca
    pv = Image.open("work/blocks/torrea_pisos_preview.png").convert("RGBA"); ix, iy = 66, 10
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    out = Image.new("RGB", (3 * 400 + 40, 620), (22, 26, 30)); od = ImageDraw.Draw(out)
    for i, v in enumerate("ABC"):
        m = pv.crop(((ix - 3) * 32, (iy - 3) * 32, (ix + 1) * 32, (iy + 3) * 32)).copy()
        fr = vs[v].resize((FW * 2, FH * 2), Image.NEAREST); m.alpha_composite(fr, (3 * 32, 1 * 32))
        m = m.resize((m.width * 3, m.height * 3), Image.NEAREST)
        out.paste(m.convert("RGB"), (20 + i * 400, 40)); od.text((20 + i * 400, 12), v, fill=(255, 230, 120), font=f)
    out.save("work/capturas/puerta_helada.png"); print("work/capturas/puerta_helada.png")
