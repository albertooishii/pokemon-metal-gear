#!/usr/bin/env python3
"""La cabina del Hind de frente, con Liquid a los mandos (MGS1, tejado de la Torre A: el pequeno zoom de "Siento no poder dejarte pasar de aqui").
La cabina (Gemini, work/gemini/cabina/f3.png, recuperada con grid_sample.py a su pixel real, 4,68: 256x190) lleva el color del Hind (hind_sprite.tint) y se
reduce a la mitad al tamano de pixel del muneco de mapa de Liquid (cada 2x2, su contorno si lo tiene, para que no se corte, y si no su color mas repetido).
Se monta por capas: la cabina; dentro, en el asiento, el muneco de frente, con zoom (cada pixel suyo, ZOOM de pantalla) y sin pasar del salpicadero; y encima
el cristal del parabrisas (su forma sale de la propia cabina), semitransparente, con sus reflejos en diagonal. Se ve a x4: la pantalla entera; lo que no es
el Hind queda transparente, para que detras se vea el vacio del mapa (MGRoof.cockpit_on).
Salida: work/capturas/hind_cabina.png; --install: Graphics/Pictures/hind_cabina.png. Uso: python3 tools/hind_cabina.py [--install]"""
import sys
sys.path.insert(0, "tools")
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from hind_sprite import tint
SEED = (64, 30)                                                                  # una casilla de arte dentro del parabrisas
ZOOM = 6                                                                         # px de pantalla por pixel de Liquid
HEAD_Y = 14                                                                      # (arte) a que altura empieza el lienzo de Liquid
SHIFT = 2                                                                        # (arte) lo que se aparta del centro del parabrisas, a la derecha
DASH_Y = 47                                                                      # (arte) donde empieza el salpicadero: por debajo no se le ve
GLASS = (120, 165, 190, 58)                                                      # el cristal: color y transparencia
SHINE = (205, 228, 238, 74)                                                      # sus reflejos
LIFT = np.array((26, 24, 16))
OUTLINE = 130                                                                    # (lo mas oscuro que esto es contorno: se conserva entero al reducir)

def half(a):
    H, W = a.shape[0] // 2, a.shape[1] // 2; out = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        for x in range(W):
            b = a[y * 2:y * 2 + 2, x * 2:x * 2 + 2].reshape(-1, 3).astype(int)
            dark = b[b.sum(1) < OUTLINE]
            out[y, x] = min(dark.tolist(), key=sum) if len(dark) else Counter(map(tuple, b.tolist())).most_common(1)[0][0]
    return out

def cabin():
    raw = half(np.array(Image.open("work/gemini/cabina/f3_px.png").convert("RGB")))
    a = np.array(tint(Image.fromarray(raw).convert("RGBA"), "B", night=False).convert("RGB")).astype(int)
    a[(a[..., 0] > a[..., 2]) & (a.sum(2) > OUTLINE)] += LIFT                    # (el fuselaje, tan claro como el Hind del mapa con su tono de noche)
    a = a.clip(0, 255)
    r = raw.astype(int); frame = (r[..., 0] - r[..., 2]) > 18                    # (lo color fuselaje; el parabrisas es lo que no lo es, alrededor de SEED)
    lab, _ = ndimage.label(~frame); pane = lab == lab[SEED[1], SEED[0]]
    hind = ndimage.binary_dilation(ndimage.binary_fill_holes(np.pad(frame, ((1, 1), (0, 0)), constant_values=True))[1:-1])   # (su silueta, con el contorno;
    #                                                                              lo cortado por el borde de arriba y de abajo tambien cuenta como cerrado)
    lab, _ = ndimage.label(hind); hind = lab == lab[SEED[1], SEED[0]]            # (sin las motas sueltas del fondo)
    shine = pane & (r.sum(2) > 330)                                              # (los reflejos que ya traia)
    ys, xs = np.where(pane); cx = (xs.min() + xs.max() + 1) / 2 + SHIFT
    P = 4; PAD = (2, 1)
    im = Image.fromarray(np.pad(a.astype(np.uint8), (PAD, (0, 0), (0, 0)), mode="edge")).resize((a.shape[1] * P, (a.shape[0] + 3) * P), Image.NEAREST).convert("RGBA")
    up = lambda m: np.kron(np.pad(m, (PAD, (0, 0))), np.ones((P, P), bool))
    PANE, DASH = up(pane), (PAD[0] + DASH_Y) * P
    sheet = Image.open("game/Graphics/Characters/liquid.png").convert("RGBA"); f = sheet.width // 4
    lq = sheet.crop((0, 0, f, f)).resize((32 * ZOOM, 32 * ZOOM), Image.NEAREST)
    L = np.zeros((im.height, im.width, 4), np.uint8); X0, Y0 = int(cx * P) - 16 * ZOOM, (PAD[0] + HEAD_Y) * P
    src = np.array(lq); y1 = min(DASH, Y0 + src.shape[0]); L[Y0:y1, X0:X0 + src.shape[1]] = src[:y1 - Y0]
    L[~PANE] = 0
    im.alpha_composite(Image.fromarray(L))
    G = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(G)
    d.rectangle((0, 0, im.width, im.height), fill=GLASS)
    for k, w in ((-70, 44), (24, 16)):                                           # dos reflejos en diagonal
        d.polygon([(190 + k, 60), (190 + k + w, 60), (130 + k + w, 300), (130 + k, 300)], fill=SHINE)
    g = np.array(G); g[~PANE] = 0
    S = up(shine); g[S] = (214, 234, 242, 150)
    im.alpha_composite(Image.fromarray(g))
    im.putalpha(Image.fromarray(np.kron(np.pad(hind, (PAD, (0, 0)), mode="edge"), np.ones((P, P), bool)).astype(np.uint8) * 255))
    return im

if __name__ == "__main__":
    im = cabin()
    if "--install" in sys.argv: im.save("game/Graphics/Pictures/hind_cabina.png"); print("hind_cabina.png")
    else:
        bg = Image.new("RGBA", im.size, (70, 72, 104, 255)); bg.alpha_composite(im); bg.crop((0, 4, 512, 388)).save("work/capturas/hind_cabina.png"); print(im.size)
