"""Piezas del 2F de las naves (Hangar de tanques, almacen de cabezas nucleares), en px de arte (16 por casilla).
Cada funcion recibe R(x0, y0, x1, y1, color) del lienzo que la usa:
  flight_up: escalera que sube hacia arriba (4 peldanos por casilla, con luz arriba)
  grating: rejilla del suelo de la pasarela (en los puentes, con huecos de verdad; maciza donde debajo hay muro)
  deck_face: cara (muro) bajo una pasarela pegada al fondo: acero en sombra, mas oscuro abajo, con juntas y rejillas"""
A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))

def flight_up(R, X0, X1, Y0, Y1):
    n = (Y1 - Y0) // 4
    for k in range(n):
        yy = Y0 + k * 4; lit = 1 - k / max(1, n - 1) * 0.35
        sh = lambda c: tuple(int(v * lit) for v in hexc(c))
        R(X0 + 1, yy, X1 - 1, yy + 1, sh("#a6b1c1")); R(X0 + 1, yy + 1, X1 - 1, yy + 2, sh("#c3ccd8"))   # huella con luz y su canto de delante
        R(X0 + 1, yy + 2, X1 - 1, yy + 3, sh("#323a44")); R(X0 + 1, yy + 3, X1 - 1, yy + 4, sh("#4f5965"))   # contrahuella: arriba, en la sombra
                                                                                # del peldano de encima; abajo, algo menos
    R(X1 - 1, Y0, X1, Y1, "#323844")                                            # (a la izquierda, sin canto: llegan a la barandilla)

def grating(U, clear, upper, solid):                                            # clear(x0, y0, x1, y1): hueco transparente
    for (x, y) in upper:                                                        # rejilla de la pasarela (como la del Helipuerto)
        X, Y = x * A, y * A
        U(X, Y, X + A, Y + A, "#56606c")                                        # el 2F, mas cerca de la luz: mas claro que el suelo
        for xx in range(X + 1, X + A, 3):
            if (x, y) not in solid: clear(xx, Y + 1, xx + 1, Y + A - 1)         # en los puentes, huecos de verdad: se ve lo de debajo
            else: U(xx, Y + 1, xx + 1, Y + A - 1, "#444c58")
        if (x, y - 1) not in upper: U(X, Y, X + A, Y + 4, (8, 12, 22, 110))     # sombra del muro de detras
        if (x - 1, y) not in upper: U(X, Y, X + 2, Y + A - (7 if (x - 1, y + 1) in upper else 0), "#6a7482")   # cantos laterales (luz a la izquierda; acaba tras la barandilla de la esquina)
        if (x + 1, y) not in upper: U(X + A - 2, Y, X + A, Y + A, "#2f3540")

def deck_face(R, fx0, fy0, fx1, fy1):
    for k, yy in enumerate(range(fy0, fy1)):
        f = k / (fy1 - fy0 - 1); R(fx0, yy, fx1, yy + 1, lerp("#4a555c", "#262d33", f))
    for xx in range(fx0, fx1, 32): R(xx, fy0, xx + 1, fy1 - 3, "#3a444a"); R(xx + 1, fy0, xx + 2, fy1 - 3, "#56626a")
    for yy in range(fy0 + 14, fy1 - 10, 16): R(fx0, yy, fx1, yy + 1, "#323b41")            # juntas horizontales
    for xx in range(fx0 + 8, fx1 - 8, 16): R(xx, fy0 + 12, xx + 8, fy0 + 15, "#1d2328")      # rejillas de ventilacion
    R(fx0, fy0, fx1, fy0 + 2, "#8995a0"); R(fx0, fy1 - 3, fx1, fy1, "#1e2328")
