"""Barandilla del juego (la del Helipuerto y el 2F: bordillo de hormigon, postes y pasamanos de acero), en px de arte.
Cada funcion recibe R(x0, y0, x1, y1, color): el rectangulo del mapa que la usa.
  rail_h_px: tramo de frente; rail_v_px: lateral visto en 3/4; corner_fix: remate de una esquina en L; fence: una barandilla entera
  (tramos y laterales, con las esquinas y los extremos rematados).
Sombras: cada pieza se apunta con su altura sobre el suelo y, al terminar, cast() proyecta la sombra de todas hacia abajo
y a la derecha (mas lejos cuanto mas alta), solo en el suelo: con la luz pasando entre barras y postes, igual en todas."""
RL, RM, RD, RP = "#a9b4c3", "#6e7888", "#3a414d", "#5d6777"                       # mismo acero que la barandilla del 2F
SH = (6, 10, 18, 90)                                       # color de la sombra
KX, KY = 0.35, 0.6                                         # cuanto se desplaza la sombra por cada px de altura (abajo a la derecha)
HS = 13                                                    # altura de la barandilla: en un lateral, el pasamanos se ve HS px por
                                                           #   encima de su base (la sombra sale de la base, como en los de frente)
_sh, _frames, _drawn = set(), [], set()                    # sombra pendiente; marcos de los tramos de frente; lo ya dibujado
CELLS = set()                                              # casillas con barandilla (de 16 px de arte): por ellas ven los guardias (sigilo.rb)

def _cells(R):                                             # R que apunta en que casillas pinta
    def W(x0, y0, x1, y1, c):
        R(x0, y0, x1, y1, c)
        CELLS.update((x, y) for y in range(y0 // 16, max(y0, y1 - 1) // 16 + 1) for x in range(x0 // 16, max(x0, x1 - 1) // 16 + 1))
    return W

def take_cells(w, h):
    """las casillas con barandilla dibujadas desde la ultima vez (las del mapa que se guarda: en el json, "rails")"""
    c = sorted([x, y] for x, y in CELLS if 0 <= x < w and 0 <= y < h); CELLS.clear()
    return c

def _rec(R):                                               # R que apunta lo que pinta (la sombra nunca cae sobre la barandilla)
    def W(x0, y0, x1, y1, c):
        R(x0, y0, x1, y1, c); _drawn.update((x, y) for y in range(y0, y1) for x in range(x0, x1))
    return W

def _fall(x0, y0, x1, y1, ground):                         # pieza de cara a camara: cada fila esta a (ground - y) del suelo
    for y in range(y0, y1 + (1 if y1 >= ground else 0)):  # (si llega al suelo, tambien la fila del suelo: la sombra sale pegada)
        h = ground - y
        for x in range(x0, x1): _sh.add((x + round(h * KX), ground + round(h * KY)))
def _top(x0, y0, x1, y1):                                  # pasamanos de un lateral (dibujado HS px por encima de su base)
    for y in range(y0, y1):
        for x in range(x0, x1): _sh.add((x + round(HS * KX), y + HS + round(HS * KY)))
def _post(x, base):                                        # poste (de su base a lo alto): sombra en diagonal, de 2 px de ancho
    for k in range(HS + 1):                                #   como los barrotes de los tramos de frente
        for dx in (0, 1): _sh.add((x + dx + round(k * KX), base + round(k * KY)))

def rail_h_px(R, x0, x1, Yb, cap_l, cap_r, pal=None, shadow=True):   # de frente: postes y pasamanos de acero (Yb: la base)
    # pal: (luz, sombra, oscuro) para otra pintura (p. ej. la naranja de la balsa del Muelle); shadow=False: sin sombra
    rl, rm, rp = pal or (RL, RM, RP)
    R = _cells(R)
    if shadow: R = _rec(R)
    def D(a, b, c, d, col):
        R(a, b, c, d, col)
        if shadow: _fall(a, b, c, d, Yb)
    if shadow: _frames.append((x0, Yb - HS, x1, Yb))
    D(x0, Yb - 13, x1, Yb - 12, rl); D(x0, Yb - 12, x1, Yb - 11, rm); D(x0, Yb - 6, x1, Yb - 5, rm)   # pasamanos: arriba luz, abajo sombra; barra media, a media altura
    n = max(0, round((x1 - x0) / 8) - 1)                   # postes repartidos por igual de punta a punta (el ultimo hueco, hasta
    for i in range(1, n + 1):                              #   la esquina o el extremo, como los demas)
        px = x0 + round(i * (x1 - x0) / (n + 1)) - 1
        D(px, Yb - 11, px + 1, Yb, rm); D(px + 1, Yb - 11, px + 2, Yb, rp)   # barrote: izquierda, el tono del pasamanos en sombra; derecha, mas oscuro
    for cap, px in ((cap_l, x0), (cap_r, x1 - 3)):         # poste de remate en los extremos sueltos
        if cap: D(px, Yb - 13, px + 3, Yb, rp); D(px, Yb - 13, px + 1, Yb, rm); D(px, Yb - 13, px + 3, Yb - 12, rl)   # (su tapa, con luz)

def rail_v_px(R, X, y0, y1, yk, cap_t, cap_b):             # lateral visto en 3/4: el pasamanos (su base, HS px mas abajo)
    # cap_b (extremo suelto abajo): el pasamanos acaba HS px antes del final y el ultimo poste baja de el hasta el suelo, con
    # su cara de delante en sombra (mira hacia abajo); su sombra une la base con la del pasamanos
    R = _rec(_cells(R))
    if cap_b: y1 = yk - HS
    R(X + 1, y0, X + 3, y1, RL); R(X + 3, y0, X + 4, y1, RM); _top(X + 2, y0, X + 4, y1)
    for y in range(y0, y1): _sh.add((X + 2 + round(6 * KX), y + HS + round(6 * KY)))   # la barra media (tapada por el pasamanos): su sombra
    for base in range(y0 + HS, (y1 + 1) if cap_b else (y1 + HS)):                # los barrotes (bajo el pasamanos): cada 8 px contados
        if base % 8 == 0: _post(X + 2, base)                                     #   desde la esquina (con poste al final, ninguno a su altura)
    if cap_t:                                                                    # arranque suelto: su poste queda tapado por el
        R(X + 1, y0, X + 4, y0 + 1, "#c3ccd8")                                   #   pasamanos; la sombra sigue hasta el arranque,
        for y in range(y0, y0 + HS):                                             #   con un barrote en el extremo y los de en medio
            for x in range(X + 2, X + 4): _sh.add((x + round(HS * KX), y + round(HS * KY)))
        for base in range(y0, y0 + HS):
            if base == y0 or base % 8 == 0: _post(X + 2, base)
    if cap_b:
        R(X + 1, y1, X + 3, yk - 1, RM); R(X + 3, y1, X + 4, yk - 1, RP); R(X + 1, y1, X + 4, y1 + 1, RL)   # poste: como el pasamanos, en sombra
        R(X, yk - 1, X + 5, yk, RD)                                                                         # su pie en el suelo
        _post(X + 2, yk)                                                         # (una sombra, como cada barrote)

def corner_fix(R, X, Yb, kind, side):                      # remate de la esquina en L (X: columna del lateral)
    D = _rec(_cells(R))                                    # (contornos del poste de la esquina: su sombra es la del poste)
    _post(X + 2, Yb)                                       # el poste de la esquina (tapado por el pasamanos): una sombra, como cada barrote
    KD = RD; outer = X if side == "r" else X + 4; inner = X + 4 if side == "r" else X
    if side == "l": outer = -99                                                 # (a la derecha el canto es la sombra: la pone cast)
    if kind == "top":                                                           # el lateral baja desde el tramo de atras (y va delante)
        D(outer, Yb - 13, outer + 1, Yb, KD); D(inner, Yb - 11, inner + 1, Yb - 5, KD)      # contorno del poste de la esquina (fuera, recto)
        D(inner, Yb - 11, inner + 1, Yb - 10, RD); D(inner, Yb - 6, inner + 1, Yb - 5, RM)   # los travesanos llegan hasta el poste
        if side == "r": D(X + 3, Yb - 13, X + 5, Yb - 11, RL)                   # el pasamanos dobla sin costura
        else: D(X, Yb - 13, X + 1, Yb - 11, RL)
        D(inner, Yb - 5, inner + 1, Yb, KD)                                     # el poste baja hasta el suelo
    else:                                                                       # el lateral llega desde atras al tramo de delante
        D(outer, Yb - 13, outer + 1, Yb, KD)                                    # canto de fuera seguido hasta abajo
        D(X + 1, Yb - 11, X + 3, Yb, RL); D(X + 3, Yb - 11, X + 4, Yb, RM)   # poste de la esquina hasta el suelo
        if side == "l": D(X + 3, Yb - 13, X + 4, Yb - 11, RM)   # el lado en sombra del lateral sigue de arriba abajo

def fence(h_runs, v_runs):
    """una barandilla entera, con sus esquinas rematadas como en el Helipuerto y el Muelle: tramos de frente h_runs [(R, x0, x1, Yb)] y laterales
    v_runs [(R, X, y0, y1, wall)] (px; X, la columna del lateral; R, la capa de cada tramo; wall: arranca de un muro, sin poste). Donde un
    lateral empieza o acaba en el extremo de un tramo de frente (a la misma altura), van juntos: el tramo acaba justo en el lateral y el lateral
    llega a su pasamanos, con su pieza de esquina (pintada en la capa del tramo); los extremos sueltos llevan su poste"""
    def joint(X, Y):                                       # (el tramo de frente con un extremo en ese lateral, a esa altura, y hacia donde sigue)
        for R, x0, x1, Yb in h_runs:
            if Yb == Y and abs(x0 - X) <= 1: return R, "r"
            if Yb == Y and abs(x1 - (X + 4)) <= 1: return R, "l"
        return None
    ends = set()
    for R, X, y0, y1, wall in v_runs:
        top, bot = joint(X, y0), joint(X, y1)
        Y0 = y0 if top else (y0 - HS if wall else y0)
        Y1, YK = (y1 - 11, y1 - 5) if bot else (y1, y1)
        rail_v_px(R, X, Y0, Y1, YK, not top and not wall, not bot)
        ends |= {(X, y0) for _ in [0] if top} | {(X, y1) for _ in [0] if bot}
    for R, x0, x1, Yb in h_runs:                           # (los tramos de frente, por encima en las esquinas)
        cl = not any(abs(x0 - X) <= 1 and (X, Yb) in ends for _, X, *_ in v_runs)
        cr = not any(abs(x1 - (X + 4)) <= 1 and (X, Yb) in ends for _, X, *_ in v_runs)
        rail_h_px(R, x0, x1, Yb, cl, cr)
    for R, X, y0, y1, wall in v_runs:                      # las esquinas: arriba, el lateral arranca del pasamanos; abajo, llega a el
        if (j := joint(X, y0)):
            rail_v_px(j[0], X, y0 - HS, y0, y0, False, False); corner_fix(j[0], X, y0, "top", j[1])
        if (j := joint(X, y1)): corner_fix(j[0], X, y1, "bot", j[1])

def cast(layer, ground=None, blend=False):
    """Pinta en una capa (layer(): la de ese momento) la sombra de todo lo dibujado desde la ultima vez, nunca sobre la propia
    barandilla ni dentro del marco de un tramo de frente (entre sus barras se ve lo de detras). ground: mascara de lo que
    recibe sombra (el suelo pisable: asi no cae en paredes, caras ni el vacio). Sin blend, solo donde la capa esta vacia (el
    suelo esta debajo, en otra capa); con blend, se mezcla con lo que ya hay (el suelo de una pasarela, en la misma capa)."""
    import numpy as np
    from PIL import Image
    img = layer(); a = np.asarray(img).copy(); H, W = a.shape[:2]; al = SH[3] / 255
    for x, y in _sh:
        if not (0 <= x < W and 0 <= y < H) or (x, y) in _drawn or (ground is not None and not ground[y, x]): continue
        if any(f[0] <= x < f[2] and f[1] <= y < f[3] for f in _frames): continue
        if a[y, x, 3] == 0: a[y, x] = SH
        elif blend: a[y, x, :3] = (a[y, x, :3] * (1 - al) + np.array(SH[:3]) * al).astype(np.uint8)
    _sh.clear(); _frames.clear(); _drawn.clear()
    img.paste(Image.fromarray(a, "RGBA"), (0, 0))
