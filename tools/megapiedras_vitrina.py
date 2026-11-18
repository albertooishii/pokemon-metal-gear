#!/usr/bin/env python3
"""Las megapiedras de las vitrinas del laboratorio secreto (la sala del fondo, la que se abre con Mewtwo): los iconos del juego de la
Mewtwonita X y la Y (Graphics/Items, cada una de su color), tal cual, como charset de un solo dibujo para su evento (sobre la peana).
Uso: python3 tools/megapiedras_vitrina.py -> game/Graphics/Characters/megapiedra_X.png y megapiedra_Y.png"""
from PIL import Image
for k in ("X", "Y"):
    icon = Image.open(f"game/Graphics/Items/MEWTWONITE{k}.png").convert("RGBA")
    sheet = Image.new("RGBA", (icon.width * 4, icon.height * 4), (0, 0, 0, 0))
    for i in range(16): sheet.alpha_composite(icon, ((i % 4) * icon.width, (i // 4) * icon.height))
    sheet.save(f"game/Graphics/Characters/megapiedra_{k}.png"); print("->", k, sheet.size)
