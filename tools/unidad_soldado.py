#!/usr/bin/env python3
"""Los soldados de la unidad de recuperacion del Presidente (isla Akun, posjuego; docs/isla_mewtwo.md): personajes nuestros, el soldado
Genoma de interior (el de mapa, ya aprobado) con otros colores: la ropa verde oliva y el pasamontanas gris azulado, cada uno a su tono;
la piel, los ojos, el arma y la Poke Ball, igual. Variantes etiquetadas para que elija el autor.
Elegida, la 1 (el autor): sobre el de mapa, el de combate y el caido. Uso: PYTHONPATH=tools/pilfix python3 tools/unidad_soldado.py
[--variantes | --install] -> work/capturas/unidad_variantes.png (las variantes) o work/capturas/unidad_soldado.png (la elegida, sus tres
dibujos); --install, a Characters/trainer_UNIDAD.png, Trainers/UNIDAD.png y Characters/unidad_down.png"""
import colorsys, sys
import numpy as np
from PIL import Image

SRC = "game/Graphics/Characters/trainer_GENOMESOLDIER_interior.png"
CHOSEN = "1"
FILES = {"game/Graphics/Characters/trainer_GENOMESOLDIER_interior.png": "game/Graphics/Characters/trainer_UNIDAD.png",   # mapa
         "game/Graphics/Trainers/GENOMESOLDIER_INTERIOR.png": "game/Graphics/Trainers/UNIDAD.png",                     # combate
         "game/Graphics/Characters/genome_down_interior.png": "game/Graphics/Characters/unidad_down.png"}               # caido
# cada variante: (ropa, pasamontanas), cada uno (tono, saturacion, factor de luz); None: se queda como esta
VARIANTS = {                                                                     # (entre el azul marino y el gris urbano: el autor)
    "1": ("1. Mas azul", (218, 0.24, 0.92), (220, 0.20, 1.20)),
    "2": ("2. Mitad", (215, 0.17, 0.95), (218, 0.13, 1.30)),
    "3": ("3. Mas gris", (212, 0.11, 0.97), (216, 0.09, 1.42)),
    "4": ("4. Ropa azul, gris arriba", (220, 0.30, 0.88), (215, 0.06, 1.50)),
    "5": ("5. Ropa gris, azul arriba", (210, 0.07, 1.00), (222, 0.26, 1.10)),
}

def recolor(a, cloth, mask):
    out = a.copy(); H, W = a.shape[:2]
    for y in range(H):
        for x in range(W):
            r, g, b, al = a[y, x]
            if al == 0: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); h *= 360
            if 55 <= h <= 85 and s >= 0.2: tgt = cloth                           # la ropa (verde oliva)
            elif 200 <= h <= 260 and 0.1 <= s <= 0.35 and v >= 0.15: tgt = mask   # el pasamontanas (gris azulado)
            else: continue
            if tgt is None: continue
            th, ts, tv = tgt
            r2, g2, b2 = colorsys.hsv_to_rgb(th / 360, ts * (0.7 + s), min(1, v * tv))
            out[y, x] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), al)
    return out

def recolored(k, src=SRC):
    _, cloth, mask = VARIANTS[k]
    return recolor(np.array(Image.open(src).convert("RGBA")), cloth, mask)

def chosen():
    """la elegida en sus tres dibujos (de, a, antes, despues)"""
    return [(a, b, np.array(Image.open(a).convert("RGBA")), recolored(CHOSEN, a)) for a, b in FILES.items()]

def show_chosen():
    from PIL import ImageDraw
    Z = 2; rows = chosen(); W = max(x.shape[1] for _, _, x, _ in rows) * 2 * Z + 60
    H = sum(x.shape[0] * Z + 30 for _, _, x, _ in rows) + 10
    out = Image.new("RGBA", (W, H), (30, 30, 34, 255)); d = ImageDraw.Draw(out); y = 10
    for a, b, before, after in rows:
        d.text((10, y), b.split("/")[-1] + "  (izquierda, el Genoma; derecha, la unidad)", fill=(240, 240, 240)); y += 18
        for i, im in enumerate((before, after)):
            bg = Image.new("RGBA", (im.shape[1] * Z, im.shape[0] * Z), (70, 64, 60, 255))
            bg.alpha_composite(Image.fromarray(im).resize((im.shape[1] * Z, im.shape[0] * Z), Image.NEAREST))
            out.paste(bg, (10 + i * (im.shape[1] * Z + 30), y))
        y += before.shape[0] * Z + 12
    out.save("work/capturas/unidad_soldado.png"); print("-> work/capturas/unidad_soldado.png")

if __name__ == "__main__" and "--variantes" not in sys.argv:
    show_chosen()
    if "--install" in sys.argv:
        for a, b, _, after in chosen(): Image.fromarray(after).save(b); print("->", b)

if __name__ == "__main__" and "--variantes" in sys.argv:
    from PIL import ImageDraw
    src = np.array(Image.open(SRC).convert("RGBA")); fw, fh = src.shape[1] // 4, src.shape[0] // 4
    sheets = [("Ahora (Genoma)", src)] + [(v[0], recolored(k)) for k, v in VARIANTS.items()]
    Z, PAD = 3, 12
    cell_w = fw * 3 * Z + PAD
    out = Image.new("RGBA", (cell_w * len(sheets) + PAD, fh * Z * 2 + 60), (30, 30, 34, 255)); d = ImageDraw.Draw(out)
    for i, (name, s) in enumerate(sheets):
        im = Image.fromarray(s); x0 = PAD + i * cell_w
        for row, bg in ((0, (70, 64, 60, 255)), (1, (214, 221, 229, 255))):        # (sobre la arena negra de la costa y sobre la nieve)
            y0 = 40 + row * fh * Z
            out.paste(Image.new("RGBA", (fw * 3 * Z, fh * Z), bg), (x0, y0))
            for j, r in enumerate((0, 1, 3)):                                     # de frente, de lado y de espaldas
                f = im.crop((0, r * fh, fw, (r + 1) * fh)).resize((fw * Z, fh * Z), Image.NEAREST)
                out.alpha_composite(f, (x0 + j * fw * Z, y0))
        d.text((x0, 14), name, fill=(240, 240, 240))
    out.save("work/capturas/unidad_variantes.png"); print("-> work/capturas/unidad_variantes.png")
