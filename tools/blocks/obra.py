"""Material de obra (el de la construccion de Pokemon B/N, PkmnBlackWhiteSet 24040-24585: vigas de acero con oxido y la valla de reja),
en el acero apagado de MGS (pasarela.TS, RUST), para los laberintos de los pisos de la Torre A. Pintan en un sotano.Floor (px de arte,
16 por casilla). Lo tumbado en el suelo bloquea todas las casillas que pisa; lo de pie, la suya, y lo que sube por encima tapa a
quien pasa por detras (F.high):
  beam_post(F, x, y): la viga larga de B/N (sus pixeles, mas grisaceos), tumbada en el suelo a lo largo (de arriba abajo: 4 casillas,
    la de abajo en y); bloquea todas las que ocupa
  girders(F, x, y, w, stack): las vigas tumbadas de B/N, una encima de otra (w casillas de largo, una de fondo)
  posts_crossed(F, x, y): las dos vigas largas tumbadas con otra cruzada encima (B/N): bloquean las de las dos vigas (las de abajo,
    en y); por la punta de arriba de la cruzada, apoyada en alto, se pasa por detras
  girder_crossed(F, x, y): la viga tumbada de lado con otra cruzada encima (cinco casillas)
  hazard_post / cone / barrier(F, x, y): lo de peligro de la obra de B/N (la senal de rayas, apoyada en el suelo: sus dos casillas
    bloqueadas; el cono y el caballete de dos casillas)
  fence(F, x, y, w): valla de obra de reja (rombos: se ve el suelo a traves), de w casillas, con sus postes"""
import random
from pasarela import RUST
A = 16
def _h(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
TS = [_h(c) for c in ("#2c2f30", "#3e4344", "#525858", "#686e6e", "#848a89", "#a0a5a4")]   # el acero de las vigas de B/N, grisaceo (la
                                                                                #   valla; se distingue del gris azulado de la rejilla del suelo)

def _rust(F, x0, y0, x1, y1, n, seed):                                          # manchas de oxido (como las de B/N): un parche de 2-3 px con
    r = random.Random(seed)                                                     #   su luz arriba a la izquierda y su borde oscuro abajo
    for _ in range(n):
        x, y = r.randrange(x0, max(x0 + 1, x1 - 2)), r.randrange(y0, max(y0 + 1, y1 - 2))
        w, h = r.choice((2, 3)), r.choice((1, 2))
        F.R(x, y, x + w, y + h, RUST[1]); F.R(x, y, x + 1, y + 1, RUST[2]); F.R(x + 1, y + h, x + w, y + h + 1, RUST[0])

_KIT = "referencias/essentials_bw/repo/Graphics/Tilesets/PkmnBlackWhiteSet.png"
_cache = {}
def _bw(name):
    """las vigas de la obra de B/N a sus pixeles reales (la hoja esta a x2: uno de cada dos), mas grisaceas (como el acero de MGS)"""
    if name not in _cache:
        import numpy as np
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        a = np.asarray(Image.open(_KIT).convert("RGBA"))[::2, ::2]
        y0, y1, x0, x1 = {"post": (12030, 12100, 112, 128), "beam": (12239, 12258, 0, 64),          # (la viga en pie de la derecha; la
                          "posts_x": (12022, 12094, 82, 112), "beam_x": (12256, 12286, 0, 80),      #   tumbada de arriba; las dos en pie
                          "hazard_post": (12112, 12144, 64, 80), "cone": (12189, 12205, 81, 94),     #   con la cruzada; la tumbada con la
                          "barrier": (12222, 12235, 0, 32)}[name]                                   #   suya; el poste, el cono y la valla
        c = a[y0:y1, x0:x1].astype(float)                                                            #   de peligro)
        ys, xs = np.nonzero(c[..., 3]); c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        lum = c[..., :3] @ [0.3, 0.59, 0.11]
        k = 0.7 if name in ("hazard_post", "cone", "barrier") else 0.45                            # (menos color: mas grises; lo de
        c[..., :3] = lum[..., None] + (c[..., :3] - lum[..., None]) * k                            #   peligro, menos: se sigue viendo)
        _cache[name] = Image.fromarray(c.clip(0, 255).astype(np.uint8), "RGBA")
    return _cache[name]

def beam_post(F, x, y):                                                         # la viga larga de B/N, tumbada a lo largo (acaba en y)
    im = _bw("post"); X0 = x * A + (A - im.width) // 2; Y0 = (y + 1) * A - 1 - im.height
    F.shadow(X0, (y + 1) * A - 1, X0 + im.width, h=4); F.obj.alpha_composite(im, (X0, Y0))
    _lying(F, X0, Y0, im)

def _lying(F, X0, Y0, im, minpx=40, floor=None):                                # (tumbado en el suelo: bloquea las casillas que pisa de verdad,
    import numpy as np                                                          #   las que tienen dibujo, minpx px o mas: la colision, como
    a = np.asarray(im)[..., 3] > 128                                            #   el dibujo; por donde solo asoma una punta, se pasa. floor:
    g = a if floor is None else floor                                           #   lo que esta en el suelo, si no es todo; lo de encima que
    for cy in range(Y0 // A, (Y0 + im.height - 1) // A + 1):                    #   sobresale, en alto, tapa a quien pasa por detras)
        for cx in range(X0 // A, (X0 + im.width - 1) // A + 1):
            ys = slice(max(0, cy * A - Y0), max(0, (cy + 1) * A - Y0)); xs = slice(max(0, cx * A - X0), max(0, (cx + 1) * A - X0))
            if g[ys, xs].sum() >= minpx: F.block(cx, cy, 1, 1)
            elif a[ys, xs].sum() >= minpx: F.high.add((cx, cy))

def posts_crossed(F, x, y):                                                     # las dos vigas largas tumbadas con otra cruzada encima (B/N):
    import numpy as np                                                          #   bloquean las dos del suelo; la punta de arriba de la
    im = _bw("posts_x"); X0 = x * A + (2 * A - im.width) // 2; Y0 = (y + 1) * A - 1 - im.height   #   cruzada, apoyada en alto, deja
    F.shadow(X0, (y + 1) * A - 1, X0 + im.width, h=4); F.obj.alpha_composite(im, (X0, Y0))     #   pasar por detras
    a = np.asarray(im)[..., 3] > 128; beams = np.zeros_like(a)
    beams[12:, 0:11] = a[12:, 0:11]; beams[12:, 15:26] = a[12:, 15:26]          # (las dos vigas: columnas 0-10 y 15-25, desde la fila 12)
    _lying(F, X0, Y0, im, floor=beams)

def girder_crossed(F, x, y):                                                    # la viga tumbada con otra cruzada encima (B/N), en cinco
    im = _bw("beam_x"); X0, Y0 = x * A + 2, (y + 1) * A - 1 - im.height         #   casillas
    F.shadow(X0, (y + 1) * A - 1, X0 + 56, h=4); F.obj.alpha_composite(im, (X0, Y0))
    F.block(x, y, 5, 1); F.high |= {(x + i, y - 1) for i in range(5)}

def _put(F, name, x, y, w=1, lying=False):                                      # una pieza de B/N en w casillas (centrada; su pie, abajo)
    im = _bw(name); X0 = x * A + (w * A - im.width) // 2; Y0 = (y + 1) * A - im.height
    F.obj.alpha_composite(im, (X0, Y0))
    if lying: _lying(F, X0, Y0, im); return
    F.block(x, y, w, 1); F.high |= {(x + i, y - k) for i in range(w) for k in range(1, (im.height + A - 1) // A)}
def hazard_post(F, x, y): _put(F, "hazard_post", x, y, lying=True)              # la senal de peligro (rayas), apoyada: sus dos casillas
def cone(F, x, y): _put(F, "cone", x, y)                                        # cono
def barrier(F, x, y): _put(F, "barrier", x, y, 2)                               # valla de peligro (caballete de rayas), dos casillas

def girders(F, x, y, w, stack=2):
    """vigas tumbadas de B/N, w casillas de largo (la punta de cada lado, la suya; el medio, repetido), una encima de otra"""
    from PIL import Image
    im = _bw("beam"); L = w * A - 2; e = 6
    beam = Image.new("RGBA", (L, im.height))
    beam.paste(im.crop((0, 0, e, im.height)), (0, 0)); beam.paste(im.crop((im.width - e, 0, im.width, im.height)), (L - e, 0))
    mid = im.crop((e, 0, im.width - e, im.height))
    for xx in range(e, L - e, mid.width): beam.paste(mid.crop((0, 0, min(mid.width, L - e - xx), im.height)), (xx, 0))
    X0, Y1 = x * A + 1, (y + 1) * A - 1
    F.shadow(X0, Y1, X0 + L, h=4)
    for k in range(stack): F.obj.alpha_composite(beam, (X0, Y1 - im.height - k * (im.height - 3)))
    F.block(x, y, w, 1); F.high |= {(x + i, y - k) for i in range(w) for k in range(1, (im.height * stack + A - 1) // A)}

def fence(F, x, y, w=2, h=26):
    X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 1) * A - 3; Y0 = Y1 - h
    for yy in range(Y0 + 3, Y1 - 3):                                            # la reja: rombos (lo de detras se ve por los huecos)
        for xx in range(X0 + 3, X1 - 3):
            if (xx + yy) % 6 == 0 or (xx - yy) % 6 == 0: F.R(xx, yy, xx + 1, yy + 1, TS[4] if (xx - yy) % 6 else TS[3])
    for ry in (Y0, Y1 - 3): F.R(X0, ry, X1, ry + 3, TS[4]); F.R(X0, ry, X1, ry + 1, TS[5]); F.R(X0, ry + 2, X1, ry + 3, TS[1])   # largueros
    for px in [X0] + [x * A + i * A - 1 for i in range(1, w)] + [X1 - 3]:     # postes (y uno en cada junta)
        F.R(px, Y0 - 2, px + 3, Y1 + 2, TS[3]); F.R(px, Y0 - 2, px + 1, Y1 + 2, TS[5]); F.R(px + 2, Y0 - 2, px + 3, Y1 + 2, TS[1])
        F.R(px - 1, Y1 + 1, px + 4, Y1 + 3, TS[1])                              # (su pie)
    _rust(F, X0 + 1, Y0 + 1, X1 - 1, Y0 + 2, w, x + y); _rust(F, X0 + 1, Y1 - 2, X1 - 1, Y1 - 1, w, x * 3 + y)
    F.shadow(X0, Y1 + 3, X1, h=4)
    F.block(x, y, w, 1); F.high |= {(x + i, y - 1) for i in range(w)}

def fence_side(F, X, Ya, Yb, posts, h=26):                                     # la valla de lado (de norte a sur), vista desde arriba: su
    F.R(X, Ya, X + 3, Yb, "#7d8278"); F.R(X, Ya, X + 1, Yb, "#c9cdc2"); F.R(X + 2, Ya, X + 3, Yb, "#4c5149")   #   larguero de arriba
    for Yp in posts:                                                            #   (X..X+3, de Ya a Yb, px: a la altura de la valla, h por
        F.R(X - 1, Yp, X + 4, Yp + 3, "#7d8278"); F.R(X - 1, Yp, X + 4, Yp + 1, "#c9cdc2"); F.R(X - 1, Yp + 2, X + 4, Yp + 3, "#4c5149")   #   encima del suelo), los
    F.R(X + 3, Ya + h, X + 5, Yb + h, (8, 12, 22, 70))                          #   remates de sus postes y su sombra en el suelo

def fence_path(F, pts, h=26):
    """una valla de reja que dobla esquinas: pts, sus casillas de vuelta en orden (tramos rectos, de frente o de lado). De lado se ve desde
    arriba: su larguero de arriba, a la altura de la valla; en cada esquina sigue el larguero de arriba del de frente (una L, a la misma
    altura), desde el poste de su extremo. Lo de lado que queda detras de una esquina se dibuja antes; lo de delante, despues"""
    segs = list(zip(pts, pts[1:])); fronts, sides = [], []
    for (ax, ay), (bx, by) in segs:
        (fronts if ay == by else sides).append(((ax, ay), (bx, by)))
    def corner_x(c):                                                            # el poste del extremo de un tramo de frente en la esquina c (su x)
        for (ax, ay), (bx, by) in fronts:
            if c in ((ax, ay), (bx, by)): return (min(ax, bx) * A + 1) if c[0] == min(ax, bx) else ((max(ax, bx) + 1) * A - 4)
    rail = lambda y: (y + 1) * A - 3 - h                                         # (la y del larguero de arriba de la valla de la fila y)
    def side(seg, after):
        (ax, ay), (bx, by) = seg; x, y0, y1 = ax, min(ay, by), max(ay, by)
        top_front, bot_front = corner_x((x, y0)) is not None, corner_x((x, y1)) is not None
        if after != top_front: return                                           # (detras de una esquina: antes del tramo de frente)
        X = corner_x((x, y0)) if top_front else corner_x((x, y1)) if bot_front else x * A + 6
        Ya = rail(y0) if top_front else rail(y0 - 1)                             # (desde el larguero de la esquina, o desde su pie de arriba)
        Yb = rail(y1) + 3 if bot_front else rail(y1)                             # (hasta el larguero de la esquina, o su ultimo poste)
        rows = range(y0 + (1 if top_front else 0), y1 + (0 if bot_front else 1))
        fence_side(F, X, Ya, Yb, [rail(r) for r in rows], h)
        F.blocked |= {(x, r) for r in rows}; F.high |= {(x, r - 1) for r in rows} | {(x, r - 2) for r in rows}
    for seg in sides: side(seg, False)
    for (ax, ay), (bx, by) in fronts: fence(F, min(ax, bx), ay, abs(bx - ax) + 1, h)
    for seg in sides: side(seg, True)
