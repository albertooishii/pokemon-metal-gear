#!/usr/bin/env python3
"""Conducto del Sotano B1 (mapa 87), como los del Helipuerto (tools/blocks/ducts.py): se sube por la escalerilla del
fondo del pasillo, el tubo sube por encima del muro este (rejilla del suelo sobre el lavabo: el soldado resfriado) y
gira a la izquierda por encima de las celdas: rejilla sobre la celda de la mujer y el hueco para dejarse caer en la
del Jefe DARPA (MGS1); sigue hacia la izquierda hasta el fondo (la esquina de arriba a la izquierda del B1, donde acaba
por fuera): alli, una Racion Doble (MGS1: la municion del desvio). Salida en work/blocks/duct_b1_*.  Uso: python3 tools/blocks/duct_b1.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from ducts import Duct, OUT

path = [(27, 14), (27, 3), (3, 3)]                                              # (x del conducto = x del B1 - 2)
start, corner, wc, meryl, hole, end = (27, 14), (27, 3), (27, 9), (19, 3), (13, 3), (3, 3)
d = Duct(31, 17, path, clear=[wc, meryl, hole, corner])
d.floor_grate(*wc)                                                              # sobre el lavabo
d.floor_grate(*meryl)                                                           # sobre la celda de la mujer
import numpy as np
d.floor_grate(*hole)                                                            # rejilla sobre la celda del Jefe DARPA: Snake se asoma,
X, Y = hole[0] * 16, hole[1] * 16                                               # la quita y se deja caer; su baldosa va al tileset para
grate_tile = np.asarray(d.im)[Y:Y + 16, X:X + 16].copy()                        # el evento (encima del hueco, hasta que la quita)
d.hole(*hole)
mouth = (start[0], start[1] + 1)
d.mouth(*mouth, "down")                                                         # boca: baja por la escalerilla al pasillo
d.save("Duct B1", extra=[grate_tile])
json.dump({"start": start, "mouth": mouth, "wc": wc, "meryl": meryl, "hole": hole, "end": end}, open(OUT + "duct_b1_points.json", "w"))
