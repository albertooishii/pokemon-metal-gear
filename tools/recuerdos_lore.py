#!/usr/bin/env python3
"""Los recuerdos de la conversacion de Liquid sobre REX (MGS1, cap. 25, con nuestro lore: tools/hangar_rex.rb, Escena 2), recortados de
nuestros mapas como los de REX (tools/rex_flash.py): el bosque de los lagos donde atraparon a Mew en 1968 (mapa 129), la sala de los tanques
de los clones fallidos, los Ditto, y la de contencion, con el tanque de Mew y el de Mewtwo, roto (mapa 123). El tono (sepia, el verdoso) lo
pone el plugin (flashback.rb). Salida: work/capturas/flash_lore_<nombre>.png (y game/Graphics/Pictures con --install).
Uso: python3 tools/recuerdos_lore.py [--install] (despues de tools/blocks/bosque_mew_blocks.py y lab_secreto_blocks.py)"""
import sys
from PIL import Image

W, H = 640, 480                                                                  # (como los demas recuerdos)
RECORTES = {"bosque": ("bosque_mew", 480, 352), "ditto": ("lab_secreto", 512, 745), "mewtwo": ("lab_secreto", 512, 400)}   # (el centro, en px)
for name, (mapa, cx, cy) in RECORTES.items():
    im = Image.open(f"work/blocks/{mapa}_preview.png").convert("RGB")
    x0, y0 = min(max(cx - W // 2, 0), im.width - W), min(max(cy - H // 2, 0), im.height - H)
    im = im.crop((x0, y0, x0 + W, y0 + H))
    im.save(f"work/capturas/flash_lore_{name}.png")
    if "--install" in sys.argv: im.save(f"game/Graphics/Pictures/flash_lore_{name}.png")
