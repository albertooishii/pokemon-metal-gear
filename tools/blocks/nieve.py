#!/usr/bin/env python3
"""Texturas del exterior nevado de Shadow Moses, compartidas por los mapas de fuera (Helipuerto, Canon): la nieve (con
destellos), el vacio y la roca de los acantilados (con vetas claras). Todas se repiten cada 128 px (8x8 casillas)."""
import numpy as np
from scipy import ndimage
from paintlib import dither_levels, rng

P = 128
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

VOID = ramp("#090c14", "#0d121c", "#121a28", "#182235")[dither_levels(periodic(P, 1, ((10, 0.8), (3, 0.2))), 4, 0.7)]
SNOW = ramp("#b4c1d6", "#c2cee0", "#cfd9e8", "#dbe3ef")[dither_levels(0.2 + periodic(P, 2, ((14, 1.0), (4, 0.25))) * 0.6, 4, 0.35)].copy()
_sp = rng(3).random((P, P)); SNOW[_sp > 0.993] = hexc("#f2f6fb"); SNOW[_sp < 0.006] = hexc("#a3b1c8")   # destellos

def rock(AW, AH):
    """roca de acantilado del tamano del mapa (px) y sus vetas claras (mascara)"""
    tile = lambda t: np.tile(t, (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
    face = ramp("#2a3550", "#334060", "#3c4b6e", "#4a5a80")[dither_levels(tile(periodic(64, 33, ((2, 1.0),))), 4, 0.8)]
    return face, tile(periodic(64, 34, ((1.2, 1.0),))) > 0.66
