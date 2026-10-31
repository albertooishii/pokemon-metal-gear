"""Paredes de un valle visto en 3/4, como los acantilados de Pokemon B/N (el Canon, de roca; el Pasillo subterraneo, de
hormigon): sobre cada borde con el valle al sur, la cara (face_tile, que se repite a lo ancho) con su canto de nieve arriba;
a los lados, una tira de esa cara en sombra (side_w px) con su canto; el pie de la cara y su sombra al suelo; y donde lo
alto queda al sur, su canto. Pinta G (px, RGB) y devuelve las mascaras de la cara y de los lados."""
import numpy as np
from scipy import ndimage
from nieve import hexc

def cliff_walls(G, valley, face_tile, side_w=28, rim=("#eef3f9", "#c3cddb"), foot="#4b5872"):
    out = ~valley
    FT_H, FT_W = face_tile.shape[:2]
    base = ndimage.binary_dilation(valley, structure=np.ones((1, 2 * side_w + 1), bool))   # el valle y sus paredes de los lados: sobre
    FH = FT_H + 3                                                                          #   todo ello sube la cara (asi dobla la esquina)
    face = np.zeros(valley.shape, bool); depth = np.zeros(valley.shape, int)              # (canto + la cara)
    for k in range(1, FH + 1):
        m = np.roll(base, -k, 0) & ~base & ~face; face |= m; depth[m] = k
    ys, xs = np.nonzero(face)
    row = FH - depth[ys, xs] - 3                                                           # fila de la cara (0 arriba)
    inside = row >= 0
    G[ys[inside], xs[inside]] = face_tile[row[inside], xs[inside] % FT_W].astype(np.uint8)
    G[ys[~inside], xs[~inside]] = np.array(hexc(rim[0]))                                   # canto
    G[ys[row == -1], xs[row == -1]] = np.array(hexc(rim[1]))
    side = np.zeros(valley.shape, int)                                                     # los lados: la pared que cae al valle
    for k in range(side_w, 0, -1):                                                         #   (px hasta el valle, 1..side_w), mas oscura abajo
        for sx in (1, -1): side[np.roll(valley, sx * k, 1) & out & ~face] = k
    sy, sx_ = np.nonzero(side)
    G[sy, sx_] = (face_tile[sy % FT_H, (sx_ + sy // FT_H * 5) % FT_W] * (0.6 + 0.4 * side[sy, sx_] / side_w)[:, None]).astype(np.uint8)
    edge = out & ~face & (side == 0) & ndimage.binary_dilation(side > 0, iterations=1); G[edge] = hexc(rim[0])   # su canto
    ft = valley & np.roll(face, 1, 0); G[ft] = hexc(foot)                                  # el pie de la pared
    for k in range(1, 5):
        sh = valley & np.roll(face, k, 0) & ~ft; G[sh] = (G[sh] * (0.84 + 0.035 * k)).astype(np.uint8)   # su sombra al suelo
    low = valley & ~np.roll(valley, -1, 0) & ~face; low[-1] = False                        # donde lo alto queda al sur: su canto
    G[np.roll(low, 1, 0) & out] = hexc(rim[0]); G[np.roll(low, 2, 0) & out] = hexc(rim[1])
    return face, side
