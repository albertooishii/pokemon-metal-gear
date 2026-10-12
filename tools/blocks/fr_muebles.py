"""Muebles de Pokemon Rojo Fuego/Verde Hoja (tileset 'Interior general' de Pokemon Essentials, game/Graphics/Tilesets) en px de arte (el tileset va x2)."""
from PIL import Image

_TS = None
def _spr(x0, y0, x1, y1):                                                       # recorte del tileset, bajado a px de arte
    global _TS
    if _TS is None: _TS = Image.open("game/Graphics/Tilesets/Interior general.png").convert("RGBA")
    c = _TS.crop((x0, y0, x1, y1)); return c.resize((c.width // 2, c.height // 2), Image.NEAREST)
def fr_pc(): return _spr(15, 5899, 65, 5937)                                    # ordenador de tubo con su torre (25x19)
def fr_clipboard(): return _spr(195, 6035, 221, 6065)                           # portapapeles (13x15)
