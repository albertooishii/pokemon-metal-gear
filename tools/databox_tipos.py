#!/usr/bin/env python3
"""Los tipos en los recuadros del combate (batalla_info.rb): el recuadro del rival se alarga 20 px por debajo de la barra de PS
para que quepa su estado bajo los iconos de tipo (el borde derecho inclinado y las esquinas de abajo bajan enteros), y los iconos
cuadrados de tipo de La Base de Sky ("Type Icons in Battle": Cripxoo y Nuluxe; copia en referencias/anil/).
Salida: work/capturas/databox_tipos.png y, con --install, Graphics/UI/Battle/databox_normal_foe.png y types_ico.png.
Uso: python3 tools/databox_tipos.py [--install]"""
import shutil, sys
from PIL import Image
EXT, SPLIT, EDGE = 20, 240, 253                                # (filas que se anaden; a partir de esta x, el borde derecho)
SRC = "work/backup_sprites/UI_Battle_tipos/databox_normal_foe.png"
ICONS = "referencias/anil/Pokemon Anil v4.14/Graphics/UI/Battle/types_ico.png"
a = Image.open(SRC).convert("RGBA"); W, H = a.size
out = Image.new("RGBA", (W, H + EXT))
out.alpha_composite(a.crop((0, 0, W, 44)), (0, 0))                    # (hasta donde empieza la esquina inclinada)
def body(ry):                                                           # (una fila del cuerpo sin las marcas de las esquinas)
    r = a.crop((0, ry, SPLIT, ry + 1))
    r.paste(a.crop((40, ry, 54, ry + 1)), (14, 0)); r.paste(a.crop((200, ry, 214, ry + 1)), (222, 0))
    return r
SHADOW = (88, 222)                                                      # (la sombra de la barra, en la fila 48: solo bajo ella)
for y in range(44, H + EXT):
    ry = 43 if y < 44 + EXT else y - EXT                                # (derecha: borde recto hasta bajar la inclinacion)
    if 48 <= y < 48 + EXT:                                              # (relleno con las lineas del cuerpo, alternas)
        out.alpha_composite(body(50 if y % 2 == 0 else 49), (0, y))
    else:                                                               # (izquierda: la barra arriba y lo de abajo, bajado)
        ly = y if y < 48 else y - EXT
        out.alpha_composite(a.crop((0, ly, SPLIT, ly + 1)), (0, y))
    if y == 48:                                                         # (la sombra se queda bajo la barra...)
        out.alpha_composite(a.crop((SHADOW[0], 48, SHADOW[1], 49)), (SHADOW[0], y))
    if y == 48 + EXT:                                                   # (...y no baja con las esquinas)
        out.alpha_composite(body(50).crop((SHADOW[0], 0, SHADOW[1], 1)), (SHADOW[0], y))
    if y < 44 + EXT:                                                    # (borde recto: el cuerpo con sus lineas y el canto de la fila 42/43)
        ln = y if y < 48 else (50 if y % 2 == 0 else 49)
        out.alpha_composite(a.crop((228 if y < 48 else 200, ln, (228 if y < 48 else 200) + EDGE - SPLIT, ln + 1)), (SPLIT, y))
        out.alpha_composite(a.crop((EDGE, 42 + (y % 2), W, 43 + (y % 2))), (EDGE, y))
    else:
        out.alpha_composite(a.crop((SPLIT, ry, W, ry + 1)), (SPLIT, y))
        if y < 48 + EXT:                                                # (al empezar la inclinacion, el cuerpo del relleno hasta el canto)
            edge = next(x for x in range(SPLIT, W) if a.getpixel((x, ry))[1] > 60)
            ln = 50 if y % 2 == 0 else 49
            out.alpha_composite(a.crop((200, ln, 200 + edge - SPLIT, ln + 1)), (SPLIT, y))
out.resize((W * 3, (H + EXT) * 3), Image.NEAREST).save("work/capturas/databox_tipos.png")
if "--install" in sys.argv:
    out.save("game/Graphics/UI/Battle/databox_normal_foe.png")
    shutil.copy(ICONS, "game/Graphics/UI/Battle/types_ico.png")
print("recuadro listo")
