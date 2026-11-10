#!/usr/bin/env python3
"""Icono del Stinger (objeto clave: el lanzamisiles de la Torre B, MGS1), como los iconos de objeto de Pokemon (24x24 de arte, x2): el tubo en
diagonal (la boca arriba a la derecha), con la luz arriba a la izquierda, la mira de acero encima, la empunadura y el guardamanos debajo
y los aros de la boca y de atras; el contorno, en un tono oscuro del propio tubo (nada negro). Tres versiones:
  A: verde oliva militar (el de MGS1)
  B: arena
  C: gris acero
Salida: work/capturas/icono_stinger.png (las tres) y work/iconos/stinger_<v>.png; --install <v>: Graphics/Items/STINGER.png
Uso: python3 tools/icono_stinger.py [--install A]"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
TUBES = {"A": [(40, 46, 28), (60, 70, 38), (88, 100, 56), (116, 128, 76), (156, 166, 110)],        # contorno, oscuro, medio, medio claro, luz
         "B": [(74, 60, 38), (112, 92, 60), (150, 128, 88), (182, 160, 116), (214, 196, 152)],
         "C": [(44, 50, 58), (68, 76, 86), (98, 108, 120), (128, 138, 150), (170, 180, 190)]}
STEEL = [(40, 44, 50), (70, 76, 84), (112, 120, 130), (170, 178, 188)]                          # la mira y la empunadura

def icon(v):
    o, dk, md, ml, lt = TUBES[v]
    im = np.zeros((24, 24, 4), np.uint8)
    def put(x, y, c):
        if 0 <= x < 24 and 0 <= y < 24: im[y, x] = c + (255,)
    p0, p1 = np.array([3.5, 19.0]), np.array([20.0, 4.5])                      # (atras abajo a la izquierda; la boca arriba a la derecha)
    u = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-u[1], u[0]])        # (n: hacia abajo a la derecha, la cara en sombra)
    L = np.linalg.norm(p1 - p0); R0 = 2.6
    def td(x, y): p = np.array([x + 0.5, y + 0.5]) - p0; return p @ u, p @ n
    for y in range(24):                                                         # la mira de acero, encima, en el tercio de delante (detras del
        for x in range(24):                                                     #   tubo: la tapa luego), con su lente; la empunadura y el
            t, d = td(x, y)                                                     #   apoyo del hombro, debajo
            if 0.46 * L <= t <= 0.72 * L and -6.2 <= d < -R0 + 0.5:
                put(x, y, STEEL[3] if d < -5.2 else STEEL[2] if t < 0.66 * L else STEEL[1])
                if 0.66 * L <= t <= 0.72 * L and -5.2 <= d <= -3.6: put(x, y, (150, 200, 210))
            if 0.30 * L <= t <= 0.42 * L and R0 - 0.5 < d <= 7.4: put(x, y, STEEL[1] if t > 0.37 * L else STEEL[2])
            if 0.08 * L <= t <= 0.20 * L and R0 - 0.5 < d <= 4.6: put(x, y, dk)
    for y in range(24):
        for x in range(24):
            t, d = td(x, y)
            ring = t < 2.4 or t > L - 2.2
            r = R0 + (0.35 if ring else 0)                                      # (los aros de atras y de la boca, algo mas gruesos)
            if -0.6 <= t <= L + 0.4 and abs(d) <= r:
                c = lt if d < -1.5 else ml if d < -0.3 else md if d < 1.1 else dk
                if ring: c = ml if d < -1.5 else md if d < 0.5 else dk
                if L - 0.8 < t and abs(d) < 1.6: c = o                          # (la boca: el hueco oscuro)
                put(x, y, c)
    a = im[..., 3] > 0                                                          # el contorno: alrededor de todo, en el tono oscuro
    edge = np.zeros_like(a)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): edge |= np.roll(np.roll(a, dy, 0), dx, 1)
    edge &= ~a
    im[edge] = o + (255,)
    return Image.fromarray(im)

if __name__ == "__main__":
    ims = {v: icon(v) for v in "ABC"}
    for v, im in ims.items(): im.resize((48, 48), Image.NEAREST).save(f"work/iconos/stinger_{v}.png")
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]; ims[v].resize((48, 48), Image.NEAREST).save("game/Graphics/Items/STINGER.png"); print("instalada", v)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    ref = [Image.open(f"game/Graphics/Items/{n}.png").convert("RGBA") for n in ("CLIMBROPE", "CAMERA")]
    out = Image.new("RGB", (3 * 230 + 20, 330), (40, 44, 52)); d = ImageDraw.Draw(out)
    for i, v in enumerate("ABC"):
        bg = Image.new("RGBA", (24, 24), (200, 204, 212, 255)); bg.alpha_composite(ims[v])
        out.paste(bg.resize((192, 192), Image.NEAREST).convert("RGB"), (20 + i * 230, 50)); d.text((20 + i * 230, 14), v, fill=(255, 230, 120), font=f)
        row = [ims[v].resize((48, 48), Image.NEAREST)] + ref                    # (a su tamano, junto a la Cuerda y la Camara)
        for k, r in enumerate(row): out.paste(r, (20 + i * 230 + k * 56, 262), r)
    out.save("work/capturas/icono_stinger.png"); print("work/capturas/icono_stinger.png")
