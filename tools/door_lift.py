#!/usr/bin/env python3
"""Puertas del ascensor del Hangar (MGS1): dos hojas de acero (dos puertas normales de ancho, alto de Snake) que se abren
cada una hacia su lado y se meten en el muro. Hoja de personaje de 4x4 fotogramas de 64x32 de arte (el evento va en la
casilla derecha de las dos: el hueco ocupa 8..40 del fotograma): fila abajo = cerrada, izquierda/derecha = abriendose,
arriba = abierta (door_enter / move con turn_left, turn_right, turn_up, como door_slide).
Salida: work/blocks/door_lift.png y door_lift_in.png (vista desde dentro, sin la cabina en el hueco). Uso: python3 tools/door_lift.py"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(a, b, f): a, b = hexc(a), hexc(b); return tuple(int(p * (1 - f) + q * f) for p, q in zip(a, b))
FW, FH = 64, 32
HX0, HX1, HY0 = 8, 40, FH - 28                                                  # hueco: 32 de ancho, 28 de alto
MID = (HX0 + HX1) // 2
def frame(off, inside=False):                                                   # inside: vista desde la cabina (sin su interior)
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if not inside:
        for yy in range(HY0, FH):                                              # cabina por dentro (en sombra, suelo con luz)
            d.line((HX0, yy, HX1 - 1, yy), fill=lerp("#161b1f", "#2b3338", (yy - HY0) / 27))
        d.line((HX0, FH - 2, HX1 - 1, FH - 2), fill=hexc("#56626a"))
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
for name, inside in (("door_lift", False), ("door_lift_in", True)):               # door_lift_in: la misma, vista desde dentro (ascensor.rb)
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for row, off in enumerate((0, 6, 11, 16)):                                  # abajo (cerrada), izquierda, derecha, arriba (abierta)
        for col in range(4): sheet.alpha_composite(frame(off, inside), (col * FW, row * FH))
    sheet.resize((FW * 8, FH * 8), Image.NEAREST).save(f"work/blocks/{name}.png")
    print(name + ".png")
