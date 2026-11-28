#!/usr/bin/env python3
"""Icono del Camuflaje optico (objeto clave del posjuego: el de Otacon), 24x24 de arte (x2) como los iconos de B/N, en 3/4 (la cara de
arriba con luz y la de delante mas oscura) y con el contorno en un tono oscuro del propio objeto (nada negro). Tres versiones:
  A: la unidad del cinturon (la caja con su luz verde y su lente), con el brillo de la distorsion alrededor
  B: el traje doblado, de tela plateada con reflejos, con zonas que dejan ver lo de detras
  C: el traje doblado con la unidad encima
Salida: work/capturas/icono_camuflaje.png (las tres, ampliadas) y work/iconos/camuflaje_<v>.png; --install <v>: Graphics/Items/OPTICALCAMO.png
Uso: python3 tools/icono_camuflaje.py [--install A]"""
import sys, os
from PIL import Image, ImageDraw

def unit(d, x0, y0, s=1.0):                                                    # la unidad del cinturon: caja en 3/4, luz verde y lente
    w, h = int(12 * s), int(8 * s)
    d.rectangle((x0 - 2, y0 + h // 2 - 1, x0 + w + 1, y0 + h // 2 + 1), fill=(64, 68, 46))           # (la correa, detras)
    d.line((x0 - 2, y0 + h // 2 - 1, x0 + w + 1, y0 + h // 2 - 1), fill=(96, 100, 70))
    d.line((x0 - 2, y0 + h // 2 + 2, x0 + w + 1, y0 + h // 2 + 2), fill=(40, 42, 28))
    d.rectangle((x0, y0, x0 + w - 1, y0 + h - 1), fill=(96, 106, 120))                               # (el frente)
    d.rectangle((x0, y0, x0 + w - 1, y0 + h // 3), fill=(150, 160, 172))                             # (la tapa, con luz)
    d.line((x0, y0 + h // 3 + 1, x0 + w - 1, y0 + h // 3 + 1), fill=(186, 194, 204))                 # (su canto)
    d.line((x0, y0 + h - 1, x0 + w - 1, y0 + h - 1), fill=(70, 78, 92))                              # (mas oscuro abajo)
    d.rectangle((x0 - 1, y0 - 1, x0 + w, y0 + h), outline=(48, 54, 66))                              # (contorno, con las esquinas
    for cx_, cy_ in ((x0 - 1, y0 - 1), (x0 + w, y0 - 1), (x0 - 1, y0 + h), (x0 + w, y0 + h)): d.point((cx_, cy_), fill=(0, 0, 0, 0))   #   redondeadas, como B/N)
    for cx_, cy_ in ((x0, y0), (x0 + w - 1, y0), (x0, y0 + h - 1), (x0 + w - 1, y0 + h - 1)): d.point((cx_, cy_), fill=(48, 54, 66))
    d.point((x0 + w - 3, y0 + 1), fill=(120, 230, 150)); d.point((x0 + w - 4, y0 + 1), fill=(70, 160, 100))   # (la luz verde)
    d.ellipse((x0 + 1, y0 + h // 2 - 1, x0 + 4, y0 + h // 2 + 2), fill=(60, 130, 160), outline=(40, 70, 90))   # (la lente)
    d.point((x0 + 2, y0 + h // 2), fill=(190, 235, 245))

def cloth(d, img):                                                             # el traje doblado: tres pliegues en 3/4, plateado con reflejos
    o = (74, 88, 112)
    d.polygon([(3, 13), (19, 11), (21, 15), (5, 17)], fill=(170, 186, 204), outline=o)               # (el pliegue de arriba, con luz)
    d.polygon([(5, 17), (21, 15), (21, 18), (5, 20)], fill=(120, 138, 162), outline=o)               # (su cara de delante)
    d.polygon([(4, 20), (20, 18), (20, 21), (4, 22)], fill=(98, 114, 140), outline=o)                # (el de debajo, en sombra)
    for k, (x, y) in enumerate(((7, 14), (11, 13), (15, 13))):                                       # (reflejos en diagonal)
        d.line((x, y + 1, x + 2, y), fill=(222, 234, 244))
    d.line((6, 18), fill=None) if False else None
    px = img.load()                                                            # (zonas casi transparentes: se ve lo de detras, como el camuflaje)
    for x, y in ((9, 15), (10, 15), (14, 16), (15, 16), (12, 19), (13, 19)):
        r, g, b, a = px[x, y]; px[x, y] = (r, g, b, 120)

def glow(img):                                                                 # el brillo de la distorsion: un halo de puntos alrededor de lo dibujado
    a = img.split()[3]; px = img.load(); out = img.copy(); po = out.load()
    for y in range(24):
        for x in range(24):
            if px[x, y][3]: continue
            d1 = any(0 <= x + dx < 24 and 0 <= y + dy < 24 and px[x + dx, y + dy][3] > 200 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            d2 = any(0 <= x + dx < 24 and 0 <= y + dy < 24 and px[x + dx, y + dy][3] > 200 for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
            if d1 and (x + y) % 2 == 0: po[x, y] = (170, 226, 242, 210)                       # (un halo de puntos, el aire que se dobla)
            elif d2 and not d1 and (x * 3 + y * 5) % 5 == 0: po[x, y] = (200, 238, 248, 150)
    return out

def icon(v):
    img = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if v == "A": unit(d, 6, 8); img = glow(img)
    elif v == "B": cloth(d, img)
    else: cloth(d, img); unit(d, 8, 6, 0.75)
    return img

if __name__ == "__main__":
    os.makedirs("work/iconos", exist_ok=True)
    out = Image.new("RGBA", (3 * (24 * 6 + 20), 24 * 6 + 40), (232, 236, 240, 255))
    for i, v in enumerate("ABC"):
        im = icon(v); im.resize((48, 48), Image.NEAREST).save(f"work/iconos/camuflaje_{v}.png")
        bg = Image.new("RGBA", (24, 24), (200, 210, 220, 255)); bg.alpha_composite(im)
        out.alpha_composite(bg.resize((144, 144), Image.NEAREST), (i * 164 + 10, 10))
        ImageDraw.Draw(out).text((i * 164 + 75, 160), v, fill=(30, 30, 30))
    out.save("work/capturas/icono_camuflaje.png")
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]
        icon(v).resize((48, 48), Image.NEAREST).save("game/Graphics/Items/OPTICALCAMO.png")
        print(f"instalado: Graphics/Items/OPTICALCAMO.png ({v})")
