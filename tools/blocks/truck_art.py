"""Camion de carga del helipuerto y del almacen de cabezas nucleares (MGS1), dibujado a mano a la escala de los mapas (16 px de arte por casilla).
Mira hacia arriba: cabina y capo arriba, caja con la lona verde oliva arqueada sobre sus aros, y detras (abajo) la
lona enrollada, la abertura del alto de Snake con el suelo de la caja, pilotos, parachoques y la rampa de acero.
truck() devuelve una imagen RGBA de 48 x 100: la caja ocupa 48 x 80 (5 casillas) desde y=6; arriba asoma el capo
(6 px) y abajo la rampa (14 px)."""
from PIL import Image, ImageDraw
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
OL = hx("#232920")
def truck(snow=True):                                             # snow=False: bajo techo (el almacen de cabezas nucleares)
    W, H = 48, 100; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=hx(c) if isinstance(c, str) else c)
    T = 6                                                          # y donde empieza la huella (casilla de arriba)
    # ruedas a los lados (asoman), delante y detras
    for wy in (T + 8, T + 52):
        for wx in (1, 42):
            R(wx, wy, wx + 4, wy + 12, OL); R(wx + 1, wy + 1, wx + 3, wy + 11, "#2e3236"); R(wx + 1, wy + 2, wx + 3, wy + 3, "#4a5056")
            for k in range(wy + 4, wy + 11, 3): R(wx + 1, k, wx + 3, k, "#3a3f44")
    # capo y cabina
    d.rounded_rectangle((8, 0, 39, T + 6), 3, fill=hx("#5d6650"), outline=OL)                        # capo
    R(13, 2, 34, 4, "#4c5442"); [R(14, y, 33, y, "#3e4536") for y in (2, 4)]                           # rejilla de ventilacion
    R(9, 1, 38, 1, "#76806a")
    d.rounded_rectangle((6, T + 4, 41, T + 18), 2, fill=hx("#56604a"), outline=OL)                    # techo de la cabina
    if snow: R(8, T + 4, 39, T + 6, "#dfe7f1"); R(9, T + 7, 38, T + 7, "#b9c5d6")                      # nieve en el techo
    else: R(8, T + 4, 39, T + 5, "#76806a")                                                           # (sin ella: su canto con luz)
    R(9, T + 14, 38, T + 17, "#2f3a44"); R(9, T + 14, 38, T + 14, "#5f7a8e")                          # luna trasera de la cabina
    for mx in (2, 42):                                                                              # retrovisores
        R(mx, T + 8, mx + 3, T + 12, OL); R(mx + 1, T + 9, mx + 2, T + 11, "#8a949c")
    # lona sobre los aros (lados rectos): centro con luz, lados en sombra, aros marcados y nieve encima
    top, bot = T + 18, T + 50
    d.rounded_rectangle((4, top, 43, bot + 2), 5, fill=hx("#5f6a50"), outline=OL)
    for x in range(5, 43):                                                                          # sombreado por columnas
        f = abs(x - 23.5) / 19
        c = tuple(int(a * (1 - f) + b * f) for a, b in zip(hx("#8a9470")[:3], hx("#56604a")[:3])) + (255,)
        R(x, top + 2, x, bot, c)
    R(8, top + 1, 39, top + 1, "#a3ac88")                                                             # canto de arriba con luz
    for hy in (top + 9, top + 18, top + 27):                                                          # aros (tensan la lona)
        R(5, hy, 42, hy, "#4a533f"); R(7, hy + 1, 40, hy + 1, "#98a17c")
    for wx, wy in ((14, top + 5), (30, top + 13), (19, top + 22)):                                    # arrugas suaves
        R(wx, wy, wx + 5, wy, "#737c5c")
    if snow:
        d.rounded_rectangle((8, top, 39, top + 4), 2, fill=hx("#dfe7f1")); R(9, top + 4, 38, top + 4, "#b9c5d6")    # nieve sobre la lona
        R(14, top + 5, 20, top + 5, "#c9d3e0"); R(27, top + 5, 31, top + 5, "#c9d3e0")
    # trasera: lona enrollada, laterales y la abertura (alta como Snake)
    rb = bot + 3                                                                                     # lona enrollada
    d.rounded_rectangle((5, rb - 1, 42, rb + 4), 2, fill=hx("#6e7858"), outline=OL); R(7, rb, 40, rb, "#a3ac88"); R(7, rb + 3, 40, rb + 3, "#4f583f")
    for tx_ in (12, 35): R(tx_, rb - 1, tx_, rb + 6, "#c9bf98")                                       # cuerdas
    fy0, fy1 = rb + 5, T + 80                                                                        # cara de atras
    R(4, fy0, 43, fy1 - 1, "#4a5240"); R(4, fy0, 4, fy1 - 1, OL); R(43, fy0, 43, fy1 - 1, OL)
    for x in (9, 38): R(x, fy0 + 1, x, fy1 - 6, "#3d4535")                                            # costillas
    ox0, ox1, oy0 = 15, 32, fy1 - 26                                                                # abertura: 18 de ancho, 26 de alto
    R(ox0 - 1, oy0 - 1, ox1 + 1, fy1 - 4, "#2d3327")                                                  # marco
    R(ox0, oy0, ox1, fy1 - 5, "#13171a")                                                              # interior oscuro
    R(ox0, oy0, ox1, oy0 + 3, "#1d2328")
    for k, y in enumerate(range(fy1 - 12, fy1 - 4, 2)): R(ox0 + 1, y, ox1 - 1, y, "#2a2f33")          # tablas del suelo de la caja
    R(ox0 + 2, oy0 + 8, ox0 + 3, oy0 + 15, "#262b2f"); R(ox1 - 3, oy0 + 8, ox1 - 2, oy0 + 15, "#262b2f")   # bancos
    R(4, fy1 - 4, 43, fy1, "#3a3f44"); R(4, fy1 - 4, 43, fy1 - 4, "#6a7076"); R(4, fy1, 43, fy1, OL)     # parachoques
    for lx in (7, 38):                                                                              # pilotos
        R(lx, fy1 - 9, lx + 3, fy1 - 6, OL); R(lx + 1, fy1 - 8, lx + 2, fy1 - 7, "#b84a3c")
    # rampa de acero: baja recta hasta el suelo
    ry0 = fy1 + 1
    for k in range(13):
        f = k / 13; c = tuple(int(v * (1 - f * 0.45)) for v in hx("#9aa3aa")[:3]) + (255,)
        R(ox0, ry0 + k, ox1, ry0 + k, c)
    for y in range(ry0 + 2, ry0 + 13, 3): R(ox0 + 2, y, ox1 - 2, y, "#6d757c")                        # estrias
    R(ox0, ry0, ox0, ry0 + 12, "#c3cad0"); R(ox1, ry0, ox1, ry0 + 12, "#5b636b"); R(ox0, ry0 + 13, ox1, ry0 + 13, "#3d444b")
    return im
if __name__ == "__main__":
    import sys
    t = truck(); t.save(sys.argv[1] if len(sys.argv) > 1 else "truck.png")
