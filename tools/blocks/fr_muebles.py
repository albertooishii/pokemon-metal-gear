"""Muebles de Pokemon Rojo Fuego/Verde Hoja (tileset 'Interior general' de Pokemon Essentials, game/Graphics/Tilesets) en px de arte (el tileset va x2)."""
from PIL import Image

_TS = None
def _spr(x0, y0, x1, y1):                                                       # recorte del tileset, bajado a px de arte
    global _TS
    if _TS is None: _TS = Image.open("game/Graphics/Tilesets/Interior general.png").convert("RGBA")
    c = _TS.crop((x0, y0, x1, y1)); return c.resize((c.width // 2, c.height // 2), Image.NEAREST)
def fr_pc(): return _spr(15, 5899, 65, 5937)                                    # ordenador de tubo con su torre (25x19)
def fr_clipboard(): return _spr(195, 6035, 221, 6065)                           # portapapeles (13x15)

def _mute(c, k=0.4):                                                            # naranjas y verdes apagados a la paleta de MGS
    import numpy as np, colorsys
    a = np.asarray(c).astype(float)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            r, g, b, al = a[y, x]
            if al == 0: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 0.03 < h < 0.5: s *= k; v *= 0.93
            a[y, x, :3] = [q * 255 for q in colorsys.hsv_to_rgb(h, s, v)]
    return Image.fromarray(a.astype(np.uint8), "RGBA")
def fr_machine():                                                               # maquina blanca de laboratorio con tubos (41x39), apagada, sin las marcas del tileset
    import numpy as np
    c = _spr(0, 5700, 90, 5800).crop((0, 6, 41, 45)); a = np.asarray(c).copy()
    a[(a[..., 0] > 200) & (a[..., 1] < 80) & (a[..., 2] < 80)] = 0               # (marcas rojas de casilla vacia)
    a[:8, 32:] = 0                                                              # (y el recuadro blanco de arriba a la derecha)
    return _mute(Image.fromarray(a, "RGBA"))
