"""Paredes vistas en 3/4, con las piezas de roca de la hoja de exterior de Pokemon Anil, colocadas como en sus mapas (asi la roca se lee como
una pared seguida y no como un bloque repetido):
  - cliff_walls: las de un valle en curva, como su Monte Plateado (el Canon);
  - anil_band: la cara de un escalon recto, con el borde de lo alto si hay hierba encima (grass_lip: la hierba que crece sobre el), y
    anil_cave, su boca de cueva (los acantilados de varios escalones: la salida en trineo, la costa de la isla de Mewtwo); carved_stairs: la
    escalera tallada en una cara;
  - wall_band: muros de hormigon con el vacio fuera (el Pasillo subterraneo)."""
import numpy as np
from scipy import ndimage
from nieve import hexc
from paintlib import rng
ANIL_EXT = "referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/Exterior1.png"

# el bloque de roca de la hoja de exterior de Anil (piezas 360-395): el borde de lo alto (360-363: redondeado, con la hierba por encima, que se ve
# por su parte de arriba, transparente), el principio de la cara con el canto, la cara y su pie redondeado; 4 columnas (los extremos
# redondeados, la 0 y la 3; las del medio, la 1 y la 2, casan entre si: Anil las mezcla sin orden fijo, la misma en toda la columna, y asi no
# se nota que se repiten). (El bloque nevado de la hoja no sirve: sus columnas del medio llevan las esquinas de la nieve.) Y su boca de cueva
# (1584-1603, 4x3: el arco en las dos filas de abajo de la cara y, delante, el suelo con piedrecitas)
ANIL_ROWS, ANIL_CAVE = (360, 376, 384, 392), (1584, 1592, 1600)
_SHEET = None
def _anil(k, A=16):
    global _SHEET
    if _SHEET is None:
        from PIL import Image
        _SHEET = np.asarray(Image.open(ANIL_EXT).convert("RGBA"))[::2, ::2].astype(float)
    return _SHEET[k // 8 * A:(k // 8 + 1) * A, k % 8 * A:(k % 8 + 1) * A]
def _rock(t, stops):                                                       # (por su luz, de 62 a 140, a los colores de la roca)
    st = np.array([hexc(h) for h in stops], float)
    l = np.clip((t[..., :3] @ np.array([0.3, 0.59, 0.11]) - 62) / 78, 0, 1) * (len(st) - 1)
    i = np.minimum(l.astype(int), len(st) - 2); f = (l - i)[..., None]; return st[i] * (1 - f) + st[i + 1] * f
def _put(G, t, rgb, X, Y, A=16):
    al = t[..., 3:4] / 255; g = G[Y:Y + A, X:X + A]; g[:] = (rgb * al + g * (1 - al)).astype(np.uint8)
def _cell(G, face, rims, k, col, x, y, stops, A=16):                      # (la pieza de la fila k del bloque, columna col, en la casilla x, y)
    t = _anil(ANIL_ROWS[k] + col); _put(G, t, _rock(t, stops), x * A, y * A)
    (face if k else rims)[y * A:(y + 1) * A, x * A:(x + 1) * A] |= t[..., 3] > 0
def _shadow(G, face, ty, X0, X1, A=16):                                    # (la sombra del pie al suelo, tambien entre sus rocas)
    Y = ty * A
    for k in range(-4, 4):
        g = G[Y + k, X0:X1]; m = ~face[Y + k, X0:X1]; g[m] = (g[m] * (0.8 + 0.045 * max(k, 0))).astype(np.uint8)

def anil_band(G, ty, stops, x0=0, x1=None, ends=(False, False), seed=0, rim=None, rims=None, A=16):
    """pinta en G (px, RGB) la cara de un escalon (casillas x0..x1; las filas ty-3..ty-1: debajo, en la ty, empieza lo bajo) con las piezas de
    Anil, pasadas por su luz a los colores stops (de lo oscuro a lo claro); ends: si lleva el extremo redondeado a la izquierda y a la derecha
    (donde acaba la pared; en el borde del mapa, no); rim(x, y): si lleva encima, en la fila ty-4, el borde redondeado de lo alto (donde hay
    hierba; se pisa: no es cara), que se apunta en rims. Debajo, en lo bajo, su sombra. Devuelve la mascara de la cara (lo que tapa: para
    saber que casillas se pisan)"""
    x1 = G.shape[1] // A - 1 if x1 is None else x1
    r = rng(seed); face = np.zeros(G.shape[:2], bool); rims = np.zeros(G.shape[:2], bool) if rims is None else rims
    for x in range(x0, x1 + 1):
        col = 0 if ends[0] and x == x0 else 3 if ends[1] and x == x1 else int(r.integers(1, 3))
        for k in range(0 if rim and rim(x, ty - 4) else 1, 4): _cell(G, face, rims, k, col, x, ty - 4 + k, stops)
    _shadow(G, face, ty, x0 * A, (x1 + 1) * A)
    return face

def grass_lip(G, rims, lawn, edge, seed=0):
    """la hierba que crece por encima del borde de roca (rims), para que no se vea una raya recta: matas irregulares de 1 a 4 px de la textura
    de la hierba (lawn, del tamano de G), con su contorno en edge"""
    r = rng(seed); H_, W_ = rims.shape
    top = rims & ~np.roll(rims, 1, 0); ys, xs = np.nonzero(top)
    bumps = np.clip(np.round(1.6 + 1.4 * np.sin(np.arange(W_) * 0.55) + 1.2 * np.sin(np.arange(W_) * 0.21 + 1.7)
                             + r.normal(0, 0.6, W_)), 0, 4).astype(int)
    for y, x in zip(ys, xs):
        h = bumps[x]
        if h == 0: continue
        G[y:y + h, x] = lawn[y:y + h, x]; G[y + h, x] = hexc(edge) if y + h < H_ else G[y + h - 1, x]

def anil_cave(G, x, ty, stops, A=16):
    """la boca de cueva de Anil (4 casillas de ancho desde la x) en la cara de un escalon (lo bajo, desde la fila ty): el arco en sus dos filas de
    abajo y el suelo de delante (sus piedrecitas; la arena de la pieza, no: se queda el suelo del mapa)"""
    for k, base in enumerate(ANIL_CAVE):
        for c in range(4):
            t = _anil(base + c).copy()
            if k == 2: t[..., 3] *= (t[..., :3] @ np.array([0.3, 0.59, 0.11]) < 160)
            _put(G, t, _rock(t, stops), (x + c) * A, (ty - 2 + k) * A)

def carved_stairs(R, face, x0, x1, tread, riser, light, dark, A=16, rows=None):
    """la escalera tallada en una cara de roca (face: su mascara, la de cliff_walls), de la columna x0 a la x1: huellas (tread) y tabicas en
    sombra (riser), con sus costados (light, el de la izquierda; dark, el de la derecha); devuelve sus casillas (Floor.stairs): las filas de la
    cara (no el pie que asoma unos px a lo de abajo) o, con rows, solo esas de abajo (las de roca de anil_band, sin su canto de lo alto, que es
    suelo de arriba); de una escalera no se sale por los lados, asi que en ellas no se podria andar por el borde (el autor)"""
    ys_ = np.nonzero(face[:, x0 * A + 8])[0]; SY0, SY1 = ys_.min() - 2, ys_.max() + 3
    SX0, SX1 = x0 * A + 4, (x1 + 1) * A - 4
    R(SX0 - 3, SY0, SX0, SY1, light); R(SX1, SY0, SX1 + 3, SY1, dark)
    for yy in range(SY0, SY1, 6): R(SX0, yy, SX1, yy + 3, tread); R(SX0, yy + 3, SX1, min(yy + 6, SY1), riser)
    y0 = ys_.max() // A - rows + 1 if rows else ys_.min() // A
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, ys_.max() // A + 1)}

def cliff_walls(G, valley, stops, side_w=16, rim=("#eef3f9", "#c3cddb"), foot="#4b5872", seed=0, A=16, clip_lip=False):
    """las paredes de un valle en curva (valley: mascara en px), como un Monte Plateado de Anil: donde el valle queda al sur, la cara de roca
    (las piezas de anil_band, sus dos del medio mezcladas, como textura que sigue la curva) con su canto de nieve arriba; a los lados, la tira
    de roca de la meseta nevada de Anil (sus piezas de lado, 4480 y 4484: side_w px), con su canto; el pie de la cara y su sombra al suelo; y
    donde lo alto queda al sur, su canto. La roca, por su luz, a los colores stops. Pinta G (px, RGB) y devuelve las mascaras de la cara y de
    los lados. clip_lip (True o una mascara de donde): ese canto de detras, no sobre el margen transparente de la tira de los lados (en una
    esquina redondeada se curvaba por fuera de la roca y quedaba suelto sobre la nieve: el crater)"""
    out = ~valley
    r = rng(seed); FW = 32 * A                                                             # la cara: 32 casillas de piezas mezcladas, que se repiten
    tex = np.zeros((3 * A, FW, 3))
    for c in range(FW // A):
        col = int(r.integers(1, 3))
        for k, base in enumerate(ANIL_ROWS[1:]): t = _anil(base + col); tex[k * A:(k + 1) * A, c * A:(c + 1) * A] = _rock(t, stops)
    FT_H = 3 * A
    base = ndimage.binary_dilation(valley, structure=np.ones((1, 2 * side_w + 1), bool))   # el valle y sus paredes de los lados: sobre
    FH = FT_H + 3                                                                          #   todo ello sube la cara (asi dobla la esquina)
    face = np.zeros(valley.shape, bool); depth = np.zeros(valley.shape, int)              # (canto + la cara)
    for k in range(1, FH + 1):
        m = np.roll(base, -k, 0) & ~base & ~face; face |= m; depth[m] = k
    ys, xs = np.nonzero(face)
    row = FH - depth[ys, xs] - 3                                                           # fila de la cara (0 arriba)
    inside = row >= 0
    G[ys[inside], xs[inside]] = tex[row[inside], xs[inside] % FW].astype(np.uint8)
    G[ys[~inside], xs[~inside]] = np.array(hexc(rim[0]))                                   # canto
    G[ys[row == -1], xs[row == -1]] = np.array(hexc(rim[1]))
    side = np.zeros(valley.shape, int); left = np.zeros(valley.shape, bool)               # los lados (px hasta el valle, 1..side_w; left: el valle,
    for k in range(side_w, 0, -1):                                                         #   a la izquierda)
        for sx in (1, -1):
            m = np.roll(valley, sx * k, 1) & out & ~face; side[m] = k; left[m] = sx > 0
    sides = {True: _anil(4480), False: _anil(4484)}                                       # (el lado izquierdo y el derecho de una meseta)
    sides = {kk: (_rock(t, stops), t[..., 3:4] / 255) for kk, t in sides.items()}
    sy, sx_ = np.nonzero(side)
    k_ = side[sy, sx_]; lf = left[sy, sx_]
    col = np.where(lf, k_ - 1, A - k_) * A // side_w
    bare = np.zeros(valley.shape, bool)                                                    # (el margen sin roca de la tira)
    for kk in (True, False):
        m = lf == kk; rgb, al = sides[kk]; yy_, cc = sy[m] % A, col[m]
        bare[sy[m], sx_[m]] = al[yy_, cc, 0] == 0
        G[sy[m], sx_[m]] = (rgb[yy_, cc] * al[yy_, cc] + G[sy[m], sx_[m]] * (1 - al[yy_, cc])).astype(np.uint8)
    edge = out & ~face & (side == 0) & ndimage.binary_dilation(side > 0, iterations=1); G[edge] = hexc(rim[0])   # su canto
    ft = valley & np.roll(face, 1, 0); G[ft] = hexc(foot)                                  # el pie de la pared
    for k in range(1, 5):
        sh = valley & np.roll(face, k, 0) & ~ft; G[sh] = (G[sh] * (0.84 + 0.035 * k)).astype(np.uint8)   # su sombra al suelo
    low = valley & ~np.roll(valley, -1, 0) & ~face; low[-1] = False                        # donde lo alto queda al sur: su canto
    keep = out & ~(bare & clip_lip)                                                       # (clip_lip: True, o una mascara de donde)
    G[np.roll(low, 1, 0) & keep] = hexc(rim[0]); G[np.roll(low, 2, 0) & keep] = hexc(rim[1])
    return face, side

# Muros de hormigon alrededor de un recinto visto en 3/4, como los de B/N, con el vacio (negro) fuera: donde el recinto queda al sur
# de un muro, su cara (face_tile, mas su canto con luz arriba); alrededor de todo (recinto y caras), la tapa del muro (thick px), de
# hormigon (top: la textura que se repite), con su canto con luz hacia dentro y su borde oscuro hacia el vacio; el pie de las caras
# y su sombra al suelo. Pinta G (px, RGB) y devuelve las mascaras de la cara y de la tapa.
def wall_band(G, valley, face_tile, top, thick=16, void="#07090d", lit="#8c96a6", edge="#2a303a", foot="#2f3540"):
    out = ~valley
    FT_H, FT_W = face_tile.shape[:2]
    face = np.zeros(valley.shape, bool); depth = np.zeros(valley.shape, int); cur = valley
    for k in range(1, FT_H + 4):                                                          # la cara sube desde el recinto por lo que es muro
        cur = np.roll(cur, -1, 0) & out; cur[-1] = False; face |= cur; depth[cur] = k
    ys, xs = np.nonzero(face)
    row = FT_H - depth[ys, xs]                                                             # (0 arriba; por encima, su canto)
    inside = row >= 0
    G[ys[inside], xs[inside]] = face_tile[row[inside], xs[inside] % FT_W].astype(np.uint8)
    G[ys[~inside], xs[~inside]] = np.array(hexc(lit))
    G[ys[row == -1], xs[row == -1]] = np.array(hexc("#6c7585"))
    solid = valley | face
    cap = ndimage.binary_dilation(solid, structure=np.ones((2 * thick + 1, 2 * thick + 1), bool))
    cap = ndimage.binary_closing(cap, structure=np.ones((3 * thick + 1, 3 * thick + 1), bool), border_value=1) & ~solid   # (sin muescas de vacio)
    G[out & ~face & ~cap] = hexc(void)
    G[cap] = top[cap]
    G[cap & ndimage.binary_dilation(valley, structure=np.ones((3, 3), bool))] = hexc(lit)                  # canto hacia dentro
    G[cap & ndimage.binary_dilation(out & ~face & ~cap, structure=np.ones((3, 3), bool))] = hexc(edge)    # borde hacia el vacio
    ft = valley & np.roll(face, 1, 0); G[ft] = hexc(foot)                                  # el pie de la cara
    for k in range(1, 5):
        sh = valley & np.roll(face, k, 0) & ~ft; G[sh] = (G[sh] * (0.84 + 0.035 * k)).astype(np.uint8)   # su sombra al suelo
    return face, cap
