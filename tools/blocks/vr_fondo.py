#!/usr/bin/env python3
"""El fondo de las salas de las VR Missions: el vacio oscuro con la rejilla tenue que se pierde lejos del centro. Lo usan la recepcion y la
sala de combate (vr_blocks.py) y la cima de Rojo (cima_blocks.py). r: un Room o un Floor (G, AW, AH)."""
import numpy as np
from hangar_rooms import A, hexc

VOID, VOID_LINE = hexc("#080b14"), hexc("#10202c")

def void(r):                                                                     # el vacio: la rejilla que se pierde lejos de la losa
    G = r.G; G[:] = VOID
    cx, cy = r.AW / 2, r.AH / 2
    for k in range(0, r.AW, 2 * A):
        f = 1 - min(1, abs(k - cx) / cx); G[:, k] = (np.array(VOID) + (np.array(VOID_LINE) - VOID) * f).astype(np.uint8)
    for k in range(0, r.AH, 2 * A):
        f = 1 - min(1, abs(k - cy) / cy)
        G[k, :] = np.maximum(G[k, :], (np.array(VOID) + (np.array(VOID_LINE) - VOID) * f).astype(np.uint8))
