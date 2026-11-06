#!/usr/bin/env python3
"""La cabina del Hind de frente, con Liquid a los mandos (MGS1, tejado de la Torre A: el pequeno zoom de "Siento no poder dejarte pasar de aqui").
La cabina (Gemini, work/gemini/cabina/f3.png, recuperada con grid_sample.py a su pixel real, 4,68: 256x190) lleva el color del Hind (hind_sprite.tint) y se
reduce a la mitad al tamano de pixel del muneco de mapa de Liquid (cada 2x2, su contorno si lo tiene, para que no se corte, y si no su color mas repetido).
Dentro, en el asiento, el muneco de frente hasta la cintura, con el salpicadero delante y los reflejos del cristal por encima. Se ve a x4: la pantalla entera.
Salida: work/capturas/hind_cabina.png; --install: Graphics/Pictures/hind_cabina.png. Uso: python3 tools/hind_cabina.py [--install]"""
import sys
sys.path.insert(0, "tools")
from collections import Counter
import numpy as np
from PIL import Image
from hind_sprite import tint
SEAT = (48, 20)                                                                  # donde va el lienzo de 32x32 de Liquid (ya reducida la cabina)
WAIST = 26                                                                       # hasta que fila se le ve (debajo, el salpicadero)
GLASS, K = (40, 52, 70), 0.12                                                    # el cristal, delante de el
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
    sheet = Image.open("game/Graphics/Characters/liquid.png").convert("RGBA"); f = sheet.width // 4
    fr = np.array(sheet.crop((0, 0, f, f)).resize((32, 32), Image.NEAREST)).astype(int)
    for y in range(WAIST):
        for x in range(32):
            if fr[y, x, 3] == 0: continue
            X, Y = SEAT[0] + x, SEAT[1] + y
            if raw[Y].astype(int)[X].sum() > 330: continue                       # (los reflejos del cristal quedan por delante)
            a[Y, X] = (fr[y, x, :3] * (1 - K) + np.array(GLASS) * K).astype(int)
    a = np.pad(a.astype(np.uint8), ((2, 1), (0, 0), (0, 0)), mode="edge")        # (128x96 y un poco mas: el temblor del rotor no deja ver el borde)
    return Image.fromarray(a).resize((a.shape[1] * 4, a.shape[0] * 4), Image.NEAREST)

if __name__ == "__main__":
    im = cabin()
    if "--install" in sys.argv: im.save("game/Graphics/Pictures/hind_cabina.png"); print("hind_cabina.png")
    else: im.crop((0, 4, 512, 388)).save("work/capturas/hind_cabina.png"); print(im.size)
