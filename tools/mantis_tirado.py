#!/usr/bin/env python3
"""Psycho Mantis tirado en el suelo (el final de su combate): su sprite de mapa de frente, girado 90 grados (la cabeza a la derecha,
hacia Meryl, que queda a su lado), apoyado en el suelo de la vineta; los 16 fotogramas iguales. Dos versiones: con la mascara
(mantis_tirado) y sin ella (mantis_tirado_cara: Snake se la quita), con la cabeza sin mascara de Gemini aprobada tal cual
(work/backup_sprites/mantis_cabeza_sin_mascara.png) sobre su mismo cuerpo, centrada y a la altura de la de la mascara; el cuerpo, en el mismo sitio en las dos.
Salida: work/capturas/mantis_tirado.png y, con --install, game/Graphics/Characters/. Uso: python3 tools/mantis_tirado.py [--install]"""
import sys
from PIL import Image

NECK = 10                                                                     # (la cabeza con mascara, filas < NECK)
src = Image.open("game/Graphics/Characters/mantis.png").convert("RGBA")
front = src.crop((0, 0, src.width // 4, src.height // 4)).resize((32, 32), Image.NEAREST)   # (a pixeles de arte)
head = Image.open("work/backup_sprites/mantis_cabeza_sin_mascara.png").convert("RGBA")

masked = front
bare = Image.new("RGBA", (32, 32)); bare.alpha_composite(front.crop((0, NECK, 32, 32)), (0, NECK))
fb, hb = front.getbbox(), head.getbbox()
bare.alpha_composite(head, ((fb[0] + fb[2]) // 2 - (hb[0] + hb[2]) // 2, fb[1] - hb[1]))   # (centrada, a la altura de la de la mascara)

def lying(f, dx, dy):
    r = f.rotate(-90)                                                          # (cabeza a la derecha, hacia Meryl)
    fr = Image.new("RGBA", (32, 32)); fr.alpha_composite(r, (dx, dy)); return fr
b = masked.rotate(-90).getbbox(); dy = 32 - 3 - b[3]                           # (los dos, con el cuerpo en el mismo sitio)
prev = Image.new("RGBA", (4 * 104, 96), (84, 96, 92, 255))
for k, (name, f) in enumerate((("mantis_tirado", masked), ("mantis_tirado_cara", bare))):
    frame = lying(f, 0, dy)
    sheet = Image.new("RGBA", (32 * 4, 32 * 4))
    for c in range(4):
        for r in range(4): sheet.alpha_composite(frame, (c * 32, r * 32))
    prev.alpha_composite(f.resize((96, 96), Image.NEAREST), (k * 104, 0)); prev.alpha_composite(frame.resize((96, 96), Image.NEAREST), ((k + 2) * 104, 0))
    if "--install" in sys.argv: sheet.resize((256, 256), Image.NEAREST).save(f"game/Graphics/Characters/{name}.png")
prev.save("work/capturas/mantis_tirado.png")
print("mantis tirado listo")
