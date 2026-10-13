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

def fr_generator():                                                             # generador cilindrico con su tubo (hacia la izquierda), apagado
    from PIL import ImageOps
    g = _spr(110, 5697, 180, 5787); p = _spr(176, 5712, 256, 5742)
    c = Image.new("RGBA", (g.width + p.width - 4, g.height), (0, 0, 0, 0)); c.alpha_composite(g, (0, 0)); c.alpha_composite(p, (g.width - 4, 14))
    return ImageOps.mirror(_mute(c.crop(c.getbbox())))

_BW = None
def _bw(x0, y0, x1, y1):                                                        # recorte del tileset de interiores de Blanco/Negro
    global _BW
    if _BW is None: _BW = Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA")
    c = _BW.crop((x0, y0, x1, y1)); c = c.resize((c.width // 2, c.height // 2), Image.NEAREST); return c.crop(c.getbbox())
def bw_pc(): return Image.fromarray(__import__("numpy").asarray(Image.open("referencias/bw_tilesets/bw_pc.png").convert("RGBA"))[::2, ::2].copy())   # el PC de los Centros Pokemon (16x37; el de la carpa)
def bw_console(): return _bw(196, 20257, 256, 20348)                            # consola con pantalla de ondas (30x45)
def bw_tube(): return _mute(_bw(16, 20257, 80, 20352), 0.25)                    # tubo de laboratorio (32x47), apagado
