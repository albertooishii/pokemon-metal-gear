#!/usr/bin/env python3
"""El Hind D en vista cenital, como el resto del juego (recto, visto desde arriba, con el sombreado de Pokemon, no isometrico), con la forma y el camuflaje
de MGS1 (Gemini, work/gemini/hind/: z_dn1 y z_up2, recuperados con grid_sample.py a 5,12; sin las palas, que se dibujan aqui). Fotogramas de 224x224 de arte con
el rotor en el centro; filas: abajo, el morro hacia abajo; izquierda, ese girado; derecha, su reflejo; arriba, el morro hacia arriba y su sombra en el suelo
(el Helipuerto). Cuatro fotogramas del rotor: cinco palas, cada uno 18 grados mas (asi el giro no se corta), con una estela suave.
Tres colores: A, el de Gemini; B, gastado y mas oscuro, como el modelo de MGS1 (el elegido); C, verde oliva.
Salida: work/capturas/hind_cenital.png; --install B: Graphics/Characters/hind.png (copia del anterior en work/backup_sprites/) y hind_aire.png, la
misma sin la sombra en el suelo (la pasarela de la Torre A: vuela sobre el vacio).
Uso: python3 tools/hind_sprite.py [--install B]"""
import sys, math, shutil, colorsys
import numpy as np
from PIL import Image, ImageDraw
F = 224                                                                         # lienzo de cada fotograma (arte): el rotor, en el centro
HUB = {"z_dn1": (99, 92), "z_up2": (99, 97)}                                    # donde esta el rotor en cada vista
R, SQUASH = 104, 0.94                                                           # largo de las palas y perspectiva del disco (casi circular: desde arriba)
STEEL = ("#26292d", "#3b4046", "#5d6369")                                       # contorno, pala, canto de luz
NIGHT = np.array((40, 36, 0)) / 255                                             # (el tono de noche de los mapas de fuera le quita el color: se le adelanta)

def tint(im, v, night=True):                                                    # (night=False: para lo que no lleva el tono de noche del mapa)
    if v == "A": return im
    a = np.array(im).astype(float) / 255
    for y, x in zip(*np.where(a[..., 3] > 0)):
        r, g, b = a[y, x, :3]
        if b > r + 0.015: continue                                              # (el cristal, azulado, se queda)
        h, s, l = colorsys.rgb_to_hsv(r, g, b)
        if v == "B": s, l = s * 0.62, l * 0.8
        else: h, s, l = 0.2, s * 0.8, l * 0.86
        a[y, x, :3] = np.clip(np.array(colorsys.hsv_to_rgb(h, s, l)) + (NIGHT if night else 0), 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))

def blades(angle, alpha=255):
    L = Image.new("RGBA", (F, F), (0, 0, 0, 0)); d = ImageDraw.Draw(L); cx = cy = F // 2
    def C(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (alpha,)
    for k in range(5):
        t = math.radians(angle + k * 72); ex, ey = cx + R * math.cos(t), cy + R * SQUASH * math.sin(t)
        d.line((cx, cy, ex, ey), fill=C(STEEL[0]), width=5); d.line((cx, cy, ex, ey), fill=C(STEEL[1]), width=3)
        d.line((cx, cy - 1, ex, ey - 1), fill=C(STEEL[2]))
    return L

def frame(view, angle, shadow=False, turn=False, mirror=False, v="A"):
    body = tint(Image.open(f"work/gemini/hind/{view}_px.png").convert("RGBA"), v); hx, hy = HUB[view]
    lay = Image.new("RGBA", (F, F), (0, 0, 0, 0)); at = (F // 2 - hx, F // 2 - hy); lay.alpha_composite(body, at)
    if turn: lay = lay.rotate(-90)
    if mirror: lay = lay.transpose(Image.FLIP_LEFT_RIGHT)
    out = Image.new("RGBA", (F, F), (0, 0, 0, 0))
    if shadow:
        sil = np.array(lay); sil[..., :3] = (8, 12, 22); sil[..., 3] = (sil[..., 3] > 0) * 96
        out.alpha_composite(Image.fromarray(sil), (8, 14))
    out.alpha_composite(lay); out.alpha_composite(blades(angle - 7, 70)); out.alpha_composite(blades(angle))
    return out

def sheet(v, ground=True):                                                      # (ground=False: la de hind_aire, sin la sombra en el suelo: sobre el vacio)
    out = Image.new("RGBA", (F * 4, F * 4), (0, 0, 0, 0))
    for row, (view, kw) in enumerate((("z_dn1", {}), ("z_dn1", {"turn": True}), ("z_dn1", {"turn": True, "mirror": True}), ("z_up2", {"shadow": ground}))):
        for c in range(4): out.alpha_composite(frame(view, c * 18, v=v, **kw), (c * F, row * F))
    return out

if __name__ == "__main__":
    v = sys.argv[sys.argv.index("--install") + 1] if "--install" in sys.argv else "B"
    if "--install" in sys.argv:
        shutil.copy("game/Graphics/Characters/hind.png", "work/backup_sprites/hind_antes_cenital.png")
        sheet(v).resize((F * 8, F * 8), Image.NEAREST).save("game/Graphics/Characters/hind.png")
        sheet(v, ground=False).resize((F * 8, F * 8), Image.NEAREST).save("game/Graphics/Characters/hind_aire.png"); print("hind.png, hind_aire.png:", v); sys.exit()
    bg = Image.new("RGBA", (F * 8, F * 2), (58, 66, 84, 255)); s_ = sheet(v)
    for k in range(4): bg.alpha_composite(s_.crop((0, k * F, F, (k + 1) * F)).resize((F * 2, F * 2), Image.NEAREST), (k * F * 2, 0))
    bg.convert("RGB").save("work/capturas/hind_cenital.png"); print(bg.size)
