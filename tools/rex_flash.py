#!/usr/bin/env python3
"""Los recuerdos de Metal Gear REX (MGS1: el Jefe DARPA, Baker y Otacon hablando de el): REX en la base subterranea de mantenimiento,
recortado de los mapas de sus tres pisos (sus vistas previas, de tools/blocks/base_blocks.py), centrado en el. Cada escena, un piso
(el autor): el Jefe DARPA, el de abajo (sus pies, en la plataforma); Baker, el del medio; Otacon, el de arriba y luego el del medio.
El tono (sepia lavado y, al final, verdoso) lo pone el plugin (flashback.rb) con Tone, no va en la imagen.
Salida: work/capturas/flash_rex_<piso>.png (y game/Graphics/Pictures con --install). Uso: python3 tools/rex_flash.py [--install]
(despues de tools/blocks/base_blocks.py)"""
import sys
from PIL import Image

W, H, CX = 640, 480, 22 * 32                                                     # (el recuerdo, como antes; REX, en la columna 22)
PISOS = {"bajo": "base", "medio": "base_medio", "arriba": "base_arriba"}
for piso, mapa in PISOS.items():
    im = Image.open(f"work/blocks/{mapa}_preview.png").convert("RGB").crop((CX - W // 2, 0, CX + W // 2, H))
    im.save(f"work/capturas/flash_rex_{piso}.png")
    if "--install" in sys.argv: im.save(f"game/Graphics/Pictures/flash_rex_{piso}.png")
