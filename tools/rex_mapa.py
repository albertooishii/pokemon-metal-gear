#!/usr/bin/env python3
"""Sprite de Metal Gear REX en vista de mapa para los 3 pisos de la base de mantenimiento y el hangar de combate
(variante 2 aprobada de work/gemini/rex_mapa_nuevo/2.png, a juego con el sprite de combate). Se limpia el fondo magenta y se reduce a
paleta B/N fiel al estilo Pokémon Blanco y Negro en las tres escalas usadas por los mapas.
Uso: PYTHONPATH=tools/pilfix python3 tools/rex_mapa.py -> work/blocks/rex_mapa{,_medio,_arriba}.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, "tools/gemini")
import extract_figures as ef

SRC = "work/gemini/rex_mapa_nuevo/2.png"
WRECK_SRC = "work/gemini/rex_destrozado/2.png"
DARK = (30, 34, 38)
COLORS = 32
TARGETS = [
    ("work/blocks/rex_mapa.png", 265),
    ("work/blocks/rex_mapa_medio.png", 350),
    ("work/blocks/rex_mapa_arriba.png", 380),
]


def _extract_clean_figure(src_path=SRC):
    src = Image.open(src_path).convert("RGBA")
    _, labs, _ = ef.figures(src, min_area=5000)
    fg = (labs == 1)
    arr = np.asarray(src).copy()
    r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
    fg &= ~((r - g > 12) & (b - g > 12))
    ys, xs = np.where(fg)
    arr[~fg, :3] = DARK
    arr[~fg, 3] = 0
    return Image.fromarray(arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "RGBA")


def build_variant(fig, target_h):
    """Escala fig a target_h px en vecino más cercano y cuantiza a paleta B/N sin magenta."""
    nw = max(1, round(fig.width * target_h / fig.height))
    im = fig.resize((nw, target_h), Image.NEAREST)
    arr = np.asarray(im).copy()
    alpha = arr[..., 3] > 128
    r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
    spill = alpha & (r - g > 10) & (b - g > 10)
    arr[spill, 0] = arr[spill, 1]
    arr[spill, 2] = arr[spill, 1]
    pal_img = Image.fromarray(arr[alpha, :3].reshape(1, -1, 3)).quantize(
        colors=COLORS, method=Image.MEDIANCUT, dither=Image.Dither.NONE
    )
    rgb = Image.fromarray(arr[..., :3]).quantize(palette=pal_img, dither=Image.Dither.NONE).convert("RGB")
    out = np.zeros_like(arr)
    out[..., :3] = np.asarray(rgb)
    out[..., 3] = np.where(alpha, 255, 0)
    dark = alpha & (out[..., 0] < 24) & (out[..., 1] < 24) & (out[..., 2] < 24)
    out[dark, :3] = DARK
    return Image.fromarray(out, "RGBA")


def flatten_flap(im):
    """Quita la chapa levantada de la cabeza de REX destrozado (donde se ponen Liquid, Mewtwo, Mew y Snake): esa zona se rellena con su
    simetrica del lado derecho (eje x 135.5)."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(101, 43), (125, 69), (126, 93), (118, 93), (97, 70), (98, 46)], fill=255)
    mk = np.asarray(m.filter(ImageFilter.MaxFilter(3))) > 0
    mk[43:96, 92:127] = True
    a = np.asarray(im).copy()
    ys, xs = np.where(mk)
    a[ys, xs] = a[ys, 271 - xs]
    return Image.fromarray(a, "RGBA")


def save_char_sheet(im_1x, out_path):
    """Guarda im_1x a escala x2 como hoja 4x4 de RMXP ($nombre.png) para eventos de mapa."""
    f = im_1x.resize((im_1x.width * 2, im_1x.height * 2), Image.NEAREST)
    sheet = Image.new("RGBA", (f.width * 4, f.height * 4), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4):
            sheet.paste(f, (c * f.width, r * f.height), f)
    sheet.save(out_path)
    print(f"Character -> {out_path}: {sheet.size}")


def main():
    fig = _extract_clean_figure(SRC)
    for path, h in TARGETS:
        im = build_variant(fig, h)
        im.save(path)
        print(f"REX -> {path}: {im.size}")
    base = Image.open("work/blocks/rex_mapa.png").convert("RGBA")
    save_char_sheet(base, "game/Graphics/Characters/$rex_hangar.png")
    wreck = flatten_flap(build_variant(_extract_clean_figure(WRECK_SRC), 265))
    save_char_sheet(wreck, "game/Graphics/Characters/$rex_destrozado.png")
    prev = Image.new("RGBA", (base.width + 24, base.height + 24), (24, 30, 36, 255))
    prev.paste(base, (12, 12), base)
    prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save("work/capturas/rex_mapa_frente.png")


if __name__ == "__main__":
    main()
