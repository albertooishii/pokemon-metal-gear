#!/usr/bin/env python3
"""Psycho Mantis tirado en el suelo (el final de su combate): su sprite de mapa de frente, girado 90 grados (la cabeza a la derecha,
hacia Meryl, que queda a su lado), apoyado en el suelo de la vineta; los 16 fotogramas iguales.
Salida: work/capturas/mantis_tirado.png y, con --install, game/Graphics/Characters/mantis_tirado.png. Uso: python3 tools/mantis_tirado.py [--install]"""
import sys
from PIL import Image
src = Image.open("game/Graphics/Characters/mantis.png").convert("RGBA")
fw, fh = src.width // 4, src.height // 4
fig = src.crop((0, 0, fw, fh)); fig = fig.crop(fig.getbbox()).rotate(-90, expand=True)   # (de frente, girado: cabeza a la derecha, hacia Meryl)
frame = Image.new("RGBA", (fw, fh)); frame.alpha_composite(fig, ((fw - fig.width) // 2 // 2 * 2, fh - fig.height - 6))   # (en el suelo; en pares: escala x2)
sheet = Image.new("RGBA", (fw * 4, fh * 4))
for c in range(4):
    for r in range(4): sheet.alpha_composite(frame, (c * fw, r * fh))
prev = Image.new("RGBA", (fw * 3, fh * 3), (84, 96, 92, 255)); prev.alpha_composite(frame.resize((fw * 3, fh * 3), Image.NEAREST)); prev.save("work/capturas/mantis_tirado.png")
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/mantis_tirado.png")
print("mantis tirado listo")
