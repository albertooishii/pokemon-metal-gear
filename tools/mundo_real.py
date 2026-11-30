#!/usr/bin/env python3
"""El mundo real (el autor): lo que se ve por los huecos cuando la VR se rompe con Missingno (missingno.rb): la habitacion del autor,
de su recorte de la foto (referencias/mundo_real/recorte.jpg, de habitacion_alberto.webp), a la escala de pixel del juego (pantalla de
512x384, pixeles x2: 256x192 de arte), a 4:3 por el centro, en la variante C que eligio (colores reales con tramado). Salida: work/capturas/mundo_real_variantes.png y la prueba sobre la sala rota (mundo_real_huecos.png);
--install X: Graphics/Pictures/mundo_real.png. Uso: PYTHONPATH=tools/pilfix python3 tools/mundo_real.py [--install X]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

SRC = "referencias/mundo_real/habitacion_alberto.webp"
AW, AH = 256, 192

CROP = "referencias/mundo_real/recorte.jpg"                            # (el recorte del autor: su mesa, de la foto; a 4:3, centrado)
def base():
    im = Image.open(CROP).convert("RGB"); w, h = im.size
    cw, ch = (w, w * 3 // 4) if w * 3 <= h * 4 else (h * 4 // 3, h)
    x0, y0 = (w - cw) // 2, (h - ch) // 2
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((AW, AH), Image.LANCZOS)


def c_dither():                                                        # colores reales con tramado, 16 colores (la elegida: el autor)
    im = ImageEnhance.Color(base()).enhance(0.8)
    return im.quantize(16, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB")

V = {"C": c_dither}
if __name__ == "__main__":
    ims = {k: f().resize((AW * 2, AH * 2), Image.NEAREST) for k, f in V.items()}
    out = Image.new("RGB", (len(V) * 522 + 10, 384 + 40), (24, 28, 36)); d = ImageDraw.Draw(out)
    for i, (k, im) in enumerate(ims.items()):
        out.paste(im, (10 + i * 522, 34)); d.text((14 + i * 522, 10), k, fill=(255, 230, 120))
    out.save("work/capturas/mundo_real_variantes.png")
    sala = Image.open("work/capturas/missingno_sala.png").convert("RGB")   # (la prueba: la sala rota con huecos por los que se ve)
    rng = np.random.default_rng(0x15); demo = Image.new("RGB", (len(V) * 522 + 10, 384 + 40), (24, 28, 36)); d = ImageDraw.Draw(demo)
    holes = [(int(rng.integers(0, 16)), int(rng.integers(0, 12))) for _ in range(60)]
    for i, (k, im) in enumerate(ims.items()):
        s = sala.copy()
        for x, y in holes: s.paste(im.crop((x * 32, y * 32, x * 32 + 32, y * 32 + 32)), (x * 32, y * 32))
        demo.paste(s, (10 + i * 522, 34)); d.text((14 + i * 522, 10), k, fill=(255, 230, 120))
    demo.save("work/capturas/mundo_real_huecos.png")
    if "--install" in sys.argv:
        k = sys.argv[sys.argv.index("--install") + 1]; ims[k].save("game/Graphics/Pictures/mundo_real.png"); print("instalada", k)
    print("ok")
