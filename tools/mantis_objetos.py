#!/usr/bin/env python3
"""Los objetos que lanza Psycho Mantis en su minijuego (mantis.rb), recortados de la propia Sala del Comandante (tools/blocks/comandante_blocks.py,
su vista previa) y de la hoja de B/N: un charset de 4x4 con un objeto por fila (abajo: la silla del escritorio; izquierda: la lampara de mesa;
derecha: un retrato de la pared; arriba: unos libros), sin animacion. Uso: python3 tools/mantis_objetos.py [--install] (despues de
comandante_blocks.py)"""
import sys
from PIL import Image
OUT = "game/Graphics/Characters/" if "--install" in sys.argv else "work/capturas/"
A, OY = 16, 7
prev = Image.open("work/blocks/comandante_preview.png").convert("RGBA"); prev = prev.resize((prev.width // 2, prev.height // 2), Image.NEAREST)
ts = Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA")
def bw(x0, y0, x1, y1): c = ts.crop((x0, y0, x1, y1)); return c.resize((c.width // 2, c.height // 2), Image.NEAREST)
def cut(img):                                                                   # (lo que no es fondo: sin el suelo de la vista previa)
    return img.crop(img.getbbox())
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from hangar_rooms import Room
from fr_muebles import office_chair
r = Room(2, 3); office_chair(r, 0, 1, facing=2); chair = cut(r.obj.crop((0, 0, 16, 32)))   # (la silla del escritorio, de cara)
lamp = cut(bw(100, 16036, 122, 16074))
portrait = prev.crop((7 * A + 5, OY * A + 5, 7 * A + 25, OY * A + 29))
books = Image.new("RGBA", (16, 14)); strip = bw(104, 19532, 184, 19552)
books.alpha_composite(strip.crop((0, 0, 14, 10)), (1, 4)); books.alpha_composite(bw(104, 19628, 184, 19648).crop((20, 2, 34, 10)), (2, 0))
objs = [chair, lamp, portrait, books]
sheet = Image.new("RGBA", (128, 128))
for row, o in enumerate(objs):
    for col in range(4): sheet.alpha_composite(o, (col * 32 + (32 - o.width) // 2, row * 32 + 32 - o.height - 2))
sheet.resize((256, 256), Image.NEAREST).save(OUT + "mantis_objetos.png"); print(OUT + "mantis_objetos.png")
