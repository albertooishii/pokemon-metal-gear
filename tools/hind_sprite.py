#!/usr/bin/env python3
"""El Hind D en 3/4, con la forma y el camuflaje de MGS1 (Gemini, work/gemini/hind/: left_1 y up_1, recuperados con grid_sample.py; sin las palas, que
se dibujan aqui). Fotogramas de 320x320 de arte con el rotor en el centro; filas: abajo e izquierda, el morro hacia abajo a la izquierda; derecha, su
reflejo; arriba, de espaldas, con el morro arriba a la derecha y su sombra en el suelo (el Helipuerto). Cuatro fotogramas del rotor: cinco palas en
perspectiva, cada uno 18 grados mas (asi el giro no se corta), con una estela suave.
Tres colores: A, el de Gemini; B, gastado y mas oscuro, como el modelo de MGS1; C, verde oliva.
Salida: work/capturas/hind_variantes.png; --install A: Graphics/Characters/hind.png (copia del anterior en work/backup_sprites/).
Uso: python3 tools/hind_sprite.py [--install A]"""
import sys, math, shutil, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
F = 320                                                                         # lienzo de cada fotograma (arte): el rotor, en el centro
HUB = {"left_1": (91, 69), "up_1": (104, 59)}                                   # donde esta el rotor en cada vista
R, SQUASH = 104, 0.6                                                            # largo de las palas y perspectiva del disco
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

def frame(view, angle, shadow=False, mirror=False, v="A"):
    body = tint(Image.open(f"work/gemini/hind/{view}_px.png").convert("RGBA"), v); hx, hy = HUB[view]
    out = Image.new("RGBA", (F, F), (0, 0, 0, 0)); at = (F // 2 - hx, F // 2 - hy)
    if shadow:
        sil = np.array(body); sil[..., :3] = (8, 12, 22); sil[..., 3] = (sil[..., 3] > 0) * 96
        out.alpha_composite(Image.fromarray(sil), (at[0] + 8, at[1] + 14))
    out.alpha_composite(body, at)
    out.alpha_composite(blades(angle - 7, 70)); out.alpha_composite(blades(angle))
    return out.transpose(Image.FLIP_LEFT_RIGHT) if mirror else out

def sheet(v):
    out = Image.new("RGBA", (F * 4, F * 4), (0, 0, 0, 0))
    for row, (view, kw) in enumerate((("left_1", {}), ("left_1", {}), ("left_1", {"mirror": True}), ("up_1", {"shadow": True}))):
        for c in range(4): out.alpha_composite(frame(view, c * 18, v=v, **kw), (c * F, row * F))
    return out

if __name__ == "__main__":
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]
        shutil.copy("game/Graphics/Characters/hind.png", "work/backup_sprites/hind_antes_3q.png")
        sheet(v).resize((F * 8, F * 8), Image.NEAREST).save("game/Graphics/Characters/hind.png"); print("hind.png:", v); sys.exit()
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    roof = Image.open("work/blocks/torrea_tejado_roto_preview.png").convert("RGBA")
    heli = Image.open("work/blocks/heli_preview.png").convert("RGBA")
    W, H = 512, 448
    out = Image.new("RGB", (3 * W + 40, 2 * H + 90), (32, 32, 36)); d = ImageDraw.Draw(out)
    for i, v in enumerate("ABC"):
        x = 10 + i * (W + 10)
        d.text((x, 6), f"{v}: Tejado", fill=(235, 235, 235), font=f); d.text((x, H + 48), f"{v}: Helipuerto", fill=(235, 235, 235), font=f)
        a = roof.copy(); fr = frame("left_1", 0, v=v).resize((F * 2, F * 2), Image.NEAREST); a.alpha_composite(fr, (14 * 32 + 16 - F, 3 * 32 - F))
        out.paste(a.crop((48, 0, 48 + W, H)).convert("RGB"), (x, 40))
        b = heli.copy(); fr = frame("up_1", 0, shadow=True, v=v).resize((F * 2, F * 2), Image.NEAREST); b.alpha_composite(fr, (24 * 32 + 16 - F, 30 * 32 - F))
        out.paste(b.crop((24 * 32 + 16 - W // 2, 30 * 32 - H // 2, 24 * 32 + 16 + W // 2, 30 * 32 + H // 2)).convert("RGB"), (x, H + 82))
    out.save("work/capturas/hind_variantes.png"); print(out.size)
    fr = [Image.alpha_composite(Image.new("RGBA", (F * 2, F * 2), (58, 66, 84, 255)), frame("left_1", c * 18, v="A").resize((F * 2, F * 2), Image.NEAREST)).convert("RGB").quantize(128, dither=Image.Dither.NONE) for c in range(4)]
    fr[0].save("work/capturas/hind_rotor.gif", save_all=True, append_images=fr[1:], duration=70, loop=0)
