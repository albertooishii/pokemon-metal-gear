#!/usr/bin/env python3
"""Foco grande del helipuerto (charset searchlight_big.png): haz eliptico de 8x4 casillas (128x64 de arte, x2), luz
calida con el borde suave en escalones (fusion aditiva en el evento). Uso: python3 tools/searchlight_sprite.py [salida]"""
import sys
from PIL import Image, ImageDraw
W, H = 128, 64
def beam():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, a in enumerate((26, 46, 66, 86)):                     # anillos de fuera a dentro, cada vez mas luz
        m = k * 4
        d.ellipse((m, m // 2, W - 1 - m, H - 1 - m // 2), fill=(255, 240, 170, a))
    return im
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/Characters/searchlight_big.png"
    f = beam(); sheet = Image.new("RGBA", (4 * W, 4 * H))
    for r in range(4):
        for c in range(4): sheet.paste(f, (c * W, r * H))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out); print("foco listo:", out)
