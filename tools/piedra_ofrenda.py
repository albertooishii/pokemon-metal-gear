#!/usr/bin/env python3
"""La piedra de las ofrendas de los legendarios de la isla Akun (el autor: la A, la piedra grabada de la torre de Pokemon GS Vitro, V-Torres,
sin el suelo verde de la hoja): un charset de 4x4 (32x32 pixeles de arte por fotograma, a x2), apagado como la isla. Sola (piedra_ofrenda) y,
con su ofrenda dejada, con un brillo de su color encima que late (piedra_ofrenda_<OBJETO>: sus 4 fotogramas). La pone junto a cada portal
tools/grietas.rb (MGGuarida, guarida.rb). Salida: work/capturas/piedra_ofrenda.png; --install: Graphics/Characters/.
Uso: PYTHONPATH=tools/pilfix python3 tools/piedra_ofrenda.py [--install]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, "tools/blocks")
import bw_cave

V = "referencias/GS Vitro[1.2.3]/Pokemon GS Vitro/Graphics/Tilesets/V-Torres.PNG"
FW = 32
GLOW = {"SILVERWING": ("#c8d4f0", "#ffffff"), "RAINBOWWING": ("#f0a040", "#fff0a0"), "ICEFEATHER": ("#80c8f0", "#e8f8ff"),
        "THUNDERFEATHER": ("#f0d040", "#fffcc0"), "FLAMEFEATHER": ("#f07030", "#ffe090")}


def stone():
    a = np.asarray(Image.open(V).convert("RGBA"))[::2, ::2][4305:4335, 4:30].copy().astype(int)
    a[(a[..., 1] > a[..., 0] + 12) & (a[..., 1] > a[..., 2] + 8), 3] = 0     # (sin el suelo verde de la hoja)
    lab, _ = ndimage.label(a[..., 3] > 0); a[lab != np.bincount(lab[lab > 0]).argmax(), 3] = 0
    ys, xs = np.nonzero(a[..., 3] > 0)
    return bw_cave.desat(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8))


def frame(st, glow=None, k=0):
    f = np.zeros((FW, FW, 4), np.uint8); h, w = st.shape[:2]; x0, y0 = (FW - w) // 2, FW - 1 - h
    f[y0:y0 + h, x0:x0 + w][st[..., 3] > 0] = st[st[..., 3] > 0]
    if glow:                                                          # (la ofrenda: un brillo de su color sobre la tapa, que late)
        hexc = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        cx, cy = FW // 2, y0 + 2; yy, xx = np.mgrid[0:FW, 0:FW]
        r = 4.5 + (0.8 if k in (1, 2) else 0)
        halo = np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.4) / r, 0, 1) * (0.75 if k in (1, 2) else 0.55)
        for c in range(3): f[..., c] = (f[..., c] * (1 - halo) + hexc(glow[0])[c] * halo).astype(np.uint8)
        f[..., 3] = np.maximum(f[..., 3], (halo * 255).astype(np.uint8))
        for dx, dy in ((0, -1), (0, 0), (0, 1), (-1, 0), (1, 0)): f[cy + dy, cx + dx] = hexc(glow[1]) + [255]
        if k in (1, 2): f[cy - 2, cx] = f[cy, cx - 2] = f[cy, cx + 2] = hexc(glow[1]) + [255]
    return Image.fromarray(f).resize((FW * 2, FW * 2), Image.NEAREST)


def sheet(st, glow=None):
    out = Image.new("RGBA", (FW * 2 * 4, FW * 2 * 4))
    for r in range(4):
        for c in range(4): out.alpha_composite(frame(st, glow, c), (c * FW * 2, r * FW * 2))
    return out


if __name__ == "__main__":
    st = stone()
    view = Image.new("RGBA", ((len(GLOW) + 1) * 80 + 10, 90), (110, 140, 100, 255))
    view.alpha_composite(frame(st), (10, 12))
    for k, (item, glow) in enumerate(GLOW.items()): view.alpha_composite(frame(st, glow, 1), (10 + (k + 1) * 80, 12))
    view.save("work/capturas/piedra_ofrenda.png")
    if "--install" in sys.argv:
        sheet(st).save("game/Graphics/Characters/piedra_ofrenda.png")
        for item, glow in GLOW.items(): sheet(st, glow).save(f"game/Graphics/Characters/piedra_ofrenda_{item}.png")
        print("piedras instaladas")
