#!/usr/bin/env python3
"""Las poses de Meryl de la escena de Psycho Mantis (MGS1, cap. 12; docs/mantis.md), elegidas por el autor entre las de Gemini (desde su
fotograma de frente, con sus pixeles recuperados: tools/gemini/grid_sample.py, y ajustadas a la paleta de meryl.png): las armas, cambiadas
por una Poke Ball. Cada una, un charset de una sola pose (los 16 fotogramas iguales):
  meryl_rodillas  : de rodillas con las manos en la cabeza (el dolor del pasillo)                  (1A)
  meryl_ataca     : controlada, los ojos en blanco, tendiendo la Poke Ball hacia Snake              (2A)
  meryl_sien      : controlada, la cabeza gacha y la Poke Ball en la sien (con los ojos blancos)    (3C)
  meryl_marioneta : levantada por Mantis, colgando de hilos como una marioneta                     (4A)
  meryl_desmayada : inconsciente en el suelo                                                        (5A)
                    (sus estrellitas girando: tools/gemini/to_down.py --estrellas)
  meryl_herida    : la misma, herida por Sniper Wolf en el Pasillo subterraneo (sin estrellitas)
Fuentes en work/backup_sprites/meryl_mantis/ (las aprobadas). Uso: python3 tools/meryl_mantis.py [--install]"""
import sys
from PIL import Image
SRC = "work/backup_sprites/meryl_mantis/"
OUT = "game/Graphics/Characters/" if "--install" in sys.argv else "work/capturas/"
for name, src in (("rodillas",) * 2, ("ataca",) * 2, ("sien",) * 2, ("marioneta",) * 2, ("desmayada",) * 2, ("herida", "desmayada")):
    f = Image.open(f"{SRC}{src}.png").convert("RGBA")                            # (32x32 de arte)
    sheet = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    for i in range(16): sheet.alpha_composite(f, ((i % 4) * 32, (i // 4) * 32))
    sheet.resize((256, 256), Image.NEAREST).save(f"{OUT}meryl_{name}.png"); print("meryl_" + name)
