#!/usr/bin/env python3
"""Los iconos de las ofrendas de los legendarios de la isla Akun (el autor: premio de la torre VR; docs/isla_mewtwo.md), adaptados de los del
juego, por su luz a sus colores: las alas y las plumas, de la Pluma Bonita (PRETTYWING); la GS Ball, de la Poke Ball (la mitad de arriba,
dorada; la de abajo, plateada). Salida: work/capturas/ofrendas_iconos.png; --install: Graphics/Items/<OBJETO>.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/ofrendas_iconos.py [--install]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
hexc = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
ITEMS = "game/Graphics/Items/"


def ramp(a, stops, m):                                                # los pixeles m de a, por su luz, a los colores stops (de oscuro a claro)
    L = a[..., :3] @ [0.3, 0.59, 0.11]; lo, hi = np.percentile(L[m], 2), np.percentile(L[m], 99)
    st = np.array([hexc(c) for c in stops]); q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(st) - 1)
    i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]
    a[..., :3][m] = (st[i] * (1 - f) + st[i + 1] * f)[m]


def feather(stops):
    a = np.asarray(Image.open(ITEMS + "PRETTYWING.png").convert("RGBA")).astype(float)
    body = (a[..., 3] > 0) & (a[..., :3].max(2) > 90)                  # (la pluma, sin su contorno oscuro)
    ramp(a, stops, body); return a


def rainbow():                                                       # el Ala Arcoiris: los colores en diagonal, a lo largo de la pluma
    a = feather(("#40406a", "#9aa0c8", "#e8ecff", "#ffffff"))
    body = (a[..., 3] > 0) & (a[..., :3].max(2) > 90)
    yy, xx = np.mgrid[0:48, 0:48]; u = xx - yy; t = (u - u[body].min()) / max(1, u[body].max() - u[body].min())   # (de la punta al canon)
    band = np.array([hexc(c) for c in ("#e85050", "#f0a040", "#f0e060", "#60c070", "#5090e0", "#9a60d0")])
    k = np.clip(t * 5, 0, 4.999); i = k.astype(int); f = (k - i)[..., None]; col = band[i] * (1 - f) + band[i + 1] * f
    L = (a[..., :3] @ [0.3, 0.59, 0.11]) / 255.0
    a[..., :3][body] = (col * (0.55 + 0.6 * L[..., None]))[body].clip(0, 255); return a


def gs_ball():
    a = np.asarray(Image.open(ITEMS + "POKEBALL.png").convert("RGBA")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    top = (a[..., 3] > 0) & (r > g + 40)                               # (la mitad roja: dorada)
    low = (a[..., 3] > 0) & ~top & (a[..., :3].max(2) > 120) & (np.mgrid[0:48, 0:48][0] > 24)   # (la blanca de abajo: plateada)
    ramp(a, ("#6a4a10", "#b8862a", "#e8c050", "#fff0a0"), top)
    ramp(a, ("#6a7080", "#a8b0c0", "#d8dce8", "#ffffff"), low); return a


OFRENDAS = {"SILVERWING": ("Ala Plateada", lambda: feather(("#4a5070", "#a8b0c8", "#e0e6f4", "#ffffff"))),
            "RAINBOWWING": ("Ala Arcoíris", rainbow), "GSBALL": ("GS Ball", gs_ball),
            "ICEFEATHER": ("Pluma Helada", lambda: feather(("#285a8a", "#5aa0d0", "#a8e0f4", "#f0fcff"))),
            "THUNDERFEATHER": ("Pluma Trueno", lambda: feather(("#806010", "#d8b020", "#f8e050", "#fffcc0"))),
            "FLAMEFEATHER": ("Pluma Ígnea", lambda: feather(("#801c10", "#d85020", "#f8a040", "#fff0a0")))}

if __name__ == "__main__":
    from PIL import ImageFont
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    view = Image.new("RGBA", (len(OFRENDAS) * 130 + 10, 150), (60, 62, 78, 255)); d = ImageDraw.Draw(view)
    for k, (item, (name, make)) in enumerate(OFRENDAS.items()):
        im = Image.fromarray(make().clip(0, 255).astype(np.uint8))
        view.alpha_composite(im.resize((96, 96), Image.NEAREST), (10 + k * 130 + 12, 30)); d.text((10 + k * 130, 8), name, fill=(255, 255, 255), font=fnt)
        if "--install" in sys.argv: im.save(ITEMS + item + ".png")
    view.save("work/capturas/ofrendas_iconos.png")
