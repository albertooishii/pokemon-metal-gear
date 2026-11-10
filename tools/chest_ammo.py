#!/usr/bin/env python3
"""Caja de municion de los almacenes (MGS1) que se abre como un cofre: la tapa se levanta y dentro esta el objeto clave.
Hoja de personaje de 4x4 fotogramas de 64x32 de arte (la caja ocupa 9..39 del fotograma: el evento va en la casilla
derecha de las dos que ocupa): fila abajo = cerrada, izquierda/derecha = abriendose, arriba = abierta (con lo de dentro).
Los colores y el dibujo son los de ammo_boxes (tools/blocks/hangar_rooms.py). Salida: work/blocks/chest_ammo.png (dentro una
caja de carton), chest_goggles.png, chest_c4.png (el C4 de la Armeria), chest_vial.png, chest_detector.png, chest_telescope.png (el
Telescopio de la Armeria, el PSG1 de MGS1), chest_rope.png (la Cuerda de escalada, en la base de la Torre A), chest_camera.png (la
Camara de la Armeria Sur, con los colores de su icono: tools/icono_camara.py, version CAMERA_V), chest_empty.png (abierta y vacia, cuando ya se cogio) chest_snake.png (la de tapa roja
con las cosas de Snake en la sala de tortura, MGS1: su traje doblado y sus Poke Ball) y chest_snake_empty.png (la misma, ya vacia).
Con --install, los copia a game/Graphics/Characters."""
import shutil, sys
from PIL import Image, ImageDraw
sys.path.insert(0, "tools")
import icono_camara, icono_stinger
CAMERA_V = "A"
STINGER_V = "C"                                                                 # (la del icono del Stinger: tools/icono_stinger.py)
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(a, b, f): a, b = hexc(a), hexc(b); return tuple(int(p * (1 - f) + q * f) for p, q in zip(a, b))
FW, FH = 64, 32
X0, X1, Y1 = 9, 39, FH - 1                                                      # caja: 30 de ancho
Y0 = Y1 - 21; TOP = Y0 + 9                                                      # tapa (9) y frente
OLIVE = {"top": "#717850", "lit": "#949b6c", "mid": "#5d643f", "in": "#4a5032"}                 # la tapa: oliva o roja
RED = {"top": "#8a3a33", "lit": "#b5635a", "mid": "#6e2c27", "in": "#55221e"}
def frame(stage, inside, dx=0, lid=OLIVE):                                      # 0 cerrada .. 3 abierta (dx: caja desplazada)
    X0, X1 = 9 + dx, 39 + dx
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(a, b, c, e, col): d.rectangle((a, b, c - 1, e - 1), fill=col if isinstance(col, tuple) else hexc(col))
    for k, yy in enumerate(range(TOP + 2, Y1)): R(X0, yy, X1, yy + 1, lerp("#525936", "#3a3f26", k / max(1, Y1 - TOP - 3)))   # frente
    R(X0, TOP, X1, TOP + 2, "#9aa170")                                          # canto iluminado
    R((X0 + X1) // 2 - 6, TOP + 4, (X0 + X1) // 2 + 6, TOP + 6, "#c9c08a")       # rotulo
    for hx in (X0 - 1, X1 - 1): R(hx, TOP + 3, hx + 2, TOP + 7, "#2a2d1c")       # asas
    if stage == 0:
        R(X0, Y0, X1, TOP, lid["top"]); R(X0, Y0, X1, Y0 + 1, lid["lit"]); R(X0 + 1, Y0 + 3, X1 - 1, Y0 + 4, lid["mid"])
        for cx in (X0 + 4, X1 - 7): R(cx, Y0 + 2, cx + 3, Y0 + 6, "#3f442a"); R(cx, Y0 + 2, cx + 3, Y0 + 3, "#a9a77a")   # cierres
        d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#2a2d1c"))
        return im
    R(X0, Y0, X1, TOP, "#1d2014"); R(X0 + 1, Y0 + 1, X1 - 1, Y0 + 3, "#14170e")  # por dentro, en sombra
    if stage == 3 and inside == "box":                                          # lo de dentro: una caja de carton doblada
        R(X0 + 8, Y0 + 3, X1 - 8, TOP - 1, "#b08f5f"); R(X0 + 8, Y0 + 3, X1 - 8, Y0 + 4, "#d2b07a")
        R((X0 + X1) // 2 - 1, Y0 + 3, (X0 + X1) // 2 + 1, TOP - 1, "#8a6a42")
    if stage == 3 and inside == "goggles":                                      # gafas termicas: cinta oliva y dos lentes oscuras con brillo
        R(X0 + 3, Y0 + 4, X1 - 3, Y0 + 6, "#6b7140")                                 # cinta
        R(X0 + 7, Y0 + 2, X1 - 7, TOP, "#4f5559"); R(X0 + 7, Y0 + 2, X1 - 7, Y0 + 3, "#9aa2a6")   # carcasa acero, canto claro
        for lx in (X0 + 9, X0 + 16):
            R(lx, Y0 + 4, lx + 5, TOP - 1, "#2f5a40"); R(lx + 1, Y0 + 4, lx + 3, Y0 + 5, "#8fd0a0")   # lentes verdes con brillo
    if stage == 3 and inside == "chaff":                                        # dos granadas chaff (cuerpo gris, banda roja, espoleta)
        for gx in (X0 + 9, X0 + 17):
            R(gx, Y0 + 3, gx + 5, TOP - 1, "#8d9599"); R(gx, Y0 + 3, gx + 5, Y0 + 4, "#b9c0c3")
            R(gx, Y0 + 5, gx + 5, Y0 + 6, "#b3473c"); R(gx + 2, Y0 + 2, gx + 4, Y0 + 3, "#5b6266")
    if stage == 3 and inside == "c4":                                           # C4: bloque de explosivo plastico con su cinta y el detonador
        R(X0 + 8, Y0 + 3, X1 - 8, TOP - 1, "#cbbf92"); R(X0 + 8, Y0 + 3, X1 - 8, Y0 + 4, "#e6dcb8")
        for tx in (X0 + 11, X1 - 13): R(tx, Y0 + 3, tx + 2, TOP - 1, "#4d5638")
        R(X0 + 15, Y0 + 2, X0 + 19, Y0 + 5, "#5f6878"); R(X0 + 16, Y0 + 3, X0 + 17, Y0 + 4, "#e35548")
    if stage == 3 and inside == "vial":                                         # el Vial: jeringa tumbada (embolo gris, cuerpo verde claro, aguja)
        R(X0 + 5, Y0 + 3, X0 + 7, TOP - 1, "#8d9599"); R(X0 + 7, Y0 + 5, X0 + 10, Y0 + 7, "#6d7579")   # tope y vastago del embolo
        R(X0 + 10, Y0 + 3, X1 - 9, TOP - 1, "#5d7a63"); R(X0 + 11, Y0 + 4, X1 - 10, TOP - 2, "#9fd4a8")   # cuerpo con el liquido
        R(X0 + 11, Y0 + 4, X1 - 10, Y0 + 5, "#d6f0da")                               # brillo
        R(X1 - 9, Y0 + 5, X1 - 7, Y0 + 7, "#8d9599"); R(X1 - 7, Y0 + 5, X1 - 3, Y0 + 6, "#c9cfd2")   # punta y aguja
    if stage == 3 and inside == "detector":                                     # detector de minas: aparato verde azulado con su pantalla y antena
        R(X0 + 9, Y0 + 2, X1 - 9, TOP - 1, "#1f6b55"); R(X0 + 10, Y0 + 3, X1 - 10, TOP - 2, "#2fa47f")
        R(X0 + 12, Y0 + 3, X1 - 12, TOP - 2, "#9ee6c8"); R(X0 + 13, Y0 + 4, X1 - 13, TOP - 3, "#3f5f52")   # pantalla con su aro claro
        R(X1 - 9, Y0 + 2, X1 - 5, Y0 + 3, "#c9cfd2"); R(X1 - 5, Y0 + 1, X1 - 4, Y0 + 2, "#e0a040")         # antena con su punta
    if stage == 3 and inside == "telescope":                                    # el Telescopio de Pokemon, tumbado: la lente a la izquierda (aro
        Y, YL, YD, OL, IN = "#bdb24a", "#e6d98c", "#8a8236", "#5c5730", "#1d2014"   #   amarillo, cristal azul con la reticula roja), el cuerpo
        RD, RL, RK, B, BL = "#bf4f48", "#d98580", "#843634", "#6fa9cf", "#d9eef8"   #   amarillo y la correa roja con su ocular; del icono, apagado
        o = X0 + 3
        R(o + 9, Y0 + 3, o + 19, Y0 + 9, Y); R(o + 9, Y0 + 3, o + 19, Y0 + 4, YL); R(o + 9, Y0 + 8, o + 19, Y0 + 9, YD)   # cuerpo
        R(o + 18, Y0 + 2, o + 23, Y0 + 9, RD); R(o + 18, Y0 + 2, o + 23, Y0 + 3, RL); R(o + 18, Y0 + 7, o + 23, Y0 + 9, RK)   # correa
        R(o + 18, Y0 + 3, o + 19, Y0 + 7, RK)
        R(o + 23, Y0 + 4, o + 26, Y0 + 8, Y); R(o + 23, Y0 + 4, o + 26, Y0 + 5, YL); R(o + 23, Y0 + 7, o + 26, Y0 + 8, YD)   # ocular
        R(o + 25, Y0 + 5, o + 26, Y0 + 7, OL)
        R(o, Y0 + 1, o + 9, Y0 + 9, Y); R(o, Y0 + 1, o + 9, Y0 + 2, YL); R(o, Y0 + 2, o + 1, Y0 + 4, YL)   # aro de la lente, con luz arriba
        R(o, Y0 + 8, o + 9, Y0 + 9, YD); R(o + 8, Y0 + 2, o + 9, Y0 + 9, YD)                              #   y sombra
        for cx, cy in ((o, Y0 + 1), (o + 8, Y0 + 1), (o, Y0 + 8), (o + 8, Y0 + 8)): R(cx, cy, cx + 1, cy + 1, IN)   # (redondeado)
        R(o + 2, Y0 + 3, o + 7, Y0 + 7, B); R(o + 3, Y0 + 2, o + 6, Y0 + 8, B)                            # cristal, redondo
        R(o + 3, Y0 + 2, o + 6, Y0 + 3, OL); R(o + 2, Y0 + 3, o + 3, Y0 + 4, OL)                          # (el aro le da sombra arriba)
        R(o + 3, Y0 + 3, o + 4, Y0 + 4, BL); R(o + 4, Y0 + 5, o + 6, Y0 + 6, RD)                          # brillo y reticula roja
    if stage == 3 and inside == "suit_balls":                                   # las cosas de Snake (sala de tortura): su traje de infiltracion doblado
        def suit(x0, x1):                                                         #   y sus Poke Ball
            R(x0, Y0 + 2, x1, TOP - 1, "#3d4a5c"); R(x0, Y0 + 2, x1, Y0 + 3, "#6d7f96")          # traje de infiltracion, doblado: luz arriba
            R(x0, Y0 + 5, x1, Y0 + 6, "#2c3644"); R(x0 + 2, Y0 + 3, x0 + 4, TOP - 1, "#4c5b70")   #   y el pliegue
        def ball(x):                                                              # Poke Ball de 5x5: roja arriba, blanca abajo, boton
            R(x + 1, Y0 + 2, x + 4, Y0 + 3, "#e0584c"); R(x, Y0 + 3, x + 5, Y0 + 4, "#c8403a")
            R(x, Y0 + 4, x + 5, Y0 + 5, "#3a3030"); R(x, Y0 + 5, x + 5, Y0 + 6, "#e8e8e0"); R(x + 1, Y0 + 6, x + 4, Y0 + 7, "#c8c8c0")
            R(x + 2, Y0 + 4, x + 3, Y0 + 5, "#f4f4ee")
        suit(X0 + 3, X0 + 15); ball(X0 + 17); ball(X0 + 23)
    if stage == 3 and inside == "rope":                                         # la Cuerda de escalada (la de su icono): enrollada (dos
        C = {"o": "#2c301e", "d": "#3e4828", "m": "#626e3e", "l": "#808c54", "L": "#aab478", "h": "#14170e"}   #   vueltas trenzadas
        COIL = ["....oooooooooooo....",                                         #   y el hueco del rollo), verde oliva, con la
                "..ooLlLlLlLlLlLloo..",                                         #   punta hasta su mosqueton de acero
                ".olmlmlmlmlmlmlmlmo.",
                "olmoooooooooooooomlo",
                "omlohhhhhhhhhhhholmo",
                "olmoooooooooooooomlo",
                ".omlmlmlmlmlmlmlmlo.",
                "..oodmdmdmdmdmdmoo..",
                "....oooooooooooo...."]
        cx0, cy0 = X0 + 3, Y0 + 1
        for dy, row in enumerate(COIL):
            for dx, ch in enumerate(row):
                if ch in C: R(cx0 + dx, cy0 + dy, cx0 + dx + 1, cy0 + dy + 1, C[ch])
        R(cx0 + 19, cy0 + 5, cx0 + 22, cy0 + 6, C["m"]); R(cx0 + 19, cy0 + 6, cx0 + 22, cy0 + 7, C["o"])   # la punta, al mosqueton
        R(X1 - 5, Y0 + 3, X1 - 2, Y0 + 8, "#343a42"); R(X1 - 5, Y0 + 3, X1 - 4, Y0 + 7, "#c4ccd4")   # el mosqueton
        R(X1 - 4, Y0 + 4, X1 - 3, Y0 + 6, "#20262b")
    if stage == 3 and inside == "camera":                                       # la Camara (la de su icono), tumbada mirando arriba: el cuerpo,
        o, dk, md, lt, tp = icono_camara.CAM[CAMERA_V]; r, R_, W = icono_camara.RING   #   el objetivo con su brillo y el visor
        g, G, H = icono_camara.GLASS[CAMERA_V]
        C = {"o": o, "d": dk, "m": md, "l": lt, "t": tp, "r": r, "R": R_, "W": W, "g": g, "H": H}
        MINI = [".oooooooooooooo.",
                "otttttttttttttto",
                "olllrrrrllllggol",
                "ommrRgggRmmmmmmo",
                "ommrWgHgRmmmmmmo",
                "oddrRRRRRdddddmo",
                ".ooorrrrroooooo."]
        cx0, cy0 = X0 + 7, Y0 + 1
        for dy, row in enumerate(MINI):
            for dx, ch in enumerate(row):
                if ch in C: R(cx0 + dx, cy0 + dy, cx0 + dx + 1, cy0 + dy + 1, C[ch][:3] + (255,))
    if stage == 3 and inside == "stinger":                                      # el Stinger (el de su icono), tumbado: el tubo con la luz arriba,
        o, dk, md, ml, lt = icono_stinger.TUBES[STINGER_V]; st = icono_stinger.STEEL   #   los aros, la boca oscura a la derecha y la mira de acero encima
        tx0, tx1, ty = X0 + 3, X1 - 3, Y0 + 3
        for k, c in enumerate((o, lt, ml, md, dk, o)): R(tx0, ty + k, tx1, ty + k + 1, c + (255,))
        for rx in (tx0, tx1 - 3): R(rx, ty, rx + 3, ty + 6, o + (255,)); R(rx + 1, ty + 1, rx + 2, ty + 5, md + (255,))   # los aros
        R(tx1 - 1, ty + 2, tx1, ty + 4, o + (255,))
        R(tx0 + 14, ty - 2, tx0 + 20, ty + 1, st[2] + (255,)); R(tx0 + 14, ty - 2, tx0 + 20, ty - 1, st[3] + (255,)); R(tx0 + 18, ty - 1, tx0 + 20, ty, (150, 200, 210, 255))   # la mira
    lh = {1: 4, 2: 8, 3: 11}[stage]                                             # la tapa, levantandose hacia atras (se ve su cara de dentro)
    R(X0, Y0 - lh, X1, Y0 + 1, lid["mid"]); R(X0, Y0 - lh, X1, Y0 - lh + 1, lid["lit"])
    R(X0 + 1, Y0 - lh + 2, X1 - 1, Y0, lid["in"])
    d.rectangle((X0, Y0 - lh, X1 - 1, Y0), outline=hexc("#2a2d1c"))
    d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#2a2d1c"))
    return im
# chest_vial: la caja centrada en la casilla del evento (dx 8), no entre dos casillas (carpa medica, bajo la cruz roja)
for name, inside, dx, lid in [] if __name__ != "__main__" else (("chest_ammo", "box", 0, OLIVE), ("chest_goggles", "goggles", 0, OLIVE), ("chest_c4", "c4", 0, OLIVE),
                              ("chest_vial", "vial", 8, OLIVE), ("chest_detector", "detector", 0, OLIVE), ("chest_telescope", "telescope", 0, OLIVE),
                              ("chest_rope", "rope", 0, OLIVE), ("chest_camera", "camera", 0, OLIVE), ("chest_stinger", "stinger", 0, OLIVE), ("chest_empty", None, 0, OLIVE), ("chest_empty_c", None, 8, OLIVE), ("chest_snake", "suit_balls", 0, RED), ("chest_snake_empty", None, 0, RED)):   # (vacia: ya cogido;
                                                                                                                                    #   la de Snake: su traje y sus Poke Ball)
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for row, stage in enumerate((0, 1, 2, 3)):                                  # abajo, izquierda, derecha, arriba
        for col in range(4): sheet.alpha_composite(frame(stage, inside, dx, lid), (col * FW, row * FH))
    sheet.resize((FW * 8, FH * 8), Image.NEAREST).save(f"work/blocks/{name}.png")
    if "--install" in sys.argv: shutil.copy(f"work/blocks/{name}.png", f"game/Graphics/Characters/{name}.png")   # (todos los cofres del juego)
    print(f"{name}.png")
