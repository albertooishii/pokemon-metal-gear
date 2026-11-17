#!/usr/bin/env python3
"""El contenedor que Vulcan Raven empuja en su minijuego (el autor: en los radares de MGS1 se ven girados 45 grados, tapando el paso entre dos
pasillos; los montones de alli son de dos alturas, los nuestros de una, asi que el del monton deja su hueco: almacen_raven.pile, missing):
uno de los del almacen (almacen_raven.py: 3 casillas de largo, 1,5 de ancho y 2 de alto, gris azulado), girado en el suelo un angulo
cualquiera y visto en 3/4 como todo (tapa con luz, caras en sombra, su sombra en el suelo), con sus mismos detalles: en la tapa, el panel
de nervios, la placa y las cantoneras; de lado, la chapa acanalada, la placa con su letrero y el oxido; en la punta, sus puertas con las
barras de cierre; escarcha en los cantos. Al girar, su fondo se acorta y su cara baja un poco (a 45 grados: si no, parece mas alto).
Uso: PYTHONPATH=tools/pilfix python3 tools/contenedor_girado.py [--install] (vista previa en work/capturas/contenedor_girado.png;
con --install, sus fotogramas girando a Graphics/Pictures/raven_contenedor: los de 0, 15, 30 y 45 grados y luego los de -15 a -45)"""
import sys, math
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from sotano import hexc, lerp
import almacen_raven as ar
import montacargas as mc

L, W, H = ar.CW, ar.CH, ar.FH            # largo, ancho (su tapa) y alto (su cara), en px de arte: los de los montones
SQUASH, LOWER = 0.8, 4                   # (lo que se acorta su fondo y lo que baja su cara a 45 grados: si no, parece mas alto que los demas)
TOP, PAN, RL, RD, FACE, FHL, FSH, POST, OUT = ar.PALS["B"][0]
S, CX, CY = 112, 56, 76                  # el lienzo y el centro de su base en el

def draw(angle, shadow=True, seed=0):
    """el contenedor girado angle grados (0: horizontal, como los de los montones). Devuelve la imagen (S x S; el centro de su base en CX, CY)"""
    a = math.radians(angle); k45 = math.sin(2 * a) ** 2; sq = 1 - (1 - SQUASH) * k45; H = round(ar.FH - LOWER * k45)
    def P(u, v, h=0):                                                   # (u a lo largo, v a lo ancho, h de alto) -> pantalla
        x, z = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        return (CX + x, CY + z * sq - h)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = lambda c: (hexc(c) if isinstance(c, str) else tuple(c)) + (255,)
    poly = lambda pts, c: d.polygon(pts, fill=col(c))
    line = lambda pts, c: d.line(pts, fill=col(c))
    corners = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]
    if shadow:                                                          # su sombra, justo debajo
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon([(x, y + 4) for x, y in (P(u, v) for u, v in corners)], fill=(8, 12, 22, 100)); im.alpha_composite(sh)
    r = np.random.default_rng(seed)
    for i in range(4):                                                  # las caras que miran hacia abajo (hacia quien mira): las que, recorridas
        (u0, v0), (u1, v1) = corners[i], corners[(i + 1) % 4]           #   en este orden, van hacia la izquierda
        p, q = P(u0, v0), P(u1, v1)
        if q[0] >= p[0] - 0.01: continue
        long_side = abs(v1 - v0) < 0.01
        n = int(round(abs(q[0] - p[0]))) or 1
        top_c = lerp(FACE, FSH, 0.15 if long_side else 0.45)            # (la punta, con las puertas, mas en sombra)
        bot_c = tuple(int(c * 0.72) for c in top_c)
        for k in range(n + 1):                                          # de columna en columna (la cara es vertical): mas oscura hacia el suelo
            f = k / n; x = round(p[0] + (q[0] - p[0]) * f); yb = round(p[1] + (q[1] - p[1]) * f)
            for yy in range(yb - H, yb):
                fy = (yy - (yb - H)) / H
                c = tuple(int(a_ * (1 - fy) + b_ * fy) for a_, b_ in zip(top_c, bot_c))
                if long_side and k % 3 == 1: c = tuple(min(255, v + 14) for v in c)   # la chapa acanalada
                elif long_side and k % 3 == 0: c = tuple(int(v * 0.86) for v in c)
                if not long_side and k in (n // 4, 3 * n // 4) and yb - H + 3 <= yy < yb - 3: c = hexc(POST)   # las barras de cierre
                if not long_side and k == n // 2: c = hexc(OUT)          # (entre las dos hojas)
                im.putpixel((x, yy), c + (255,))
        Fp = lambda t, h: (round(p[0] + (q[0] - p[0]) * t), round(p[1] + (q[1] - p[1]) * t - h))   # (un punto de la cara)
        line([Fp(0, 1), Fp(1, 1)], POST); line([Fp(0, 2), Fp(1, 2)], POST)   # el larguero de abajo y,
        line([Fp(0, H - 1), Fp(1, H - 1)], RL); line([Fp(0, H - 3), Fp(1, H - 3)], RD)   #   arriba, el canto con luz y el larguero
        line([Fp(0, H), Fp(1, H)], mc.ICE[0])                           # (escarcha en el canto)
        for t in (0, 1): line([Fp(t, 0), Fp(t, H)], POST)               # los postes de las esquinas
        if long_side:                                                   # la placa con su letrero y el oxido de abajo
            t0, t1 = 0.18, 0.18 + 12 / L
            poly([Fp(t0, H - 8), Fp(t1, H - 8), Fp(t1, H - 15), Fp(t0, H - 15)], "#c3cbc8")
            line([Fp(t0 + 0.04, H - 10), Fp(t1 - 0.04, H - 10)], "#59625f"); line([Fp(t0 + 0.04, H - 12), Fp(t0 + 0.13, H - 12)], "#59625f")
            for _ in range(6):
                t = r.uniform(0.1, 0.9); Lr = int(r.integers(3, 8)); line([Fp(t, 3), Fp(t, 3 + Lr)], "#7a6553")
    T = lambda u, v: P(u, v, H)                                         # la tapa, con luz
    poly([T(u, v) for u, v in corners], TOP)
    poly([T(u, v) for u, v in ((-L / 2 + 4, -W / 2 + 4), (L / 2 - 4, -W / 2 + 4), (L / 2 - 4, W / 2 - 4), (-L / 2 + 4, W / 2 - 4))], PAN)
    for u in range(-L // 2 + 6, L // 2 - 5, 4): line([T(u, -W / 2 + 6), T(u, W / 2 - 6)], RL)   # sus nervios
    poly([T(u, v) for u, v in ((-7, -4), (7, -4), (7, 4), (-7, 4))], TOP)   # su placa en relieve
    line([T(-4, 0), T(4, 0)], RD)
    for su in (-1, 1):                                                  # las cantoneras
        for sv in (-1, 1):
            uc, vc = su * (L / 2 - 3), sv * (W / 2 - 2.5)
            poly([T(uc - 2, vc - 1.5), T(uc + 2, vc - 1.5), T(uc + 2, vc + 1.5), T(uc - 2, vc + 1.5)], RD)
    tc = [T(u, v) for u, v in corners]
    for i in range(4):                                                  # sus cantos: con luz (y escarcha) los de detras, en sombra los de delante
        p, q = tc[i], tc[(i + 1) % 4]
        line([p, q], mc.ICE[1] if q[0] > p[0] else RD)
    a_ = np.asarray(im).copy(); body = a_[..., 3] == 255                 # el contorno, en el tono oscuro del propio contenedor (nada negro)
    a_[body & ~ndimage.binary_erosion(body)] = hexc(OUT) + (255,)
    return Image.fromarray(a_)

ANGLES = (0, 15, 30, 45)                 # (los fotogramas del giro: Graphics/Pictures/raven_contenedor, los de 45 y luego los de -45)

def footprint(angle, cx, cy):
    """lo que ocupa en el suelo, girado angle grados con el centro de su base en (cx, cy) px: sus cuatro esquinas"""
    a = math.radians(angle); sq = 1 - (1 - SQUASH) * math.sin(2 * a) ** 2
    return [(cx + u * math.cos(a) - v * math.sin(a), cy + (u * math.sin(a) + v * math.cos(a)) * sq)
            for u, v in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))]

def inside(pt, poly):                                                   # (un punto dentro de un cuadrilatero convexo)
    s = [((b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])) for a, b in zip(poly, poly[1:] + poly[:1])]
    return all(v >= 0 for v in s) or all(v <= 0 for v in s)

if __name__ == "__main__" and "--install" in sys.argv:
    sheet = Image.new("RGBA", (S * 2 * len(ANGLES) * 2, S * 2), (0, 0, 0, 0))
    for i, ang in enumerate([a for a in ANGLES] + [-a for a in ANGLES]):
        sheet.alpha_composite(draw(ang).resize((S * 2, S * 2), Image.NEAREST), (i * S * 2, 0))
    sheet.save("game/Graphics/Pictures/raven_contenedor.png"); print("instalada game/Graphics/Pictures/raven_contenedor.png")
elif __name__ == "__main__":
    from PIL import ImageFont
    from sotano import Floor, A, cells
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    tiles = []
    for name, ang, miss in (("A: girado 45°", 45, 1), ("B: girado -45°", -45, 0)):
        F = Floor(14, 12); F.paint(cells(0, 0, 13, 11), ar.ICE_SLAB)
        ar.pile(F, 4, 0, "B", seed=1, missing=miss); ar.pile(F, 4, 8, "B", seed=2)
        X = (4 + 3 * miss) * A + ar.CW // 2                             # (el que falta, girado en el hueco de debajo de su monton)
        F.obj.alpha_composite(draw(ang), (X - CX, 6 * A + 8 - CY))
        tiles.append((name, mc.flat(F)))
    strip = Image.new("RGBA", (5 * S, S), (0, 0, 0, 0))
    for i, ang in enumerate((0, 12, 24, 36, 45)): strip.alpha_composite(draw(ang), (i * S, 0))
    w, h = tiles[0][1].width * 3, tiles[0][1].height * 3
    out = Image.new("RGB", (max(2 * w + 20, strip.width * 3), h + 40 + strip.height * 3 + 50), (22, 26, 30)); dd = ImageDraw.Draw(out)
    for i, (name, im) in enumerate(tiles):
        dd.text((i * (w + 20) + 8, 8), name, fill=(240, 240, 240), font=f); out.paste(im.resize((w, h), Image.NEAREST), (i * (w + 20), 36))
    dd.text((8, h + 48), "Al empujarlo: de horizontal a girado", fill=(240, 240, 240), font=f)
    bg = Image.new("RGBA", strip.size, (110, 125, 133, 255)); bg.alpha_composite(strip)
    out.paste(bg.convert("RGB").resize((strip.width * 3, strip.height * 3), Image.NEAREST), (0, h + 80))
    out.save("work/capturas/contenedor_girado.png"); print("work/capturas/contenedor_girado.png")
