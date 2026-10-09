#!/usr/bin/env python3
"""La puerta de carga (MGS1, cap. 7): la camara estanca entre el Hangar de tanques y el Canon, con los bloques de los
sotanos (sotano.py). Un pasillo de acero con una compuerta en cada extremo: la del Canon al fondo (muro norte) y, abajo,
la del Hangar (del mismo ancho que se ve desde fuera), por la que se sale pulsando abajo desde el felpudo. Los rayos
infrarrojos y sus postes-emisores los pone infrarrojos.rb (se encienden y apagan a tres alturas); en el mapa, los
conductos de los sensores en el suelo de los rayos fijos y los railes del barredor, el rayo que avanza hacia la entrada.
Salida: work/blocks/carga_blocks.json, carga_points.json y vista previa. Uso: python3 tools/blocks/carga_blocks.py"""
import json
from sotano import Floor, A, SLAB, cells, OUT, lerp

W, H = 12, 18
FX0, FX1, FY0, FY1 = 2, 9, 4, 16                                                # suelo
GATE = (4, 7)                                                                   # compuerta del Canon (columnas), en el muro norte
EXIT = GATE                                                                     # salida al Hangar (columnas), en el muro sur: la
                                                                                #   misma compuerta que se ve desde el hangar (4 de ancho)
SWEEP = (5, 7)                                                                  # filas entre las que va y viene el barredor
BEAM_ROWS = (9, 11, 13, 15)                                                     # filas de los rayos fijos (infrarrojos.rb): con el
                                                                                #   barredor, las 5 trampas de MGS1, con una fila libre entre ellas y
                                                                                #   otra delante de la compuerta del Canon (la 4)

F = Floor(W, H)
walk = cells(FX0, FY0, FX1, FY1)
F.paint(walk | cells(EXIT[0], FY1 + 1, EXIT[1], FY1 + 1), SLAB)
F.walls([(FX0, FX1, 3, "steel", False)], set())                                # muro del fondo (sin tapa: es el exterior)
F.hcaps([(FX0, FX1, 0, False, False)])                                          # su grosor, por arriba
F.caps([(0, 1, 0, H - 1), (W - 2, W - 1, 0, H - 1)])                            # muros de los lados, vistos desde arriba
F.hcaps([(FX0, EXIT[0] - 1, H - 1, False, False), (EXIT[1] + 1, FX1, H - 1, False, False)])   # muro sur, con el hueco de la salida
R, d, C = F.R, F.d, F.C

# compuerta del Canon (como la del Hangar): persiana de acero con marco de rayas de aviso
cx0, cx1 = GATE[0] * A, (GATE[1] + 1) * A; cy1 = 4 * A; cy0 = cy1 - 36
R(cx0 - 4, cy0 - 4, cx1 + 4, cy1, "#262d33")
for xx in range(cx0 - 4, cx1 + 4):
    for yy in range(cy0 - 4, cy0):
        d.point((xx, yy), fill=C("#a8913e" if ((xx + yy) // 4) % 2 == 0 else "#1c2026"))
for k, yy in enumerate(range(cy0, cy1)): R(cx0, yy, cx1, yy + 1, lerp("#5d6873", "#3e4851", k / (cy1 - cy0 - 1)))
for yy in range(cy0 + 4, cy1 - 1, 5): R(cx0 + 2, yy, cx1 - 2, yy + 1, "#2f373e"); R(cx0 + 2, yy + 1, cx1 - 2, yy + 2, "#6d7883")
R(cx0, cy1 - 3, cx1, cy1, "#20262b")
for lx in (cx0 - 12, cx1 + 4): R(lx, cy0 - 2, lx + 8, cy0 + 4, "#2a3137"); R(lx + 2, cy0, lx + 6, cy0 + 2, "#e35548")   # pilotos rojos

# salida al Hangar: la otra compuerta, abierta (hueco oscuro en el muro sur, con su umbral de rayas)
ex0, ex1, ey = EXIT[0] * A, (EXIT[1] + 1) * A, (H - 1) * A
for k, yy in enumerate(range(ey, ey + A)): R(ex0, yy, ex1, yy + 1, lerp("#2b3338", "#0d1116", k / (A - 1)))
R(ex0 - 3, ey, ex0, ey + A, "#3c464d"); R(ex1, ey, ex1 + 3, ey + A, "#3c464d")
for xx in range(ex0, ex1):                                                      # felpudo: chapa con rayas de aviso
    for yy in range(FY1 * A + 9, (FY1 + 1) * A):
        d.point((xx, yy), fill=C("#9c8740" if ((xx + yy) // 4) % 2 == 0 else "#2a2e2c"))
R(ex0, FY1 * A + 8, ex1, FY1 * A + 9, "#6b777c")

# railes del barredor: contra cada muro, de su primera a su ultima fila (por ellos corren sus postes, que pinta el juego)
RAILS_X = (FX0 * A - 5, (FX1 + 1) * A + 5)                                      # centro de los postes (px de arte)
for cx in RAILS_X:
    Y0, Y1 = (SWEEP[0] + 1) * A - 6, (SWEEP[1] + 1) * A + 2
    R(cx - 2, Y0, cx + 2, Y1, "#1a1f23"); R(cx - 1, Y0, cx, Y1, "#4e5a62"); R(cx + 1, Y0, cx + 2, Y1, "#2f383e")
    R(cx - 3, Y0 - 2, cx + 3, Y0, "#5a666e"); R(cx - 3, Y1, cx + 3, Y1 + 2, "#2a3137")   # topes

# conductos de los sensores en el suelo de las filas de los rayos fijos (MGS1): una ranura fina de lado a lado, en sombra, con
# el canto de abajo iluminado (siempre oscuro: el rayo no lo ilumina)
for r in BEAM_ROWS:
    y = (r + 1) * A - 3
    R(FX0 * A + 2, y, (FX1 + 1) * A - 2, y + 1, "#1d2226"); R(FX0 * A + 2, y + 1, (FX1 + 1) * A - 2, y + 2, "#5a656c")

F.save("carga", "Shadow Moses Cargo Door", walk)
json.dump({"floor": [FX0, FY0, FX1, FY1], "gate": [[x, 3] for x in range(GATE[0], GATE[1] + 1)],
           "exit": [[x, H - 1] for x in range(EXIT[0], EXIT[1] + 1)], "sweep": SWEEP, "beam_rows": BEAM_ROWS, "posts_x": RAILS_X},
          open(OUT + "carga_points.json", "w"))
print("puerta de carga lista")
