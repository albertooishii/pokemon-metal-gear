#!/usr/bin/env python3
"""Sprite animado del Jeep militar de la huida (MGS1, cap. 26): hecho desde el diseno aprobado mirando al Sur
(work/gemini/jeep_sur/1.png), siempre mirando hacia abajo en todas las filas (0/3 recto, 1 viraje leve a la
izquierda, 2 viraje leve a la derecha), con 4 fotogramas de ruedas girando + traqueteo minimo, y el jeep
accidentado en la nieve ($jeep_volcado.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/jeep_sprite.py [--install]"""
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, "tools/gemini")
import extract_figures as ef

SRC_DOWN = "work/gemini/jeep_sur/1.png"
DARK = (30, 34, 38)
F = 64  # lienzo por fotograma en px de arte (x2 = 128)


def extract_b_n(path, target_w, target_h):
    src = Image.open(path).convert("RGBA")
    _, labs, _ = ef.figures(src, min_area=5000)
    fg = (labs == 1)
    arr = np.asarray(src).copy()
    r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
    fg &= ~((r - g > 14) & (b - g > 14))
    ys, xs = np.where(fg)
    arr[~fg, :3] = DARK
    arr[~fg, 3] = 0
    crop = Image.fromarray(arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "RGBA")
    im = crop.resize((target_w, target_h), Image.NEAREST)
    a = np.asarray(im).copy()
    alpha = a[..., 3] > 128
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    spill = alpha & (r - g > 10) & (b - g > 10)
    a[spill, 0] = a[spill, 1]
    a[spill, 2] = a[spill, 1]
    pal = Image.fromarray(a[alpha, :3].reshape(1, -1, 3)).quantize(colors=32, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
    rgb = Image.fromarray(a[..., :3]).quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")
    out = np.zeros_like(a)
    out[..., :3] = np.asarray(rgb)
    out[..., 3] = np.where(alpha, 255, 0)
    dark = alpha & (out[..., 0] < 24) & (out[..., 1] < 24) & (out[..., 2] < 24)
    out[dark, :3] = DARK
    return Image.fromarray(out, "RGBA")


def spin_wheels(im, col_phase, tilt_deg=0):
    """Anima el dibujo de las 4 ruedas, mete ligera vibracion de marcha y aplica leve rotacion de giro."""
    arr = np.asarray(im).copy()
    h, w = arr.shape[:2]
    lum = arr[..., :3].mean(axis=-1)
    wheel_mask = (arr[..., 3] > 0) & (lum < 72) & (
        ((np.arange(w)[None, :] < 6) | (np.arange(w)[None, :] >= w - 6))
    )
    ys, xs = np.where(wheel_mask)
    for y, x in zip(ys, xs):
        if (y + col_phase) % 3 == 0:
            arr[y, x, :3] = np.clip(arr[y, x, :3].astype(int) + 20, 0, 255).astype(np.uint8)
    res = Image.fromarray(arr, "RGBA")
    if tilt_deg:
        res = res.rotate(tilt_deg, resample=Image.NEAREST, expand=True)
    canvas = Image.new("RGBA", (F, F), (0, 0, 0, 0))
    dy = 1 if (col_phase % 2 == 1) else 0
    ox = (F - res.width) // 2
    oy = F - res.height - 2 - dy
    sh = Image.new("RGBA", (max(8, res.width - 4), 4), (10, 14, 22, 95))
    canvas.alpha_composite(sh, ((F - sh.width) // 2, F - 5))
    canvas.alpha_composite(res, (ox, oy))
    return canvas


def build_sheets():
    down = extract_b_n(SRC_DOWN, 34, 50)
    # Todas las filas mirando hacia abajo: 0 recto, 1 giro leve izq (+7), 2 giro leve der (-7), 3 recto
    sheet = Image.new("RGBA", (F * 4, F * 4), (0, 0, 0, 0))
    for r, tilt in enumerate((0, 7, -7, 0)):
        for c in range(4):
            sheet.alpha_composite(spin_wheels(down, c, tilt_deg=tilt), (c * F, r * F))

    wreck = Image.new("RGBA", (F * 4, F * 4), (0, 0, 0, 0))
    for r, deg in enumerate((-22, 24, -22, 24)):
        w_im = down.rotate(deg, resample=Image.NEAREST, expand=True)
        cell = Image.new("RGBA", (F, F), (0, 0, 0, 0))
        cell.alpha_composite(w_im, ((F - w_im.width) // 2, F - w_im.height - 2))
        for c in range(4):
            wreck.alpha_composite(cell, (c * F, r * F))

    return sheet, wreck


def main():
    sheet, wreck = build_sheets()
    bg = Image.new("RGBA", (sheet.width, sheet.height), (68, 76, 84, 255))
    bg.alpha_composite(sheet)
    bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save("work/capturas/jeep_animado.png")
    print("Preview -> work/capturas/jeep_animado.png")
    if "--install" in sys.argv:
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("game/Graphics/Characters/$jeep.png")
        wreck.resize((wreck.width * 2, wreck.height * 2), Image.NEAREST).save("game/Graphics/Characters/$jeep_volcado.png")
        print("Installed -> game/Graphics/Characters/$jeep.png and $jeep_volcado.png")


if __name__ == "__main__":
    main()
