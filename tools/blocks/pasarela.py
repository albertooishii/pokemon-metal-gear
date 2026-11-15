"""Piezas del 2F de las naves (Hangar de tanques, almacen de cabezas nucleares), en px de arte (16 por casilla).
Cada funcion recibe R(x0, y0, x1, y1, color) del lienzo que la usa:
  flight_up: escalera que sube hacia arriba (4 peldanos por casilla, con luz arriba); flight_down, la que baja hacia arriba
  flight_grating: tramo de rejilla que sube hacia arriba (zancas con oxido, peldanos huecos; para los desechos, el Hangar...)
  stairs_down / stairs_up (+ stairs_up_shadow): escaleras de lado entre pisos, de chapa (sobre la del ETS)
  stairs_front_up / stairs_front_down: las de frente entre pisos (la Torre A): sube hasta lo alto de la pared; baja por un paso bajo ella
  wall_ladder: escalerilla contra un muro (la del Hangar de tanques), que se pierde arriba en una boca oscura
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

def flight_down(R, X0, X1, Y0, Y1):                                             # escalera que baja hacia arriba (hacia el fondo: el pasillo de escaleras
    n = (Y1 - Y0) // 4                                                          #   del alto horno, MGS1): vistas desde arriba, las huellas y, en su
    for k in range(n):                                                          #   borde del fondo, el corte del peldano, en sombra; cuanto mas abajo
        yy = Y0 + k * 4; lit = 0.5 + 0.5 * k / max(1, n - 1)                   #   (mas al fondo), mas oscuras
        sh = lambda c: tuple(int(v * lit) for v in hexc(c))
        R(X0 + 1, yy, X1 - 1, yy + 1, sh("#2a3038")); R(X0 + 1, yy + 1, X1 - 1, yy + 2, sh("#c3ccd8"))
        R(X0 + 1, yy + 2, X1 - 1, yy + 4, sh("#a6b1c1"))
    R(X1 - 1, Y0, X1, Y1, "#323844")

TS = [hexc(c) for c in ("#272c35", "#363d49", "#454d5b", "#58616d", "#76808e", "#949eab")]   # acero de la torre, de oscuro a claro
RUST = [hexc(c) for c in ("#4f4238", "#64513f", "#74604c")]                             # oxido apagado (las vigas de obra de B/N)
def flight_grating(R, X0, X1, Y0, Y1, seed=5):
    """Tramo de rejilla de la Torre de comunicaciones (sobre la escalera oscura del kit, ETS v2.5): zancas de acero con manchas de
    oxido a los lados (4 px) y peldanos de rejilla (4 por casilla): canto macizo con luz y la huella de barrotes con huecos, por los
    que se ve lo oscuro de debajo; los de arriba, mas cerca de la luz (mas claros). Las barandillas, aparte (barandilla.py)."""
    import random
    r = random.Random(seed)
    for xs, cols in ((X0, (TS[0], TS[2], TS[3], TS[4])), (X1 - 4, (TS[3], TS[2], TS[1], TS[0]))):   # zancas (luz por la izquierda)
        for i, c in enumerate(cols): R(xs + i, Y0, xs + i + 1, Y1, c)
        for y in range(Y0 + 2, Y1 - 2, 5):
            if r.random() < 0.7:
                x = xs + 1 + r.randrange(2); R(x, y, x + 1, y + 1, RUST[1]); R(x, y + 1, x + 1, y + 2, RUST[0])
    x0, x1 = X0 + 4, X1 - 4; n = (Y1 - Y0) // 4
    for k in range(n):
        yy = Y0 + k * 4; lit = 1 - k / max(1, n - 1) * 0.45
        sh = lambda c: tuple(int(v * lit) for v in c)
        R(x0, yy, x1, yy + 1, sh(TS[5])); R(x0, yy + 3, x1, yy + 4, sh(TS[0]))              # canto con luz; abajo, la sombra del de debajo
        R(x0, yy + 1, x1, yy + 3, "#161b1f")                                                # los huecos (lo de debajo, oscuro, no negro)
        for x in range(x0, x1, 3): R(x, yy + 1, x + 1, yy + 2, sh(TS[3])); R(x, yy + 2, x + 1, yy + 3, sh(TS[2]))   # barrotes
        if r.random() < 0.5: x = r.randrange(x0, x1); R(x, yy, x + 1, yy + 1, sh(RUST[2]))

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

def crawl_mouth(R, xc, y, face):                                                 # boca para entrar gateando, a ras de suelo en el canto de un
    def H(a, b, y0, y1, c):                                                      #   muro (la del conducto del Hangar): xc, el canto (px); y, la
        R(*((xc + a, y0, xc + b, y1) if face < 0 else (xc - b, y0, xc - a, y1)), c)   #   fila; face: -1, se abre a la izquierda (el muro, a su
    Y0, Y1 = y * A + 4, y * A + 17                                               #   derecha); 1, a la derecha. Hueco a la altura de Snake gateando
    H(0, 12, Y0 - 2, Y1 + 2, "#6f7a8a"); H(0, 12, Y0 - 2, Y0 - 1, "#9aa5b4")     # marco: arriba con luz,
    H(0, 12, Y1, Y1 + 2, "#566170"); H(0, 12, Y1 + 1, Y1 + 2, "#3d4652")          # abajo el labio (en sombra)
    H(0, 10, Y0, Y1, "#0d1116"); H(0, 10, Y0, Y0 + 3, "#1b2129")                  # hueco oscuro
    H(-6, 0, Y1 + 1, Y1 + 3, (8, 12, 22, 90))                                    # (su sombra, en el suelo)

def deck_face(R, fx0, fy0, fx1, fy1):
    for k, yy in enumerate(range(fy0, fy1)):
        f = k / (fy1 - fy0 - 1); R(fx0, yy, fx1, yy + 1, lerp("#4a555c", "#262d33", f))
    for xx in range(fx0, fx1, 32): R(xx, fy0, xx + 1, fy1 - 3, "#3a444a"); R(xx + 1, fy0, xx + 2, fy1 - 3, "#56626a")
    for yy in range(fy0 + 14, fy1 - 10, 16): R(fx0, yy, fx1, yy + 1, "#323b41")            # juntas horizontales
    for xx in range(fx0 + 8, fx1 - 8, 16): R(xx, fy0 + 12, xx + 8, fy0 + 15, "#1d2328")      # rejillas de ventilacion
    R(fx0, fy0, fx1, fy0 + 2, "#8995a0"); R(fx0, fy1 - 3, fx1, fy1, "#1e2328")

# ---------- escaleras de lado entre pisos (la Torre A: cada piso, un mapa, como las torres de Pokemon; se cambia al pisarlas) ----------
# sobre la escalera oscura del kit (ETS v2.5, 160,22496), con peldanos de chapa (manchas de desgaste del ETS y algo de oxido) y las zancas
# de acero. Pintan en una imagen RGBA (px de arte); la que baja es un hueco en el suelo, la que sube va contra la pared del fondo
def _sh(c, k): return tuple(int(v * k) for v in c)
def _mix(a, b, f): return tuple(int(x * (1 - f) + y * f) for x, y in zip(a, b))
def _stains(px, x0, y0, w, h, lit, seed):
    import random
    r = random.Random(seed + 40)
    for _ in range(h // 5):
        x, y = x0 + 1 + r.randrange(w - 2), y0 + r.randrange(h - 2)
        for k in range(r.randrange(1, 3)): px[x, y + k] = _sh(TS[3], lit) + (255,)
    if r.random() < 0.4: px[x0 + 1 + r.randrange(w - 2), y0 + h - 3] = _sh(RUST[1], lit) + (255,)

def stairs_down(img, X0, Y0, right=True, n=8, sw=6, drop=3):
    """la que baja: hueco de 3x3 casillas en el suelo (X0, Y0: su esquina de arriba a la izquierda); n peldanos de sw px que bajan hacia
    la derecha (right) o la izquierda, cada uno drop px mas hondo y mas oscuro; arriba, la zanca de enfrente en escalones. Se entra por el
    lado que queda a ras del suelo (el contrario)"""
    px = img.load(); W = n * sw; Hh = 3 * A
    for i in range(n):
        x0 = X0 + (i * sw if right else W - (i + 1) * sw); lit = 1 - i / (n - 1) * 0.8; d = 2 + (i + 1) * drop
        for x in range(x0, x0 + sw):
            for y in range(Y0, Y0 + d):
                px[x, y] = (TS[4] if y < Y0 + 2 else _mix(TS[3], TS[0], min(1, (y - Y0) / (2 + n * drop) + i / n * 0.6))) + (255,)
            for y in range(Y0 + d, Y0 + Hh): px[x, y] = _sh(TS[4], lit) + (255,)
            lo, hi = x == (x0 if right else x0 + sw - 1), x == (x0 + sw - 1 if right else x0)
            if lo or hi:
                for y in range(Y0 + d, Y0 + Hh): px[x, y] = _sh(TS[1] if lo else TS[4], lit) + (255,)   # la sombra del de arriba; el canto
        _stains(px, x0, Y0 + d, sw, Hh - d, lit, i)
        if i % 3 == 1: px[x0 + 2, Y0 + 2 + d // 2] = RUST[1] + (255,); px[x0 + 3, Y0 + 2 + d // 2] = RUST[0] + (255,)
    for x in range(X0, X0 + W): px[x, Y0 + Hh - 1] = TS[0] + (255,)             # el corte del suelo de delante
    xe = X0 + W - 2 if right else X0                                            # el lado del fondo del hueco, en sombra
    for y in range(Y0, Y0 + Hh):
        for x in range(xe, xe + 2): px[x, y] = TS[0] + (255,)

def stairs_up(img, X0, Yw, right=True, n=8, sw=6, wd=16):
    """la que sube: en diagonal contra la pared del fondo (como las de las casas de B/N, a 45 grados) hasta lo alto de la pared (3 filas);
    X0, su arranque por la izquierda; Yw, el pie de la pared; sube hacia la derecha (right) o la izquierda; wd, el ancho del tramo. Los
    peldanos de arriba se van oscureciendo (se pierden en lo alto) y su fondo, contra la pared, en sombra; delante, la zanca, con su cara
    hasta el suelo. Sin barandilla"""
    px = img.load(); run = n * sw
    hx = lambda x: (x - X0 + 1) if right else (X0 + run - x)
    for i in range(n):
        x0 = X0 + (i * sw if right else run - (i + 1) * sw); r = (i + 1) * sw; lit = 1 - (i / (n - 1)) ** 1.3 * 0.75
        for x in range(x0, x0 + sw):
            lo, hi = x == (x0 if right else x0 + sw - 1), x == (x0 + sw - 1 if right else x0)
            for y in range(Yw - r, Yw - r + wd): px[x, y] = _sh(TS[5] if lo else TS[1] if hi else TS[4], lit) + (255,)
            px[x, Yw - r] = _sh(TS[5], lit) + (255,)
        _stains(px, x0, Yw - r + 1, sw, wd - 4, lit, i)
        for x in range(x0, x0 + sw):
            for k, f in enumerate((0.55, 0.68, 0.8, 0.9)): px[x, Yw - r + k] = _sh(px[x, Yw - r + k][:3], f) + (255,)
    for x in range(X0, X0 + run):
        top = Yw + wd - hx(x) - 2; k = 1 - ((hx(x) - 1) / (run - 1)) ** 1.3 * 0.75
        for y in range(top, Yw + wd):
            c = TS[5] if y == top else TS[4] if y < top + 3 else _mix(TS[3], TS[1], (y - top - 3) / max(1, Yw + wd - top - 4))
            px[x, y] = _sh(c, k if y < top + 3 else 1) + (255,)
        px[x, Yw + wd - 1] = TS[0] + (255,)
        if (x * 7) % 17 == 0 and Yw + wd - top > 10: px[x, top + 6] = RUST[1] + (255,); px[x, top + 7] = RUST[0] + (255,)

def stairs_up_shadow(img, X0, Yf, right=True, run=48, KX=0.35, KY=0.6):
    """la sombra de la que sube en el suelo de delante (Yf, su linea): su perfil proyectado abajo a la derecha, como las barandillas,
    con el borde suave. Antes de pintar la escalera"""
    from PIL import Image, ImageDraw
    hx = lambda x: (x - X0 + 1) if right else (X0 + run - x)
    pts = [(X0, Yf), (X0 + run, Yf)] + [(x + KX * hx(x), Yf + KY * hx(x)) for x in range(X0 + run - 1, X0 - 1, -1)]
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(x + 2, y + 2) for x, y in pts], fill=(8, 12, 22, 45)); od.polygon(pts, fill=(8, 12, 22, 100)); img.alpha_composite(ov)

# ---------- escaleras de frente entre pisos (la Torre A; las aprobadas): de 3x3 casillas contra la pared del fondo, se entra por abajo ----------
def stairs_front_up(img, X0, Yf, w=3 * A, n=12):
    """la que sube: de la linea del suelo de delante (Yf) a lo alto de la pared (Yf - 6 casillas), n peldanos de chapa (huella con luz,
    contrahuella en sombra, manchas de desgaste), cada vez mas oscuros arriba; zancas de acero con oxido a los lados; su sombra al pie"""
    from PIL import Image, ImageDraw
    px = img.load(); top = Yf - 6 * A; step = (Yf - top) // n
    for k in range(n):
        yb = Yf - k * step; yt = yb - step; lit = 1 - (k / (n - 1)) ** 1.3 * 0.7
        for x in range(X0 + 4, X0 + w - 4):
            for y in range(yt, yb):
                c = TS[5] if y == yt else TS[4] if y < yt + step // 2 else TS[1] if y < yb - 1 else TS[0]
                px[x, y] = _sh(c, lit) + (255,)
        _stains(px, X0 + 4, yt + 1, w - 8, max(3, step // 2 - 1), lit, k)
    for xs, cols in ((X0, (TS[0], TS[2], TS[3], TS[4])), (X0 + w - 4, (TS[3], TS[2], TS[1], TS[0]))):
        for y in range(top, Yf):
            for i, c in enumerate(cols): px[xs + i, y] = c + (255,)
        for y in range(top + 6, Yf - 3, 11): px[xs + 1, y] = RUST[1] + (255,); px[xs + 1, y + 1] = RUST[0] + (255,)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((X0 + 2, Yf, X0 + w + 1, Yf + 3), fill=(8, 12, 22, 100))
    img.alpha_composite(ov)

def stairs_front_down(img, X0, Yf, w=3 * A, n=12, lintel=12):
    """la que baja: un hueco en el suelo (las tres filas de delante de la pared) que sigue por un paso abierto en la parte baja del muro
    (con su marco y el dintel arriba: lintel px por debajo de lo alto de la pared), por debajo de ella; los peldanos bajan hacia el fondo,
    cada vez mas oscuros, y al final, negro. El suelo, cortado: su canto con luz a los lados y delante; dentro, las paredes del hueco
    en sombra (la de la izquierda, mas)"""
    from PIL import Image, ImageDraw
    px = img.load(); top = Yf - 6 * A; Yw = Yf - 3 * A; L = top + lintel; step = (Yf - L) // n
    for y in range(L, Yf):
        for x in range(X0, X0 + w): px[x, y] = (0, 0, 0, 255)                   # (el fondo: negro)
    for k in range(n):
        yb = Yf - k * step; yt = yb - step; lit = 1 - (k / (n - 1)) ** 0.75
        if lit <= 0.04: continue                                                # (los ultimos, ya en el negro)
        for x in range(X0 + 4, X0 + w - 4):
            for y in range(yt, yb): px[x, y] = _sh(TS[5] if y == yt else TS[4] if y < yb - 2 else TS[1], lit) + (255,)
        if lit > 0.35: _stains(px, X0 + 4, yt + 1, w - 8, max(3, step - 3), lit, k + 20)
    for y in range(L, Yf):                                                      # las paredes del hueco (la izquierda, en sombra)
        f = max(0.0, 1 - (Yf - y) / (Yf - L) * 1.05)
        for i in range(4):
            px[X0 + i, y] = _sh(TS[1] if i < 3 else TS[0], f * 0.8) + (255,); px[X0 + w - 4 + i, y] = _sh(TS[2] if i else TS[1], f) + (255,)
    for y in range(Yw, Yf): px[X0, y] = TS[4] + (255,); px[X0 + w - 1, y] = TS[3] + (255,)   # el canto del suelo cortado
    for x in range(X0, X0 + w): px[x, Yf - 1] = TS[5] + (255,)                  # (delante: el borde por donde se baja)
    d = ImageDraw.Draw(img)                                                     # el paso en la pared: su marco y el dintel
    d.rectangle((X0 - 2, L - 3, X0 + w + 1, L - 1), fill=(42, 49, 55)); d.rectangle((X0 - 2, L - 3, X0 + w + 1, L - 3), fill=(120, 132, 140))
    for xs in (X0 - 2, X0 + w): d.rectangle((xs, L - 3, xs + 1, Yw - 1), fill=(42, 49, 55))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((X0, L, X0 + w - 1, L + 5), fill=(8, 12, 22, 120))
    img.alpha_composite(ov)

def wall_ladder(img, lx0, lx1, ytop, ybot, fade_h=A + 6, mouth_h=A, mouth="#0b0e12"):
    """escalerilla contra un muro (la del Hangar de tanques, que sube al conducto): su sombra en el muro, los largueros y los peldanos de
    ytop a ybot; arriba se pierde en la oscuridad (fade_h px) y, encima, la boca oscura (mouth_h px) por donde se entra. En img (RGBA)"""
    from PIL import Image, ImageDraw
    W, H = img.size
    lad = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lad)
    def LR(x0, y0, x1, y1, c): ld.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(hexc(c) + (255,)) if isinstance(c, str) else c)
    LR(lx0 + 3, ytop + 6, lx1 - 3, ybot, (20, 26, 30, 70))                                                      # sombra en el muro
    for xx in (lx0, lx1 - 3): LR(xx, ytop, xx + 3, ybot, "#7c8892"); LR(xx, ytop, xx + 1, ybot, "#a3afb8"); LR(xx + 2, ytop, xx + 3, ybot, "#3a444a")   # largueros
    for yy in range(ytop + 9, ybot - 2, 7): LR(lx0 + 3, yy, lx1 - 3, yy + 2, "#9aa6b0"); LR(lx0 + 3, yy + 1, lx1 - 3, yy + 2, "#56626a")      # peldanos
    img.alpha_composite(lad)
    fade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fdd = ImageDraw.Draw(fade)
    for k, yy in enumerate(range(ytop, ytop + fade_h)):                                                         # se pierde en la oscuridad
        fdd.line((lx0 - 2, yy, lx1 + 1, yy), fill=(11, 14, 18, int(235 * (1 - k / fade_h))))
    img.alpha_composite(fade)
    if mouth_h: ImageDraw.Draw(img).rectangle((lx0 - 2, ytop - mouth_h, lx1 + 1, ytop - 1), fill=hexc(mouth) + (255,))   # la boca, encima
