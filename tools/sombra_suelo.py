#!/usr/bin/env python3
"""Las sombras fijas bajo los personajes (sombras.rb, como la de Pokemon Añil pero a nuestro estilo): elipses gris azulado semitransparentes con el borde
suave, dibujadas a la mitad y ampliadas a x2 (sus pixeles, enteros): la de pie y las de tumbado, a lo largo del cuerpo (de lado y de frente o de espaldas).
Salida: work/capturas/sombra_suelo.png y, con --install, game/Graphics/Pictures/sombra_*.png. Uso: python3 tools/sombra_suelo.py [--install]"""
import sys
from PIL import Image
SHADOWS = {"sombra_suelo": (18, 7), "sombra_tumbado_lado": (29, 7), "sombra_tumbado_largo": (20, 27)}   # (a la mitad: la de pie, 36x14 en pantalla)

def ellipse(W, H):
    im = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in range(W):
            d = ((x + 0.5 - W / 2) / (W / 2)) ** 2 + ((y + 0.5 - H / 2) / (H / 2)) ** 2
            if d <= 1: im.putpixel((x, y), (36, 48, 60, 120 if d < 0.55 else 70))   # (el centro mas oscuro; el borde, suave)
    return im.resize((W * 2, H * 2), Image.NEAREST)

for name, (w, h) in SHADOWS.items():
    im = ellipse(w, h)
    im.resize((w * 8, h * 8), Image.NEAREST).save(f"work/capturas/{name}.png")
    if "--install" in sys.argv: im.save(f"game/Graphics/Pictures/{name}.png")
print("sombras listas")
