#!/usr/bin/env python3
"""Recuerdo de Meryl para la charla de Otacon (MGS1, cap. 10: "andaba de un modo tan bello... como contoneando el trasero"): en el
B1 de nuestro juego (la huida tras la muerte del Jefe DARPA, tools/b1_events.rb), Meryl, con el uniforme de interior de los soldados
Genoma, camina de espaldas hacia el ascensor contoneando la cadera y entra. Al pixel del mapa (256x192, x2 en el
juego) y en el tono sepia lavado de los recuerdos (MGFlash.SEPIA), a 15 fotogramas por segundo, como los clips de tools/clips.py: lo anima
MGReel (flashback.rb) detras del cuadro de dialogo.
Salida: work/capturas/meryl_reel.gif y, con --install, Graphics/Pictures/clips/meryl/NNNN.png.
Uso: python3 tools/meryl_reel.py [--install]"""
import os, shutil, sys
from PIL import Image, ImageOps
W, H, FPS = 256, 192, 15
X0, Y0 = 56, 0                                                             # ventana sobre el B1 (al pixel del mapa: 16 por casilla)
DOOR_X, START_Y, IN_Y = 8 * 16 + 8, 190, 62                               # Meryl: centro (columna 8), pies al empezar y ya dentro del ascensor
bg = Image.open("work/blocks/b1_preview.png").convert("RGBA")
bg = bg.resize((bg.width // 2, bg.height // 2), Image.NEAREST).crop((X0, Y0, X0 + W, Y0 + H))
sheet = Image.open("game/Graphics/Characters/trainer_GENOMESOLDIER_interior.png").convert("RGBA")
fw, fh = sheet.width // 4, sheet.height // 4
up = [sheet.crop((c * fw, 3 * fh, (c + 1) * fw, 4 * fh)).resize((fw // 2, fh // 2), Image.NEAREST) for c in range(4)]   # (de espaldas)

def sepia(im):                                                             # el tono de MGFlash: gris + (110, 60, 20) y un velo crema
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)                 # (con el contraste estirado: si no, queda plano)
    r, gg, b = (g.point(lambda v, a=a: min(255, v + a)) for a in (110, 60, 20))
    return Image.blend(Image.merge("RGB", (r, gg, b)), Image.new("RGB", im.size, (255, 244, 228)), 70 / 255)

frames = []
for k, y in enumerate(range(START_Y, IN_Y - 1, -1)):                      # (un pixel por fotograma; al llegar a IN_Y ya esta dentro)
    f = bg.copy()
    if y > IN_Y:
        step = (k // 4) % 4                                                # un paso cada 4 fotogramas
        spr = up[step]
        f.alpha_composite(spr, (DOOR_X - X0 - spr.width // 2 + (-1, 0, 1, 0)[step], y - Y0 - spr.height))   # (la cadera, de un lado a otro)
    frames.append(sepia(f))
frames += [frames[-1]] * 12                                                # (un momento, ya sin ella)
if "--install" in sys.argv:
    out = "game/Graphics/Pictures/clips/meryl/"
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for i, f in enumerate(frames): f.save(f"{out}{i:04d}.png")
big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
big[0].save("work/capturas/meryl_reel.gif", save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0)
print(f"meryl: {len(frames)} fotogramas ({len(frames) / FPS:.1f} s)")
