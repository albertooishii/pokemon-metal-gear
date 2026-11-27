"""La plataforma de REX (el ascensor octogonal con su franja de aviso y la placa de en medio donde apoya): la del hangar
(hangar_rex_blocks.py) y la de la base (base_blocks.py, a la escala de su REX, para su subida). Dibuja en G (suelo RGB, en px de arte)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sotano import A, lerp, hexc

def draw(G, box, c_, plate):
    """box (X0, Y0, X1, Y1) y plate (la placa de en medio), en px; c_: el chaflan. Devuelve (G, mascara del octogono)"""
    X0, Y0, X1, Y1 = box; h, w = G.shape[:2]
    octo = [(X0 + c_, Y0), (X1 - c_, Y0), (X1, Y0 + c_), (X1, Y1 - c_), (X1 - c_, Y1), (X0 + c_, Y1), (X0, Y1 - c_), (X0, Y0 + c_)]
    g = Image.fromarray(G); gd = ImageDraw.Draw(g)
    gd.polygon(octo, fill=hexc("#5a666d"))
    for k in range(4):                                                          # la franja de aviso: amarillo apagado y gris, en diagonal
        inset = [((px - (X0 + X1) / 2) * (1 - k / 70) + (X0 + X1) / 2, (py - (Y0 + Y1) / 2) * (1 - k / 40) + (Y0 + Y1) / 2) for px, py in octo]
        gd.polygon(inset, outline=hexc("#2a3034"))
    G = np.array(g)
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).polygon(octo, fill=255)
    inner = Image.new("L", (w, h), 0)
    ImageDraw.Draw(inner).polygon([((px - (X0 + X1) / 2) * 0.9 + (X0 + X1) / 2, (py - (Y0 + Y1) / 2) * 0.84 + (Y0 + Y1) / 2) for px, py in octo], fill=255)
    ring = (np.array(mask) > 0) & ~(np.array(inner) > 0)
    yy_, xx_ = np.mgrid[0:h, 0:w]
    stripe = ((xx_ + yy_) // 5) % 2 == 0
    G[ring & stripe] = hexc("#b9a24c"); G[ring & ~stripe] = hexc("#33393c")
    G[(np.array(inner) > 0)] = np.clip(G[(np.array(inner) > 0)].astype(int) + 8, 0, 255)
    IX0, IY0, IX1, IY1 = plate                                                  # la placa de en medio (donde apoya REX), con sus juntas
    G[IY0:IY1, IX0:IX1] = np.array(lerp("#47535a", "#3c474d", 0.5))
    for xx in range(IX0, IX1, 2 * A): G[IY0:IY1, xx] = hexc("#2c3438"); G[IY0:IY1, xx + 1] = hexc("#5c6a71")
    for yy in range(IY0, IY1, 2 * A): G[yy, IX0:IX1] = hexc("#2c3438"); G[yy + 1, IX0:IX1] = hexc("#5c6a71")
    G[IY0, IX0:IX1] = hexc("#6c7a81"); G[IY1 - 1, IX0:IX1] = hexc("#283034")
    G[IY0:IY1, IX0] = hexc("#6c7a81"); G[IY0:IY1, IX1 - 1] = hexc("#283034")
    G[(np.array(mask.filter(ImageFilter.MaxFilter(3))) > 0) & ~(np.array(mask) > 0)] = hexc("#1f262a")   # (la ranura de alrededor)
    return G, mask
