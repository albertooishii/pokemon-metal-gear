"""Barandilla del juego (la del Helipuerto y el 2F: bordillo de hormigon, postes y pasamanos de acero), en px de arte.
Cada funcion recibe R(x0, y0, x1, y1, color): el rectangulo del mapa que la usa (con mezcla en lo semitransparente).
  rail_h_px: tramo de frente; rail_v_px: lateral visto en 3/4; corner_fix: remate de una esquina en L."""
RL, RM, RD, RP = "#a9b4c3", "#6e7888", "#3a414d", "#5d6777"                       # mismo acero que la barandilla del 2F
def rail_h_px(R, x0, x1, Yb, cap_l, cap_r):                    # de frente: bordillo de hormigon, postes y pasamanos de acero
    R(x0, Yb - 4, x1, Yb, "#4a5361"); R(x0, Yb - 5, x1, Yb - 4, "#8d98a8")
    R(x0, Yb - 13, x1, Yb - 11, RL); R(x0, Yb - 11, x1, Yb - 10, RD); R(x0, Yb - 8, x1, Yb - 7, RM)
    for px in range(x0, x1 - 1):
        if px % 8 == 3 and x0 + 6 <= px <= x1 - 10: R(px, Yb - 11, px + 2, Yb - 5, RP); R(px, Yb - 11, px + 1, Yb - 5, "#8d98a8")   # (sin postes pegados a esquinas ni extremos)
    for cap, px in ((cap_l, x0), (cap_r, x1 - 3)):         # poste de remate en los extremos sueltos
        if cap: R(px, Yb - 13, px + 3, Yb - 3, RP); R(px, Yb - 13, px + 1, Yb - 3, RL)
def rail_v_px(R, X, y0, y1, yk, cap_t, cap_b, shadow=True):   # lateral visto en 3/4: una tira seguida (bordillo + pasamanos)
    R(X, y0, X + 5, yk, "#4a5361"); R(X + 1, y0, X + 3, y1, RL); R(X + 3, y0, X + 4, y1, RM)
    if shadow: R(X + 4, y0, X + 7, yk, (6, 10, 18, 90))     # sombra pegada al pasamanos (el bordillo es del color del suelo)
    for cap, yy in ((cap_t, y0), (cap_b, yk - 5)):
        if cap: R(X - 1, yy, X + 6, yy + 5, RP); R(X, yy, X + 4, yy + 1, "#c3ccd8"); R(X - 1, yy + 4, X + 6, yy + 5, RD)

def corner_fix(R, X, Yb, kind, side):                                          # remate de la esquina en L (X: columna del lateral)
    KD, KL = "#4a5361", "#8d98a8"; outer = X if side == "r" else X + 4; inner = X + 4 if side == "r" else X
    if side == "l": outer = -99                                                 # (a la derecha el canto es la sombra del lateral: no se pinta)
    if kind == "top":                                                           # el lateral baja desde el tramo de atras (y va delante)
        R(outer, Yb - 13, outer + 1, Yb, KD); R(inner, Yb - 11, inner + 1, Yb - 5, KD)      # contorno del poste de la esquina (fuera, recto)
        R(inner, Yb - 11, inner + 1, Yb - 10, RD); R(inner, Yb - 8, inner + 1, Yb - 7, RM)   # los travesanos llegan hasta el poste
        if side == "l": R(X + 4, Yb - 13, X + 5, Yb, (6, 10, 18, 90))           # el canto de fuera es la sombra, como mas abajo
        if side == "r": R(X + 3, Yb - 13, X + 5, Yb - 11, RL)                   # el pasamanos dobla sin costura
        else: R(X, Yb - 13, X + 1, Yb - 11, RL)
        R(inner, Yb - 5, inner + 1, Yb - 4, KL); R(inner, Yb - 4, inner + 1, Yb, KD)   # el bordillo llega hasta el poste
    else:                                                                       # el lateral llega desde atras al tramo de delante
        R(outer, Yb - 13, outer + 1, Yb, KD)                                    # canto de fuera seguido hasta abajo
        R(X + 1, Yb - 11, X + 3, Yb - 5, RL); R(X + 3, Yb - 11, X + 4, Yb - 5, RM)   # poste de la esquina hasta el bordillo
        if side == "l": R(X + 3, Yb - 13, X + 4, Yb - 11, RM); R(X + 3, Yb - 5, X + 4, Yb - 4, RM)   # el lado en sombra del lateral sigue de arriba abajo
