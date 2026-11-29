"""La estrella de los logros (la de la ficha de agente, tools/ficha.py, y el sello del diploma de las VR Missions, tools/diploma_vr.py):
una estrella de cinco puntas de pixel, dorada apagada (la A, elegida por el autor), con su borde oscuro y la luz arriba a la izquierda.
star() la devuelve a sus pixeles de arte (13x12, con el borde)."""
from PIL import Image

STAR = [".....X.....",
        "....XXX....",
        "....XXX....",
        "XXXXXXXXXXX",
        ".XXXXXXXXX.",
        "..XXXXXXX..",
        "..XXXXXXX..",
        ".XXXX.XXXX.",
        ".XXX...XXX.",
        "XX.......XX"]
GOLD = ((226, 207, 134, 255), (246, 236, 192, 255), (122, 106, 52, 255))   # (relleno, luz y borde)


def star(fill=GOLD[0], light=GOLD[1], dark=GOLD[2]):
    h, w = len(STAR), len(STAR[0])
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0)); px = im.load()
    on = lambda x, y: 0 <= y < h and 0 <= x < w and STAR[y][x] == "X"
    for y in range(h + 2):
        for x in range(w + 2):
            if on(x - 1, y - 1): px[x, y] = fill
            elif any(on(x - 1 + dx, y - 1 + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = dark
    for y in range(h):                                                  # (la luz, arriba a la izquierda de cada punta)
        for x in range(w):
            if on(x, y) and (not on(x - 1, y) or not on(x, y - 1)): px[x + 1, y + 1] = light
    return im
