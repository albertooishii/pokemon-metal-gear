# El muñeco de mapa del Ninja (ninja.png, todo plateado) con sus colores de MGS1 (referencias/ninja_figura.jpg): el casco gris claro con su
# luz roja, el traje azul oscuro y placas cobrizas en hombros, rodillas y tobillos. Se recolorea por tonos (los de Gemini, con ruido):
# contorno, oscuro, medio, claro y brillo; la cabeza (hasta el cuello, la fila mas estrecha) en gris claro y el resto en azul
import numpy as np
from PIL import Image
a = np.asarray(Image.open("work/backup_sprites/ninja_plateado.png").convert("RGBA").resize((128, 128), Image.NEAREST)).copy()
C = 32
HELM = {"#": (40, 44, 58), "d": (84, 90, 104), "m": (128, 134, 146), "l": (176, 181, 190), "h": (210, 214, 220)}
STEEL = {"#": (40, 44, 56), "d": (96, 104, 116), "m": (140, 148, 160), "l": (186, 194, 204), "h": (222, 228, 234)}   # la katana
BLUE = {"#": (18, 24, 54), "d": (34, 50, 104), "m": (48, 70, 140), "l": (66, 96, 170), "h": (98, 128, 196)}
COPPER = {"#": (70, 34, 18), "d": (140, 70, 34), "m": (176, 98, 48), "l": (204, 128, 70), "h": (228, 160, 100)}
def tone(p):
    r, g, b = [int(v) for v in p[:3]]
    if r > 200 and g < 130: return "R"
    l = (r + g + b) / 3
    return "#" if l < 45 else "d" if l < 95 else "m" if l < 130 else "l" if l < 175 else "h"
out = a.copy()
for rr in range(4):
    for cc in range(4):
        f = a[rr * C:(rr + 1) * C, cc * C:(cc + 1) * C]; o = out[rr * C:(rr + 1) * C, cc * C:(cc + 1) * C]
        m = f[..., 3] > 0
        rows = [y for y in range(C) if m[y].any()]; top, bot = rows[0], rows[-1]
        width = {y: m[y].sum() for y in rows}
        neck = min(range(top + 9, top + 17), key=lambda y: (width.get(y, 99), -y))   # (el cuello: la fila mas estrecha bajo el casco)
        if rr == 0: neck += 1                                           # (de frente, la barbilla del casco llega una fila mas abajo)
        tor = [np.nonzero(m[y])[0] for y in range(neck + 1, min(neck + 5, bot))]
        tx0, tx1 = min(t.min() for t in tor), max(t.max() for t in tor)    # (lo ancho del torso: de lado, lo que sale de el es la katana)
        for y in rows:
            xs = np.nonzero(m[y])[0]
            for x in xs:
                t = tone(f[y, x])
                if t == "R": continue                                   # (la luz roja, tal cual)
                if y <= neck: pal = HELM
                else:
                    pal = BLUE
                    edge = min(x - xs.min(), xs.max() - x)
                    if y in (neck + 1, neck + 2) and edge <= 2: pal = COPPER        # hombros
                    if y in (bot - 5, bot - 1) and t != "#": pal = COPPER          # rodillas y tobillos
                    if rr in (1, 2) and (x < tx0 - 1 or x > tx1 + 1): pal = STEEL
                o[y, x, :3] = pal[t]
Image.fromarray(out).resize((256, 256), Image.NEAREST).save("game/Graphics/Characters/ninja.png")
