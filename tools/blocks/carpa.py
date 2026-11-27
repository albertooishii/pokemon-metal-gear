"""La carpa medica de MGS1 por fuera (la del Helipuerto: lona verde oliva con la cruz roja sobre blanco), en px de arte: tejado a dos
aguas (con luz y, fuera, nieve en la cumbrera), canto, pared de lona en sombra y la entrada con las solapas recogidas; el tejado asoma una
fila por arriba. Recibe R(x0, y0, x1, y1, color) y L(x0, y0, x1, y1, color) del lienzo que la usa. La usan heli_blocks.py y, dentro de
la Torre B (sin nieve ni vientos), torreB_blocks.py; sin la cruz (cross=False), las tiendas de campana de la costa de la isla de Mewtwo"""
A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))

def med_tent(R, L, TENT, TENT_DOOR, snow=True, ropes=True, cross=True):
    def red_cross(cx, cy, w, h):                                # panel blanco (crema, no blanco puro) con la cruz roja
        R(cx - w // 2 - 1, cy - h // 2 - 1, cx + w // 2 + 1, cy + h // 2 + 1, "#8f9276")
        R(cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2, "#d9d7c8"); R(cx - w // 2, cy + h // 2 - 1, cx + w // 2, cy + h // 2, "#b9b7a6")
        a, t = min(w, h) - 4, 2 if min(w, h) < 12 else 3
        R(cx - t // 2 - (t > 2), cy - a // 2, cx + t // 2 + 1, cy + a // 2, "#a3423a"); R(cx - a // 2, cy - t // 2 - (t > 2), cx + a // 2, cy + t // 2 + 1, "#a3423a")
        R(cx - t // 2 - (t > 2), cy + a // 2 - 1, cx + t // 2 + 1, cy + a // 2, "#7a2f2a")
    tx, ty, tw, th = TENT; X0, X1, Y1 = tx * A, (tx + tw) * A, (ty + th) * A
    TOP, EAVE, IN = ty * A - 10, ty * A + 26, 12                  # cumbrera (asoma a la fila de arriba), alero y entrada de los faldones
    for yy in range(TOP, EAVE):                                  # tejado: faldon delantero (con luz, mas claro arriba) y los laterales
        f = (yy - TOP) / (EAVE - TOP - 1)
        xl, xr = X0 + round(IN * (1 - f)), X1 - round(IN * (1 - f))           # contorno del tejado
        hl, hr = xl + round(5 * f), xr - round(5 * f)                          # limatesas: los faldones de los lados a media luz
        if hl > xl: R(xl, yy, hl, yy + 1, lerp("#747b5b", "#646a4e", f)); R(hr, yy, xr, yy + 1, lerp("#6a7153", "#5a6046", f))
        R(hl, yy, hr, yy + 1, lerp("#8f9773", "#767d5c", f))
        for sx in (0.25, 0.5, 0.75):                                            # costuras de la lona (convergen hacia la cumbrera)
            xs = round(hl + (hr - hl) * sx); R(xs, yy, xs + 1, yy + 1, lerp("#7a8261", "#666d50", f))
        R(xl, yy, xl + 1, yy + 1, "#2f3324"); R(xr - 1, yy, xr, yy + 1, "#2f3324")
    R(X0 + IN, TOP - 1, X1 - IN, TOP, "#2f3324")
    if snow:
        R(X0 + IN, TOP, X1 - IN, TOP + 3, "#e3eaf3"); R(X0 + IN + 1, TOP + 3, X1 - IN - 1, TOP + 4, "#b9c5d6")       # nieve en la cumbrera
        for sx, sw in ((X0 + 20, 7), (X0 + 44, 5), (X1 - 26, 6)): R(sx, TOP + 4, sx + sw, TOP + 5, "#cfd8e4")
    R(X0, EAVE, X1, EAVE + 2, "#a7ae8c"); R(X0, EAVE + 2, X1, EAVE + 3, "#4a5039")                              # canto del alero (con luz)
    for k, yy in enumerate(range(EAVE + 3, Y1 - 1)):              # pared de lona en sombra, mas oscura abajo; se abre un poco hacia el suelo
        f = k / (Y1 - EAVE - 5); o = 3 - round(2 * f)
        R(X0 + o, yy, X1 - o, yy + 1, lerp("#5d6449", "#454b35", f))
        for fx in range(X0 + 10, X1 - 8, 16):                                    # pliegues suaves de la lona
            R(fx, yy, fx + 3, yy + 1, lerp("#656c50", "#4b513a", f)); R(fx + 3, yy, fx + 4, yy + 1, lerp("#50563e", "#3d4230", f))
        R(X0 + o, yy, X0 + o + 1, yy + 1, "#2f3324"); R(X1 - o - 1, yy, X1 - o, yy + 1, "#2f3324")
    R(X0 + 1, Y1 - 2, X1 - 1, Y1 - 1, "#363b2a"); R(X0 + 1, Y1 - 1, X1 - 1, Y1, "#2f3324")                       # bajo de la lona
    for px_ in (X0 + 2, X0 + 40, X1 - 3): R(px_ - 1, EAVE + 1, px_ + 1, EAVE + 3, "#c9bf98")                  # lazos de los postes
    if cross: red_cross((X0 + X1) // 2, (TOP + EAVE) // 2 + 2, 18, 14)                                 # cruz en el tejado
    DX0 = TENT_DOOR[0] * A; DX1 = DX0 + A                                                     # entrada del tamano de Snake
    OT = Y1 - 26                                                                               # alto de la entrada: el de Snake (como las demas)
    R(DX0 + 1, OT, DX1 - 1, Y1 - 1, "#151a13"); R(DX0 + 1, OT, DX1 - 1, OT + 4, "#232a1f")     # hueco en sombra
    for fx, sgn in ((DX0 - 1, 1), (DX1 - 2, -1)):                                             # solapas de los lados, recogidas
        R(fx, OT, fx + 3, Y1 - 1, "#7e8664"); R(fx + (2 if sgn > 0 else 0), OT, fx + (3 if sgn > 0 else 1), Y1 - 1, "#4e543c")
    RY = OT - 5                                                                               # lona de la puerta enrollada encima
    R(DX0 - 2, RY, DX1 + 2, RY + 5, "#4e543c")                                                # contorno del rollo
    R(DX0 - 1, RY + 1, DX1 + 1, RY + 4, "#7e8664"); R(DX0 - 1, RY + 1, DX1 + 1, RY + 2, "#a3aa86")   # rollo (luz arriba)
    R(DX0 - 1, RY + 3, DX1 + 1, RY + 4, "#5d6449")
    for tx in (DX0 + 2, DX1 - 3):                                                              # cuerdas que lo atan
        R(tx, RY, tx + 1, RY + 5, "#c9bf98"); R(tx, RY + 5, tx + 1, RY + 8, "#b0a682")
    R(DX0 + 1, Y1 - 2, DX1 - 1, Y1 - 1, "#2a2f22")
    for gx, px_ in ((X0 + 1, X0 - 7), (X1 - 2, X1 + 6)) if ropes else ():                                         # vientos: cuerda al piquete
        L(gx, EAVE + 2, px_, Y1 + 2, (201, 191, 152, 200)); R(px_ - 1, Y1 + 1, px_ + 2, Y1 + 4, "#5b5140")
