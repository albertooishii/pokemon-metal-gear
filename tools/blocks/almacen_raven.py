#!/usr/bin/env python3
"""Piezas del almacen de Vulcan Raven (MGS1, tras el montacargas; boceto: work/planos/almacen_raven_plano.py): el suelo helado de losas
grandes y los montones de 4 contenedores (2x2, horizontales; referencias/almacen_raven_mgs1_a/b.webp y almacen_raven_tts.webp: chapa
acanalada con sus postes y largueros, tapas con su panel de nervios, alguna placa, oxido abajo y escarcha).
Uso (vista previa de las variantes): PYTHONPATH=tools/pilfix python3 tools/blocks/almacen_raven.py -> work/capturas/raven_contenedores.png"""
import sys
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sotano import Floor, A, cells, hexc, lerp, ramp, periodic, rng
from paintlib import dither_levels
import montacargas as mc

CW, CH, FH = 3 * A, 24, 2 * A           # un contenedor: 3 casillas de ancho y 1,5 de fondo (su tapa); su cara, 2 filas (un monton: 6x5)

# el suelo: losas grandes de 2x2 casillas, de hormigon frio, limpio, con escarcha a parches (como el piso 3)
P = 128
ICE_SLAB = ramp("#7c8990", "#808d94", "#849198", "#88959c")[dither_levels(0.3 + periodic(P, 91, ((14, 1.0), (4, 0.25))) * 0.45, 4, 0.25)].copy()
for g in (0, 32, 64, 96):
    ICE_SLAB[:, g] = hexc("#5e6a71"); ICE_SLAB[g, :] = hexc("#5e6a71"); ICE_SLAB[1:, g + 1] = hexc("#98a5ac"); ICE_SLAB[g + 1, 1:] = hexc("#98a5ac")

# los colores de cada variante: (tapa, panel de la tapa, nervio claro, nervio oscuro, cara, nervio claro de la cara, oscuro, poste, contorno)
PALS = {
    "A": [("#aab4af", "#9da8a2", "#b7c1bc", "#8a958f", "#6c7772", "#7d8883", "#5a645f", "#56605b", "#3d4642")],          # gris verdoso (Twin Snakes)
    "B": [("#a8b6bf", "#9aa8b2", "#b6c3cb", "#8795a0", "#66757f", "#788792", "#56646e", "#525f69", "#3b4650")],          # gris azulado
    "C": [("#aab4af", "#9da8a2", "#b7c1bc", "#8a958f", "#6c7772", "#7d8883", "#5a645f", "#56605b", "#3d4642"),          # cada uno de un tono:
          ("#a9b0a0", "#9ca393", "#b6bdab", "#8a917f", "#6d7462", "#7e8572", "#5b6251", "#575e4d", "#3e4436"),          #   gris, oliva,
          ("#a8b6bf", "#9aa8b2", "#b6c3cb", "#8795a0", "#66757f", "#788792", "#56646e", "#525f69", "#3b4650"),          #   azulado y
          ("#b0aaa2", "#a39d95", "#bdb7af", "#918b83", "#74695f", "#857a70", "#61574e", "#5c534a", "#423a33")],         #   oxido apagado
}

def lid(R, X, Y, p, plate, seed):
    """la tapa de un contenedor (X, Y: su esquina, px): el borde con luz arriba y a la izquierda, el panel hundido con sus nervios y, si
    plate, una placa en relieve en medio; escarcha a motas, mas en el borde de arriba"""
    top, pan, rl, rd = p[0], p[1], p[2], p[3]
    R(X, Y, X + CW, Y + CH, top)
    R(X, Y, X + CW, Y + 2, mc.ICE[1]); R(X, Y, X + 1, Y + CH, rl); R(X + CW - 1, Y, X + CW, Y + CH, rd); R(X, Y + CH - 2, X + CW, Y + CH, rd)
    R(X + 4, Y + 4, X + CW - 4, Y + CH - 4, pan)                       # el panel, hundido: su canto de arriba en sombra, el de abajo con luz
    R(X + 4, Y + 4, X + CW - 4, Y + 5, rd); R(X + 4, Y + CH - 5, X + CW - 4, Y + CH - 4, rl)
    for xx in range(X + 6, X + CW - 5, 4): R(xx, Y + 6, xx + 1, Y + CH - 6, rl); R(xx + 1, Y + 6, xx + 2, Y + CH - 6, rd)   # sus nervios
    if plate:
        px, py = X + CW // 2 - 7, Y + CH // 2 - 4
        R(px, py, px + 14, py + 8, top); R(px, py, px + 14, py + 1, rl); R(px, py + 7, px + 14, py + 8, rd); R(px + 3, py + 3, px + 11, py + 5, rd)
    for cx, cy in ((X + 1, Y + 2), (X + CW - 5, Y + 2), (X + 1, Y + CH - 5), (X + CW - 5, Y + CH - 5)):   # las cantoneras de las esquinas
        R(cx, cy, cx + 4, cy + 3, rd); R(cx, cy, cx + 4, cy + 1, rl); R(cx + 1, cy + 1, cx + 3, cy + 2, p[8])
    r = rng(seed)
    for _ in range(9):
        x, y = X + int(r.integers(1, CW - 1)), Y + int(r.integers(2, CH - 2)) if r.random() < 0.6 else Y + 2
        R(x, y, x + 1, y + 1, mc.ICE[0])

def face(R, X, Y, p, mark, rust, seed):
    """la cara de un contenedor (la larga, que mira hacia abajo): el canto con luz, el larguero de arriba, la chapa acanalada mas oscura
    hacia abajo, los postes de las esquinas, el larguero de abajo y, si toca, una placa (mark) y oxido abajo (rust)"""
    base, hl, sh, post = p[4], p[5], p[6], p[7]
    for k, yy in enumerate(range(Y, Y + FH)): R(X, yy, X + CW, yy + 1, lerp(base, sh, k / (FH - 1) * 0.55))
    for xx in range(X + 5, X + CW - 5, 3):                             # la chapa acanalada
        R(xx, Y + 5, xx + 1, Y + FH - 4, lerp(hl, base, 0.2)); R(xx + 2, Y + 5, xx + 3, Y + FH - 4, sh)
    R(X, Y, X + CW, Y + 1, mc.ICE[0]); R(X, Y + 1, X + CW, Y + 2, p[2])    # el canto, con luz (y escarcha)
    R(X, Y + 2, X + CW, Y + 5, p[3]); R(X, Y + 4, X + CW, Y + 5, sh)        # el larguero de arriba
    R(X, Y + FH - 4, X + CW, Y + FH, post); R(X, Y + FH - 4, X + CW, Y + FH - 3, hl)   # y el de abajo
    for px_ in (X, X + CW - 4):                                         # los postes de las esquinas
        R(px_, Y + 2, px_ + 4, Y + FH, post); R(px_, Y + 2, px_ + 1, Y + FH, hl); R(px_ + 3, Y + 2, px_ + 4, Y + FH, p[8])
    for px_ in (X, X + CW - 4):                                         # y sus cantoneras abajo
        R(px_, Y + FH - 4, px_ + 4, Y + FH, p[8]); R(px_ + 1, Y + FH - 3, px_ + 3, Y + FH - 2, sh)
    if mark:                                                            # una placa con su letrero
        R(X + 8, Y + 8, X + 20, Y + 15, "#c3cbc8"); R(X + 8, Y + 15, X + 20, Y + 16, sh); R(X + 10, Y + 10, X + 18, Y + 11, "#59625f"); R(X + 10, Y + 12, X + 15, Y + 13, "#59625f")
    r = rng(seed)
    if rust:                                                            # oxido abajo: manchas apagadas que bajan de los nervios
        for _ in range(7):
            x = X + int(r.integers(5, CW - 6)); L = int(r.integers(3, 9))
            R(x, Y + FH - 4 - L, x + 1, Y + FH - 4, "#7a6553"); R(x + 1, Y + FH - 3 - L // 2, x + 2, Y + FH - 4, "#6a5646")
    for _ in range(3):                                                  # carambanitos bajo el larguero
        x = X + int(r.integers(6, CW - 6)); R(x, Y + 5, x + 1, Y + 5 + int(r.integers(1, 3)), mc.ICE[1])

def pile(F, x, y, pal, seed=0):
    """un monton de 4 contenedores (x, y: la casilla de arriba a la izquierda de su tapa): 2 de ancho por 2 de fondo, la tapa de 3 filas y la
    cara de 2; su sombra en el suelo justo debajo. Bloquea su base (las 3 filas de abajo, tan honda como su tapa) y las 2 de arriba tapan a
    quien pasa por detras"""
    R = F.R; X0, Y0 = x * A, y * A; pals = PALS[pal]
    r = rng(seed)
    for j in range(2):                                                  # (de atras a delante)
        for i in range(2):
            p = pals[(i + 2 * j + seed) % len(pals)]
            lid(R, X0 + i * CW, Y0 + j * CH, p, plate=bool(r.random() < 0.4), seed=seed * 10 + i + 2 * j)
    for i in range(2):
        p = pals[(i + 2 + seed) % len(pals)]
        face(R, X0 + i * CW, Y0 + 2 * CH, p, mark=(i == (seed % 2)), rust=bool(r.random() < 0.6), seed=seed * 10 + i)
    o = pals[0][8]                                                      # el contorno, en el tono oscuro del propio contenedor
    F.d.rectangle((X0, Y0, X0 + 2 * CW - 1, Y0 + 2 * CH + FH - 1), outline=F.C(o))
    F.R(X0 + CW - 1, Y0, X0 + CW + 1, Y0 + 2 * CH, o); F.R(X0, Y0 + CH - 1, X0 + 2 * CW, Y0 + CH, o)   # (las juntas entre tapas)
    F.R(X0 + CW - 1, Y0 + 2 * CH, X0 + CW + 1, Y0 + 2 * CH + FH, o)
    F.shadow(X0, Y0 + 2 * CH + FH, X0 + 2 * CW)
    F.blocked |= cells(x, y + 2, x + 5, y + 4); F.high |= cells(x, y, x + 5, y + 1)

if __name__ == "__main__":
    F = Floor(22, 10)
    walk = cells(0, 0, 21, 9); F.paint(walk, ICE_SLAB)
    mc.frost(F, walk, k=0.0)                                            # (solo las motas de escarcha del suelo; los carambanos del canto, fuera)
    F.obj = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0)); F.d = ImageDraw.Draw(F.obj)
    for n, (pal, x) in enumerate((("A", 1), ("B", 8), ("C", 15))): pile(F, x, 2, pal, seed=n)
    sn = Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA"); sn = sn.crop((0, 0, sn.width // 4, sn.height // 4))
    sn = sn.resize((sn.width // 2, sn.height // 2), Image.NEAREST)
    for x in (3, 10, 17): F.obj.alpha_composite(sn, (x * A + 8 - sn.width // 2, 9 * A - sn.height + 2))   # (Snake, para ver el tamano)
    im = mc.flat(F).resize((F.AW * 3, F.AH * 3), Image.NEAREST)
    out = Image.new("RGB", (im.width, im.height + 44), (22, 26, 30)); out.paste(im, (0, 44)); d = ImageDraw.Draw(out)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    for t, x in (("A: gris verdoso", 1), ("B: gris azulado", 8), ("C: cada uno de un tono", 15)): d.text((x * A * 3, 10), t, fill=(240, 240, 240), font=f)
    out.save("work/capturas/raven_contenedores.png"); print("work/capturas/raven_contenedores.png")
