#!/usr/bin/env python3
"""La mancha de Otacon cuando se mea encima (MGS1, cap. 9): un charco que oscurece la moqueta, semitransparente, bajo el sentado
(otacon_suelo). Va en la casilla de debajo de el (el fotograma, de dos casillas de alto, cubre la suya y la de abajo) y en el suelo:
bajo los personajes (evento "Charco": escenas.rb). Charset de 4 filas, una por tamano (abajo, izquierda, derecha, arriba: crece al girarla en la escena; arriba, la del
todo). En pixel de arte (32x32 por fotograma, x2 en el juego): interior y un borde mas suave, sin difuminar. La misma, en cemento
mojado (gris oscuro: en el verde no se notaba), para la que deja el cachorro de Meryl en la caja de carton (la Cueva).
Y la del ketchup, roja, bajo Snake tumbado en la celda (la fuga con el Ketchup: tools/tortura_events.rb).
Salida: work/capturas/otacon_mancha.png/.gif y mancha_ketchup.png y, con --install, Graphics/Characters/otacon_mancha.png,
mancha_cemento.png y mancha_ketchup.png.
Uso: python3 tools/otacon_mancha.py [--install]"""
import sys
from PIL import Image
AW = 32
CX, CY = 18.5, 16.5                                                     # bajo el asiento (otacon_suelo, en la casilla de arriba), hacia abajo
X_MIN = 8                                                               # (no pasa bajo el cristal de la salita, a la izquierda)
WET, EDGE = (24, 42, 33, 165), (24, 42, 33, 90)                         # la moqueta mojada, mas oscura (y el borde, a medias)
CEMENT = (26, 32, 36, 175), (26, 32, 36, 95)                            # (el cemento mojado)
KETCHUP = (150, 22, 20, 200), (150, 22, 20, 115)                       # y el ketchup de Snake en la celda (la fuga: tortura_events.rb), bajo el,
KETCHUP_C = (16, 9)                                                    #   tumbado: el evento, en la casilla de debajo (como el de Otacon; si no, se
                                                                       #   cortaba recto por abajo); mas grande que el, que asome a los lados
KSIZES = [(9, 4), (12, 5.5), (14, 6.5), (15.5, 7.5)]
SIZES = [(4.5, 3), (7, 4.5), (9, 6), (10.5, 7)]

def frame(rx, ry, wet=WET, edge=EDGE, c=(CX, CY), size=(AW, AW), lo=(X_MIN, 0)):   # (c: centro; lo: de donde empieza el suelo)
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    for y in range(lo[1], size[1]):
        for x in range(lo[0], size[0]):
            dx, dy = (x + 0.5 - c[0]) / rx, (y + 0.5 - c[1]) / ry
            dx += 0.12 * ((x * 7 + y * 3) % 5 - 2) / rx                    # (el borde, algo irregular)
            d = dx * dx + dy * dy
            if d <= 0.62: im.putpixel((x, y), wet)
            elif d <= 1.0: im.putpixel((x, y), edge)
    return im

def charset(frames):
    sheet = Image.new("RGBA", (AW * 4, AW * 4), (0, 0, 0, 0))
    for r, f in enumerate(frames):
        for c in range(4): sheet.alpha_composite(f, (c * AW, r * AW))
    return sheet.resize((AW * 8, AW * 8), Image.NEAREST)
if __name__ == "__main__":                                              # (tools/jefe_cadaver.py solo usa frame)
    frames = [frame(*s) for s in SIZES]
    if "--install" in sys.argv:
        charset(frames).save("game/Graphics/Characters/otacon_mancha.png")
        charset([frame(*s, *CEMENT) for s in SIZES]).save("game/Graphics/Characters/mancha_cemento.png")
        charset([frame(*s, *KETCHUP, c=KETCHUP_C, lo=(0, 0)) for s in KSIZES]).save("game/Graphics/Characters/mancha_ketchup.png")
    # el ketchup: en el suelo de la celda, con Snake tumbado encima mirando abajo, al crecer (x3)
    cell = Image.open("work/blocks/tortura_preview.png").convert("RGBA").crop((6 * 32, 21 * 32, 10 * 32, 25 * 32))
    sn = Image.open("game/Graphics/Characters/snake_sin_crouch.png").convert("RGBA").crop((0, 0, 64, 64))
    kshots = []
    for f in [None] + [frame(*s, *KETCHUP, c=KETCHUP_C, lo=(0, 0)) for s in KSIZES]:
        im = cell.copy()
        if f: im.alpha_composite(f.resize((64, 64), Image.NEAREST), (32 + 16 - 32, 3 * 32 + 32 - 64))   # (una casilla por debajo de el)
        im.alpha_composite(sn, (32 + 16 - 32, 2 * 32 + 32 - 64))
        kshots.append(im.resize((im.width * 3, im.height * 3), Image.NEAREST))
    krow = Image.new("RGB", ((kshots[0].width + 12) * len(kshots), kshots[0].height), (22, 26, 30))
    for k, s_ in enumerate(kshots): krow.paste(s_, (k * (s_.width + 12), 0))
    krow.save("work/capturas/mancha_ketchup.png")
    # vista para el autor: en su sitio (x 8, y 3: entre la salita y las taquillas), con Otacon sentado encima, x3
    ota = Image.open("game/Graphics/Characters/otacon_suelo.png").convert("RGBA").crop((0, 0, 64, 64))
    bg = Image.open("work/blocks/lab_preview.png").convert("RGBA").crop((6 * 32, 1 * 32, 12 * 32, 6 * 32))
    shots = []
    for f in [None] + frames:
        im = bg.copy()
        if f: im.alpha_composite(f.resize((64, 64), Image.NEAREST), (2 * 32 - 16, 4 * 32 - 64))   # (la mancha, en y 4)
        im.alpha_composite(ota, (2 * 32 - 16, 3 * 32 - 64))   # (Otacon en y 3: fila 2 del recorte)
        shots.append(im.resize((im.width * 3, im.height * 3), Image.NEAREST))
    row = Image.new("RGB", ((shots[0].width + 12) * len(shots), shots[0].height), (22, 26, 30))
    for k, s in enumerate(shots): row.paste(s, (k * (s.width + 12), 0))
    row.save("work/capturas/otacon_mancha.png")
    seq = [shots[0]] * 3 + shots[1:] + [shots[-1]] * 6
    seq[0].convert("RGB").save("work/capturas/otacon_mancha.gif", save_all=True, append_images=[s.convert("RGB") for s in seq[1:]], duration=220, loop=0)
    print("mancha lista")
