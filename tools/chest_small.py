#!/usr/bin/env python3
"""Cajita verde de municion (la pequena de las salas: hangar_rooms.ammo_boxes, sus colores y su dibujo) que se abre como los maletines
(tools/chest_ammo.py): la tapa se levanta y dentro esta el objeto. Ocupa una casilla. Hoja de personaje de 4x4 fotogramas de 32x32 de arte
(ampliada x2): fila abajo = cerrada, izquierda/derecha = abriendose, arriba = abierta (con lo de dentro). Dos tipos:
  - chest_small_tm: dentro, la Poke Ball dorada de las MT de los mapas (Object ball tm), asomando; las MT del juego van en ellas.
  - chest_small_item: dentro, la Poke Ball normal de los mapas (Object ball): los objetos especiales (el Parche Habilidad...).
  - chest_small_empty: abierta y vacia (cuando ya se cogio).
Uso: PYTHONPATH=tools/pilfix python3 tools/chest_small.py [--install] -> work/blocks/ y work/capturas/cajita_variantes.png"""
import shutil, sys
from PIL import Image, ImageDraw
sys.path.insert(0, "tools")
from chest_ammo import hexc, lerp, OLIVE

FW = FH = 32
X0, X1, Y1 = 9, 23, FH - 1                                                      # la caja: 14 de ancho (la de ammo_boxes)
Y0 = Y1 - 21; TOP = Y0 + 9                                                      # tapa (9) y frente
def map_ball(name):
    """la Poke Ball de los mapas (Object ball / Object ball tm: su primer fotograma, en bloques de 2x2) a pixeles de arte, recortada"""
    im = Image.open(f"game/Graphics/Characters/{name}.png").convert("RGBA").crop((0, 0, 32, 32))
    im = im.resize((16, 16), Image.NEAREST)
    return im.crop(im.getbbox())
BALLS = {"tm": "Object ball tm", "ball": "Object ball"}

def frame(stage, inside=None):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(a, b, c, e, col): d.rectangle((a, b, c - 1, e - 1), fill=col if isinstance(col, tuple) else hexc(col))
    lid = OLIVE
    if stage == 0:
        R(X0, Y0, X1, TOP, lid["top"]); R(X0, Y0, X1, Y0 + 1, lid["lit"]); R(X0 + 1, Y0 + 3, X1 - 1, Y0 + 4, lid["mid"])
        for cx in (X0 + 2, X1 - 5): R(cx, Y0 + 2, cx + 3, Y0 + 6, "#3f442a"); R(cx, Y0 + 2, cx + 3, Y0 + 3, "#a9a77a")   # cierres
    else:
        R(X0, Y0, X1, TOP, "#1d2014"); R(X0 + 1, Y0 + 1, X1 - 1, Y0 + 3, "#14170e")  # por dentro, en sombra
        lh = {1: 3, 2: 6, 3: 8}[stage]                                          # la tapa, levantandose hacia atras (su cara de dentro)
        R(X0, Y0 - lh, X1, Y0 + 1, lid["mid"]); R(X0, Y0 - lh, X1, Y0 - lh + 1, lid["lit"])
        R(X0 + 1, Y0 - lh + 2, X1 - 1, Y0, lid["in"])
        d.rectangle((X0, Y0 - lh, X1 - 1, Y0), outline=hexc("#2a2d1c"))
        if stage == 3 and inside in BALLS:                                      # la Poke Ball de los mapas, asomando: la tapa le queda
            b = map_ball(BALLS[inside]); im.alpha_composite(b, ((X0 + X1 - b.width) // 2, TOP - 7))   #   detras y el frente
            d = ImageDraw.Draw(im)                                                                                  #   le tapa abajo
    for k, yy in enumerate(range(TOP + 2, Y1)): R(X0, yy, X1, yy + 1, lerp("#525936", "#3a3f26", k / max(1, Y1 - TOP - 3)))   # frente
    R(X0, TOP, X1, TOP + 2, "#9aa170")                                          # canto iluminado
    R((X0 + X1) // 2 - 3, TOP + 4, (X0 + X1) // 2 + 3, TOP + 6, "#c9c08a")       # rotulo
    for hx in (X0 - 1, X1 - 1): R(hx, TOP + 3, hx + 2, TOP + 7, "#2a2d1c")       # asas
    d.rectangle((X0, Y0 if stage == 0 else TOP, X1 - 1, Y1 - 1), outline=hexc("#2a2d1c"))
    if stage: d.rectangle((X0, Y0, X1 - 1, TOP), outline=hexc("#2a2d1c"))
    return im

def sheet(inside):
    s = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for row, stage in enumerate((0, 1, 2, 3)):                                  # abajo, izquierda, derecha, arriba
        for col in range(4): s.alpha_composite(frame(stage, inside), (col * FW, row * FH))
    return s.resize((FW * 8, FH * 8), Image.NEAREST)

if __name__ == "__main__":
    out = {"chest_small_tm": "tm", "chest_small_item": "ball", "chest_small_empty": None}
    for name, inside in out.items():
        sheet(inside).save(f"work/blocks/{name}.png")
        if "--install" in sys.argv: shutil.copy(f"work/blocks/{name}.png", f"game/Graphics/Characters/{name}.png")
    # vista previa (x4) sobre el suelo de rejilla de las casetas: cerrada, abriendose y abierta; la MT y las variantes del objeto
    floor = Image.open("work/blocks/caseta_e_preview.png").convert("RGBA").crop((3 * 32, 4 * 32, 4 * 32, 5 * 32)).resize((FW, FH), Image.NEAREST)
    rows = [("MT", "tm"), ("objeto", "ball")]
    pv = Image.new("RGBA", (FW * 4 * 4 + 120, len(rows) * (FH * 4 + 8)), (24, 26, 30, 255)); d = ImageDraw.Draw(pv)
    for r, (label, inside) in enumerate(rows):
        d.text((6, r * (FH * 4 + 8) + 54), label, fill=(230, 230, 230))
        for c, st in enumerate((0, 1, 2, 3)):
            cell = floor.copy(); cell.alpha_composite(frame(st, inside))
            pv.alpha_composite(cell.resize((FW * 4, FH * 4), Image.NEAREST), (120 + c * FW * 4, r * (FH * 4 + 8)))
    pv.save("work/capturas/cajita_variantes.png"); print("-> work/capturas/cajita_variantes.png")
