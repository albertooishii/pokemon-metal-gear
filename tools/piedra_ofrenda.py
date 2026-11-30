#!/usr/bin/env python3
"""La piedra de las ofrendas de los legendarios de la isla Akun (el autor: la A, la piedra grabada de la torre de Pokemon GS Vitro, V-Torres,
sin el suelo verde de la hoja): un charset de 4x4 (32x32 pixeles de arte por fotograma, a x2), apagado como la isla. Sola (piedra_ofrenda) y,
con su ofrenda dejada, con ella tumbada encima (la pluma, a la escala del mapa, en los colores de su icono) y un destello que va y viene (piedra_ofrenda_<OBJETO>: sus 4 fotogramas). La pone junto a cada portal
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
GLOW = {"SILVERWING": ("#5a6280", "#b0b8d0", "#e8ecf8"), "RAINBOWWING": None, "ICEFEATHER": ("#2e5e8c", "#6aaedc", "#c8ecfa"),   # (contorno,
        "THUNDERFEATHER": ("#80600c", "#e0b828", "#fff090"), "FLAMEFEATHER": ("#802010", "#e06028", "#ffc070")}            #   cuerpo, luz)
RAINBOW = ["#d84848", "#f09838", "#e8d850", "#58b868", "#4888d8", "#9058c8"]
# la pluma, tumbada en diagonal sobre la tapa (en pixeles de arte, desde su centro): el canon y las barbas, 11 de largo, como el icono de la
# mochila (tools/ofrendas_iconos.py) a la escala del mapa
QUILL = [(-5, 2), (-4, 2), (-3, 1)]
VANE = [(-2, 1), (-1, 1), (0, 0), (1, 0), (2, -1), (3, -1), (4, -2), (5, -2)]


def stone():
    a = np.asarray(Image.open(V).convert("RGBA"))[::2, ::2][4305:4335, 4:30].copy().astype(int)
    a[(a[..., 1] > a[..., 0] + 12) & (a[..., 1] > a[..., 2] + 8), 3] = 0     # (sin el suelo verde de la hoja)
    lab, _ = ndimage.label(a[..., 3] > 0); a[lab != np.bincount(lab[lab > 0]).argmax(), 3] = 0
    ys, xs = np.nonzero(a[..., 3] > 0)
    return bw_cave.desat(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8))


def frame(st, glow=False, k=0):
    f = np.zeros((FW, FW, 4), np.uint8); h, w = st.shape[:2]; x0, y0 = (FW - w) // 2, FW - 1 - h
    f[y0:y0 + h, x0:x0 + w][st[..., 3] > 0] = st[st[..., 3] > 0]
    if glow is not False:                                             # (la ofrenda, tumbada sobre la tapa, con su sombra y un destello que va
        hexc = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [255]   #   y viene)
        cx, cy = FW // 2, y0 + 5                                     # (en medio de la tapa)
        put = lambda x, y, c: f.__setitem__((cy + y, cx + x), hexc(c))
        for x, y in VANE: put(x + 1, y + 2, "#4a4238")                  # (su sombra en la piedra)
        for x, y in QUILL: put(x, y, glow[0] if glow else "#6a5a40")
        for i, (x, y) in enumerate(VANE):
            body = (RAINBOW[min(5, i * 6 // len(VANE))] if glow is None else glow[1])
            put(x, y - 1, glow[0] if glow else "#5a5060"); put(x, y, body); put(x, y + 1, glow[0] if glow else "#5a5060")
            if i % 2 == 0: put(x, y - 1, (glow[2] if glow else "#ffffff"))   # (la luz arriba, en las barbas)
        put(5, -3, glow[0] if glow else "#5a5060"); put(6, -3, glow[0] if glow else "#5a5060")   # (la punta)
        if k in (1, 2):
            sx, sy = (2, -3) if k == 1 else (-1, -2)
            for dx, dy in ((0, 0), (0, -1), (0, 1), (-1, 0), (1, 0)): put(sx + dx, sy + dy - 1, "#ffffff")
    return Image.fromarray(f).resize((FW * 2, FW * 2), Image.NEAREST)


def sheet(st, glow=False):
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
