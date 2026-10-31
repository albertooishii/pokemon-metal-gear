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

# en la capa de objetos de un Floor (sotano.py): la compuerta cerrada y, de cada fotograma abriendose (1..4), las baldosas
# de sus casillas (para Floor.save(swaps=...): "gate<k>_<x>_<y>")
def gate_swaps(F, cx0, cx1, cy1, cells, floor=("#3b454a", "#56616a", "#2f383d")):
    import numpy as np
    from PIL import ImageDraw
    A = F.AW // F.W
    before = F.obj.copy(); frames = []
    for k in (1, 2, 3, 4):
        F.obj = before.copy(); F.d = ImageDraw.Draw(F.obj)
        draw_gate(F.R, F.d, F.C, cx0, cx1, cy1, k, floor); frames.append(np.asarray(F.obj).copy())
    F.obj = before; F.d = ImageDraw.Draw(F.obj)
    draw_gate(F.R, F.d, F.C, cx0, cx1, cy1, 0, floor)
    return {f"gate{k}_{x}_{y}": (x, y, fr[y * A:(y + 1) * A, x * A:(x + 1) * A]) for k, fr in enumerate(frames, 1) for x, y in sorted(cells)}

# la compuerta abierta como la salida de un interior de Pokemon (la de la puerta de carga en el Canon, la del Canon en el
# almacen): hueco oscuro de gx0 a gx1 en la fila de px gy (su casilla), con sus jambas, y el felpudo de rayas de aviso delante
def exit_gap(R, d, C, gx0, gx1, gy, A=16):
    for k, yy in enumerate(range(gy, gy + A)): R(gx0, yy, gx1, yy + 1, lerp("#2b3338", "#0d1116", k / (A - 1)))
    R(gx0 - 3, gy, gx0, gy + A, "#3c464d"); R(gx1, gy, gx1 + 3, gy + A, "#3c464d")
    for xx in range(gx0, gx1):
        for yy in range(gy - 7, gy): d.point((xx, yy), fill=C("#9c8740" if ((xx + yy) // 4) % 2 == 0 else "#2a2e2c"))
    R(gx0, gy - 8, gx1, gy - 7, "#6b777c")
