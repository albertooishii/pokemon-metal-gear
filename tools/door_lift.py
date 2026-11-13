#!/usr/bin/env python3
"""Puertas del ascensor del Hangar (MGS1): dos hojas de acero (dos puertas normales de ancho, alto de Snake) que se abren
cada una hacia su lado y se meten en el muro. Hoja de personaje de 4x4 fotogramas de 64x32 de arte (el evento va en la
casilla derecha de las dos: el hueco ocupa 8..40 del fotograma): fila abajo = cerrada, izquierda/derecha = abriendose,
arriba = abierta (door_enter / move con turn_left, turn_right, turn_up, como door_slide).
La de la Torre B (MGS1: el montacargas), de reja: cada hoja con su marco de acero, malla en rombo, una diagonal arriba, un larguero a media
altura y un barrote abajo (door_lift_malla).
Salida: work/blocks/door_lift.png, door_lift_malla.png y sus _in (vista desde dentro, sin la cabina en el hueco). Uso: python3 tools/door_lift.py"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(a, b, f): a, b = hexc(a), hexc(b); return tuple(int(p * (1 - f) + q * f) for p, q in zip(a, b))
FW, FH = 64, 32
HX0, HX1, HY0 = 8, 40, FH - 28                                                  # hueco: 32 de ancho, 28 de alto
MID = (HX0 + HX1) // 2
def mesh_leaf(w=MID - HX0, h=FH - HY0):                                         # una hoja de reja (la izquierda; la derecha, su reflejo)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = im.load(); rail = 11
    lite, mid, dark, deep = hexc("#b4bfc6"), hexc("#8a959c"), hexc("#5c676e"), hexc("#3a434a")
    for y in range(h):                                                          # la malla en rombo (entre sus hilos se ve lo de detras)
        for x in range(w):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0: P[x, y] = hexc("#76828b")
    d.line([(1, 1), (w - 2, rail)], fill=dark, width=3); d.line([(1, 1), (w - 2, rail)], fill=lite)   # la diagonal, de la esquina de fuera al larguero
    d.rectangle((1, rail, w - 2, rail + 1), fill=mid); d.line((1, rail, w - 2, rail), fill=lite); d.line((1, rail + 2, w - 2, rail + 2), fill=deep)   # el larguero
    d.rectangle((w // 2 - 1, rail + 2, w // 2, h - 3), fill=mid); d.line((w // 2 - 1, rail + 2, w // 2 - 1, h - 3), fill=lite)   # el barrote de abajo
    d.rectangle((0, 0, w - 1, 1), fill=lite); d.line((0, 2, w - 1, 2), fill=mid)                   # el marco: arriba, con luz;
    d.rectangle((0, 0, 1, h - 1), fill=mid); d.line((0, 0, 0, h - 1), fill=lite)                   #   el lado de fuera,
    d.rectangle((w - 2, 0, w - 1, h - 1), fill=mid); d.line((w - 1, 0, w - 1, h - 1), fill=deep)   #   el de dentro (la junta)
    d.rectangle((0, h - 2, w - 1, h - 1), fill=dark); d.line((0, h - 1, w - 1, h - 1), fill=deep)   #   y abajo, en sombra
    return im
def frame(off, inside=False, mesh=False):                                       # inside: vista desde la cabina (sin su interior); mesh: de reja
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if not inside:
        for yy in range(HY0, FH):                                              # cabina por dentro (en sombra, suelo con luz); tras la reja, lo
            d.line((HX0, yy, HX1 - 1, yy), fill=lerp("#161b1f", "#22292e" if mesh else "#2b3338", (yy - HY0) / 27))   #   oscuro del hueco (la
        if not mesh: d.line((HX0, FH - 2, HX1 - 1, FH - 2), fill=hexc("#56626a"))   #   cabina de la Torre B esta abajo)
    if mesh:                                                                   # (las de reja: cada una se mete en el muro hacia su lado)
        L = mesh_leaf()
        for img, x in ((L, HX0 - off), (L.transpose(Image.FLIP_LEFT_RIGHT), MID + off)):
            crop = img.crop((max(0, HX0 - x), 0, min(img.width, HX1 - x), img.height))
            if crop.width > 0: im.alpha_composite(crop, (max(x, HX0), HY0))
        return im
    for side in (-1, 1):                                                       # hoja izquierda se va a la izquierda; derecha, a la derecha
        a, b = (HX0 - off, MID - off) if side < 0 else (MID + off, HX1 + off)   # cerradas se juntan sin hueco
        lo, hi = max(a, HX0), min(b, HX1)
        if hi <= lo: continue
        for yy in range(HY0, FH): d.line((lo, yy, hi - 1, yy), fill=lerp("#8a959c", "#5c676e", (yy - HY0) / 27))
        d.line((lo, HY0, hi - 1, HY0), fill=hexc("#a9b4ba"))
        for yy in (HY0 + 6, HY0 + 17):
            if hi - lo > 4: d.line((max(lo, a + 2), yy, min(hi, b - 2) - 1, yy), fill=hexc("#4e5a62"))
        if side < 0 and lo <= b - 1 < hi: d.line((b - 1, HY0, b - 1, FH - 1), fill=hexc("#4a555c"))   # junta fina entre las hojas
    return im
for name, inside, mesh in (("door_lift", False, False), ("door_lift_in", True, False), ("door_lift_malla", False, True), ("door_lift_malla_in", True, True)):
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))                  # (_in: la misma, vista desde dentro: ascensor.rb)
    for row, off in enumerate((0, 6, 11, 16)):                                  # abajo (cerrada), izquierda, derecha, arriba (abierta)
        for col in range(4): sheet.alpha_composite(frame(off, inside, mesh), (col * FW, row * FH))
    sheet.resize((FW * 8, FH * 8), Image.NEAREST).save(f"work/blocks/{name}.png")
    print(name + ".png")
