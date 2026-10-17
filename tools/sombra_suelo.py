#!/usr/bin/env python3
"""La sombra fija bajo los personajes (sombras.rb, como la de Pokemon Añil pero a nuestro estilo): una elipse gris azulada
semitransparente con el borde suave, dibujada a la mitad y ampliada a x2 (sus pixeles, enteros).
Salida: work/capturas/sombra_suelo.png y, con --install, game/Graphics/Pictures/sombra_suelo.png. Uso: python3 tools/sombra_suelo.py [--install]"""
import sys
from PIL import Image
W, H = 18, 7                                                            # (a la mitad: 36x14 en pantalla)
im = Image.new("RGBA", (W, H))
for y in range(H):
    for x in range(W):
        d = ((x + 0.5 - W / 2) / (W / 2)) ** 2 + ((y + 0.5 - H / 2) / (H / 2)) ** 2
        if d <= 1: im.putpixel((x, y), (36, 48, 60, 120 if d < 0.55 else 70))   # (el centro mas oscuro; el borde, suave)
im = im.resize((W * 2, H * 2), Image.NEAREST)
im.resize((W * 8, H * 8), Image.NEAREST).save("work/capturas/sombra_suelo.png")
if "--install" in sys.argv: im.save("game/Graphics/Pictures/sombra_suelo.png")
print("sombra lista")
