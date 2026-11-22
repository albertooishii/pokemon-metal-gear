#!/usr/bin/env python3
"""El globo de recogida del viaje rapido del posjuego («Pedir recogida»): se hincha sobre la espalda de Snake y se lo lleva al cielo,
rapidisimo; en el destino baja del cielo colgado de el y, al tocar el suelo, el globo se suelta y se va. Un globo de nailon con su cable
y el arnes; dibujado a pixeles de arte (x2 en el juego), en varios tamanos (hinchandose), con luz arriba a la izquierda y sombra abajo.
Variantes: A con la franja ambar, B con la franja roja. Uso: PYTHONPATH=tools/pilfix python3 tools/globo_recogida.py [--install X]
-> work/capturas/globo_recogida.gif (la animacion, con cada variante) y, con --install, Graphics/Pictures/globo_recogida.png"""
import sys
from PIL import Image, ImageDraw

PAL = {"o": "#2e333a", "d": "#7c858f", "m": "#a9b2bc", "l": "#d3d9df", "w": "#f2f5f7", "n": "#4f5862"}   # contorno, sombra, medio, luz, brillo, red
STRIPE = {"A": ("#b98a3a", "#d9ad5c"), "B": ("#a2503f", "#c47463")}              # la franja: ambar o roja (apagadas)
SIZES = [3, 5, 7, 9, 11]                                                          # (radio: hinchandose; el ultimo, hinchado)
CABLE = 6                                                                          # (px de arte de cable, de la pinza a la espalda)
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

def balloon(r, v):
    """el globo de recogida de radio r: una esfera plateada sombreada por su volumen (luz arriba a la izquierda), con su franja, los gajos
    (meridianos) y, debajo, los cables que se juntan en la pinza (abajo en medio del lienzo). Pequeno (hinchandose): solo la esfera"""
    import math
    C = {k: hexc(c) for k, c in PAL.items()}; s0, s1 = [hexc(c) for c in STRIPE[v]]
    full = r >= 9; drop = r if full else 0
    w, h = 2 * r + 3, 2 * r + 3 + drop + (3 if full else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load()
    cx = cy = r + 1
    L = (-0.45, -0.6, 0.66)
    for y in range(2 * r + 3):
        for x in range(w):
            dx, dy = (x - cx) / (r + 0.5), (y - cy) / (r + 0.5); q = dx * dx + dy * dy
            if q > 1: continue
            if q > (1 - 1.4 / r) ** 2: px[x, y] = C["o"]; continue              # (el contorno, en el tono oscuro del globo)
            nz = math.sqrt(max(0.0, 1 - q)); i = -dx * L[0] * -1 + dy * L[1] * -1 + nz * L[2]
            i = dx * L[0] + dy * L[1] + nz * L[2]
            px[x, y] = C["w"] if i > 0.93 else C["l"] if i > 0.72 else C["m"] if i > 0.42 else C["d"]
            if full:
                lat = math.asin(max(-1, min(1, dy)))                             # la franja, arriba
                if -0.78 < lat < -0.6: px[x, y] = s1 if lat < -0.69 else s0
                for lon in (-0.95, -0.35, 0.35, 0.95):                           # los gajos: meridianos (del polo de abajo)
                    ring = math.sqrt(max(0.0, 1 - dy * dy))
                    if dy > -0.55 and abs(dx - math.sin(lon) * ring) < 0.5 / r: px[x, y] = C["n"]
    if full:                                                                     # los cables, de la base del globo a la pinza
        d = ImageDraw.Draw(im); by = 2 * r + 1; ky = by + drop
        for k in (-r * 0.75, -r * 0.25, r * 0.25, r * 0.75):
            d.line((cx + round(k), by - 1, cx, ky), fill=C["o"])
        d.rectangle((cx - 1, ky, cx + 1, ky + 2), fill=C["o"]); px[cx, ky + 1] = C["d"]   # la pinza
    return im

def install(v):
    """la hoja del juego: los tamanos de SIZES en fila, cada uno en una celda de 24x28 de arte con el nudo abajo en medio (x2)"""
    sheet = Image.new("RGBA", (28 * len(SIZES), 40), (0, 0, 0, 0))
    for i, r in enumerate(SIZES):
        b = balloon(r, v); sheet.alpha_composite(b, (i * 28 + (28 - b.width) // 2, 40 - b.height))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("game/Graphics/Pictures/globo_recogida.png")

def preview():
    snake = Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA").crop((0, 0, 64, 64)).resize((32, 32), Image.NEAREST)
    FW, FH, GY = 64, 120, 104                                                      # (el cuadro, en arte; GY, el suelo)
    frames = []
    def frame(v, sy, r, dust=0, lines=False, cable=True):
        f = Image.new("RGBA", (FW * 2, FH), (52, 60, 74, 255)); d = ImageDraw.Draw(f)
        d.rectangle((0, GY, FW * 2, FH), fill=(70, 80, 96, 255))                  # (el suelo)
        for k, vv in enumerate("AB"):
            x0 = k * FW + 16
            if sy > -40:
                d.ellipse((x0 + 8, GY - 3, x0 + 24, GY + 2), fill=(30, 36, 46, max(0, 160 - int(abs(GY - (sy + 30)) * 3))))   # su sombra en el suelo
                f.alpha_composite(snake, (x0, sy))
            if r:
                b = balloon(r, vv); bx, by = x0 + 16 - b.width // 2, sy + 8 - CABLE - b.height
                if cable: d.line((x0 + 16, by + b.height - 1, x0 + 16, sy + 9), fill=(40, 44, 50, 255))   # el cable, a la espalda
                f.alpha_composite(b, (bx, by))
            if lines:                                                              # (lineas de velocidad)
                for lx in (x0 + 6, x0 + 26, x0 + 13): d.line((lx, sy + 34, lx, sy + 50), fill=(220, 226, 232, 160))
            if dust:
                for dx in (-1, 1): d.ellipse((x0 + 16 + dx * (6 + dust) - 4, GY - 4 - dust // 2, x0 + 16 + dx * (6 + dust) + 4, GY + 1), fill=(200, 206, 214, max(0, 200 - dust * 30)))
        frames.append(f.resize((f.width * 3, f.height * 3), Image.NEAREST))
    sy0 = GY - 30
    for _ in range(6): frame("A", sy0, 0)
    for r in SIZES: frame("A", sy0, r)                                              # se hincha
    for _ in range(3): frame("A", sy0 - 2, SIZES[-1])                              # (tira de el: un pelin arriba)
    for k in range(6): frame("A", sy0 - int((k + 1) ** 2 * 4), SIZES[-1], lines=True)   # ¡chiuuuf! hacia arriba, acelerando
    for _ in range(5): frame("A", -200, 0)
    for k in range(6, 0, -1): frame("A", sy0 - int(k ** 2 * 4), SIZES[-1], lines=True)  # ¡chiuuuf! baja del cielo, frenando
    for d_ in range(1, 6): frame("A", sy0, SIZES[-1] if d_ < 3 else 0, dust=d_)        # toca el suelo: polvo; el globo se suelta
    for k in range(4): frame("A", sy0, 0)
    frames[0].save("work/capturas/globo_recogida.gif", save_all=True, append_images=frames[1:], duration=70, loop=0)
    print("-> work/capturas/globo_recogida.gif")

if __name__ == "__main__":
    preview()
    if "--install" in sys.argv: install(sys.argv[sys.argv.index("--install") + 1])
