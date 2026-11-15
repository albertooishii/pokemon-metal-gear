#!/usr/bin/env python3
"""La compuerta del Canon (MGS1): persiana de acero en un marco con rayas de aviso y su lector de tarjetas a la derecha,
abriendose en k/4 (sube la persiana y por el hueco se ve lo de detras: oscuro, con el suelo de alli asomando abajo). La
pintan hangar_blocks.py (desde el Hangar, --puerta=1..4), carga_blocks.py (desde la puerta de carga) y canon_blocks.py
(la del almacen de cabezas nucleares). gate_swaps la deja cerrada en un Floor y da sus fotogramas abriendose, para que los
eventos la abran cambiando casillas (MGTiles.swap; gate_frames de tools/evlib.rb)."""

def lerp(c0, c1, f):
    h = lambda c: tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(a * (1 - f) + b * f) for a, b in zip(h(c0), h(c1)))

# R(x0, y0, x1, y1, color) y d (ImageDraw) del lienzo; C: color con alfa; floor: (losa, canto, junta) del suelo de detras
def draw_gate(R, d, C, cx0, cx1, cy1, k, floor=("#3b454a", "#56616a", "#2f383d")):
    cy0 = cy1 - 34
    R(cx0 - 4, cy0 - 4, cx1 + 4, cy1, "#262d33")
    for xx in range(cx0 - 4, cx1 + 4):                                                            # marco con rayas de aviso
        for yy in range(cy0 - 4, cy0):
            d.point((xx, yy), fill=C("#a8913e" if ((xx + yy) // 4) % 2 == 0 else "#1c2026"))
    sy1 = cy0 + round((cy1 - cy0) * (1 - k / 4))                                                # donde acaba la persiana (sube al abrirse)
    if k:                                                                                         # por el hueco: oscuro (como las puertas
        for i, yy in enumerate(range(cy0, cy1)):                                                  # del juego), con el suelo de detras
            R(cx0, yy, cx1, yy + 1, lerp("#101418", "#283036", i / (cy1 - cy0 - 1)))                 # asomando abajo
        R(cx0, cy1 - 7, cx1, cy1, floor[0]); R(cx0, cy1 - 7, cx1, cy1 - 6, floor[1])
        for xx in range(cx0 + 16, cx1, 32): R(xx, cy1 - 6, xx + 1, cy1, floor[2])               # (juntas de sus losas)
    for i, yy in enumerate(range(cy0, sy1)): R(cx0, yy, cx1, yy + 1, lerp("#5d6873", "#3e4851", (i + cy1 - sy1) / (cy1 - cy0 - 1)))   # persiana
    for yy in range(sy1 - 30, sy1 - 1, 5):
        if yy >= cy0: R(cx0 + 2, yy, cx1 - 2, yy + 1, "#2f373e"); R(cx0 + 2, yy + 1, cx1 - 2, yy + 2, "#6d7883")
    if sy1 > cy0: R(cx0, sy1 - 3, cx1, sy1, "#20262b")                                          # su canto de abajo
    if k and sy1 < cy1: R(cx0, sy1, cx1, min(cy1, sy1 + 3), (8, 12, 22, 110))                    # y su sombra en el hueco
    R(cx1 + 6, cy0 + 8, cx1 + 12, cy0 + 18, "#26323e"); R(cx1 + 7, cy0 + 10, cx1 + 11, cy0 + 12, "#6fd08a" if k else "#e35548")   # lector: verde, abierta

# la puerta corredera del montacargas (MGS1, entre el alto horno y la sala del montacargas: referencias/montacargas_puerta_mgs1_a/b.webp):
# dos hojas de acero oscuro con sus nervios y las cruces que forman un rombo entre las dos, que se abren desde el centro (k/4: cada hoja se
# mete tras su jamba); jambas con rayas grises y negras y el dintel (encima, las luces del ascensor: sotano.lift_lamps). Por el hueco, como
# la de persiana
def _leaf(R, x0, x1, y0, y1, outer_left):
    for i, yy in enumerate(range(y0, y1)): R(x0, yy, x1, yy + 1, lerp("#3a4654", "#29323c", i / (y1 - y0 - 1)))
    for yy in range(y0 + 6, y1 - 3, 8): R(x0 + 2, yy, x1 - 2, yy + 1, "#222a32"); R(x0 + 2, yy + 1, x1 - 2, yy + 2, "#46525f")   # nervios
    ym, xo, xi = (y0 + y1) // 2, (x0 + 3) if outer_left else (x1 - 4), (x1 - 6) if outer_left else (x0 + 5)
    for (xa, ya, xb, yb) in ((xi, y0 + 3, xo, ym), (xo, ym, xi, y1 - 4)):   # las cruces: del canto de dentro, arriba y abajo, al de fuera
        n = max(abs(xb - xa), abs(yb - ya))
        for t in range(n + 1):
            xx, yy = round(xa + (xb - xa) * t / n), round(ya + (yb - ya) * t / n)
            R(xx - 1, yy - 1, xx + 2, yy + 2, "#3e4955"); R(xx - 1, yy - 2, xx + 2, yy - 1, "#5b6773"); R(xx - 1, yy + 2, xx + 2, yy + 3, "#1d242b")
    R(x0, y0, x1, y0 + 1, "#5d6a77"); R(x0, y1 - 1, x1, y1, "#1d242b")
    si = x1 - 5 if outer_left else x0                                   # el larguero de dentro (el centro de la puerta) y el de fuera
    R(si, y0, si + 5, y1, "#46525e"); R(si, y0, si + 1, y1, "#6a7884"); R(si + 4, y0, si + 5, y1, "#232b33")
    so = x0 if outer_left else x1 - 2
    R(so, y0, so + 2, y1, "#232b33")

def draw_slide_gate(R, d, C, cx0, cx1, cy1, k, floor=("#3b454a", "#56616a", "#2f383d"), h=46):
    cy0 = cy1 - h
    for xx in list(range(cx0 - 7, cx0 - 1)) + list(range(cx1 + 1, cx1 + 7)):   # jambas con rayas grises y negras (las del original)
        for yy in range(cy0 - 6, cy1):
            d.point((xx, yy), fill=C("#5f6a73" if ((xx - yy) // 4) % 2 == 0 else "#1c2026"))
    R(cx0 - 2, cy0 - 6, cx0, cy1, "#2a3137"); R(cx1, cy0 - 6, cx1 + 2, cy1, "#2a3137")
    R(cx0 - 7, cy0 - 7, cx1 + 7, cy0 - 1, "#2f383e"); R(cx0 - 7, cy0 - 7, cx1 + 7, cy0 - 6, "#6f7d86"); R(cx0 - 7, cy0 - 2, cx1 + 7, cy0 - 1, "#1c2328")   # dintel
    if k:                                                                                         # por el hueco: oscuro, con el suelo de detras
        for i, yy in enumerate(range(cy0, cy1)): R(cx0, yy, cx1, yy + 1, lerp("#101418", "#283036", i / (cy1 - cy0 - 1)))   #   asomando abajo
        R(cx0, cy1 - 7, cx1, cy1, floor[0]); R(cx0, cy1 - 7, cx1, cy1 - 6, floor[1])
        for xx in range(cx0 + 16, cx1, 32): R(xx, cy1 - 6, xx + 1, cy1, floor[2])
    half, off = (cx1 - cx0) // 2, round((cx1 - cx0) // 2 * k / 4)
    if off < half:                                                                                # las hojas, cada una tras su jamba (lo que
        def clip(x0, y0, x1, y1, c, lo, hi):                                                      #   sale del hueco no se pinta)
            if min(x1, hi) > max(x0, lo): R(max(x0, lo), y0, min(x1, hi), y1, c)
        _leaf(lambda a, b, c_, e, col: clip(a, b, c_, e, col, cx0, cx0 + half), cx0 - off, cx0 + half - off, cy0, cy1, True)
        _leaf(lambda a, b, c_, e, col: clip(a, b, c_, e, col, cx0 + half, cx1), cx0 + half + off, cx1 + off, cy0, cy1, False)
        if not off: R(cx0 + half - 1, cy0 + h // 2 - 2, cx0 + half + 1, cy0 + h // 2 + 2, "#141a1f")   # (la cerradura, en medio)
    R(cx0, cy0, cx1, cy0 + 3, (8, 12, 22, 110))                                                   # sombra del dintel

# en la capa de objetos de un Floor (sotano.py): la compuerta cerrada y, de cada fotograma abriendose (1..4), las baldosas
# de sus casillas (para Floor.save(swaps=...): "gate<k>_<x>_<y>"); draw: la de persiana (draw_gate) o la corredera (draw_slide_gate)
def gate_swaps(F, cx0, cx1, cy1, cells, floor=("#3b454a", "#56616a", "#2f383d"), draw=None):
    import numpy as np
    from PIL import ImageDraw
    A = F.AW // F.W
    draw = draw or draw_gate
    before = F.obj.copy(); frames = []
    for k in (1, 2, 3, 4):
        F.obj = before.copy(); F.d = ImageDraw.Draw(F.obj)
        draw(F.R, F.d, F.C, cx0, cx1, cy1, k, floor); frames.append(np.asarray(F.obj).copy())
    F.obj = before; F.d = ImageDraw.Draw(F.obj)
    draw(F.R, F.d, F.C, cx0, cx1, cy1, 0, floor)
    return {f"gate{k}_{x}_{y}": (x, y, fr[y * A:(y + 1) * A, x * A:(x + 1) * A]) for k, fr in enumerate(frames, 1) for x, y in sorted(cells)}

# la compuerta abierta como la salida de un interior de Pokemon (la de la puerta de carga en el Canon, la del Canon en el
# almacen): hueco oscuro de gx0 a gx1 en la fila de px gy (su casilla), con sus jambas, y el felpudo de rayas de aviso delante
def exit_gap(R, d, C, gx0, gx1, gy, A=16):
    for k, yy in enumerate(range(gy, gy + A)): R(gx0, yy, gx1, yy + 1, lerp("#2b3338", "#0d1116", k / (A - 1)))
    R(gx0 - 3, gy, gx0, gy + A, "#3c464d"); R(gx1, gy, gx1 + 3, gy + A, "#3c464d")
    for xx in range(gx0, gx1):
        for yy in range(gy - 7, gy): d.point((xx, yy), fill=C("#9c8740" if ((xx + yy) // 4) % 2 == 0 else "#2a2e2c"))
    R(gx0, gy - 8, gx1, gy - 7, "#6b777c")
