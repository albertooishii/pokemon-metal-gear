#!/usr/bin/env python3
"""El jeep de la huida (MGS1, cap. 26): el diseno del autor (variante 1 de work/gemini/jeep_v3/, la de Gemini redibujada ya a su tamano de juego
sobre la rejilla del diseno 1 de jeep_sur: 49 x 71 px de arte, unas 3 x 4,5 casillas; sus pixeles, con su paleta limpia, en
work/gemini/jeep_v3/1_px.png), visto desde arriba mirando hacia abajo, sin girarlo ni reducirlo:
  - el jeep va siempre recto: solo se animan las ruedas. Filas 0 y 3 (abajo y arriba): las bandas de las cuatro ruedas avanzan (4 fotogramas);
    filas 1 y 2 (izquierda y derecha: esquivando), las de delante inclinadas (// o \\) y girando igual.
  - los volcados del choque del final ($jeep_volcado): el mismo jeep boca abajo (work/gemini/jeep_volcado/, sobre la misma rejilla),
    quieto; mirando abajo, la variante 1 (el de Snake), y a los lados, la 3 (el de Liquid).
Los que van en el (Snake de pie tras la ametralladora; el conductor al volante) no se dibujan aqui: sus sitios, en RIDERS
(work/blocks/jeep_riders.json): de cuerpo entero, Snake de pie en el pasillo de debajo del asiento de atras y el conductor sentado. Encima
de cada uno, en una capa aparte, lo del jeep que le tapa, con los mismos pixeles en su sitio de un fotograma de 128x160 (MGJeep las pone justo
encima de cada pasajero): la ametralladora en las dos; a Snake, los pies dentro del hueco (FOOTWELL: los respaldos de delante y el canal); al
conductor, solo el volante (WHEEL, recortado por su contorno: sin el cojin de alrededor).
Uso: PYTHONPATH=tools/pilfix python3 tools/jeep_sprite.py [--install] -> work/capturas/jeep_nuevo.png (y el GIF jeep_nuevo.gif)"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw

SRC = "work/gemini/jeep_v3/1_px.png"
SRC_WRECK = ["work/gemini/jeep_volcado/1_px.png", "work/gemini/jeep_volcado/3_px.png"]   # (los volcados: las variantes 1 y 3, elegidas por el autor)
FW, FH = 64, 80                                                                 # (el lienzo de cada fotograma, en px de arte; en el juego, x2)
# lo que asoma de cada rueda por fuera del guardabarros: una tira (filas y0..y1; columnas: el contorno de fuera y la banda), sin sus puntas
# redondeadas, que no se tocan. Atras, 2 columnas de banda; delante, 1
STRIPS = {"rear_l": (15, 28, 0, [1, 2]), "rear_r": (15, 28, 48, [47, 46]), "front_l": (50, 64, 0, [1]), "front_r": (50, 64, 48, [47])}
OUT_C, RUB, LUG, HI = (13, 16, 26, 255), (40, 42, 36, 255), (74, 73, 57, 255), (100, 100, 72, 255)
RIDERS = {"gunner": [23.5, 27], "driver": [35.5, 45]}                           # (donde van los pies de cada uno en el jeep, px de arte desde arriba
                                                                                #   izq.: Snake, centrado en el arma (columnas 21-26), en el pasillo; el
                                                                                #   conductor, en su asiento, con la cintura en lo alto del volante)
GUN = (18, 26, 14, 44)                                                          # (la ametralladora: columnas y filas del jeep; dentro, lo que no es
OLIVE = {(85, 86, 58), (99, 97, 66), (133, 131, 92), (114, 112, 74), (110, 107, 71)}   #   chapa verde oliva: el gris oscuro y su contorno)
FOOTWELL = (18, 28, 23, 31)                                                     # (entero: los respaldos de delante y el canal, delante de los pies de Snake)
WHEEL = (29, 39, 36, 42)                                                        # (el volante: lo de ese recuadro que no es el cojin de alrededor, el que se
CUSHION = {(133, 131, 92), (85, 86, 58), (99, 97, 66)}                          #   llega por sus colores desde sus esquinas de arriba)
FRONTS = {"jeep_tirador": "FOOTWELL", "jeep_volante": "WHEEL"}                  # (las capas: Graphics/Pictures/<nombre>.png)

def jeep():
    return np.array(Image.open(SRC).convert("RGBA"))

def tread(y, k, phase):
    """la banda: una barra cada 4 filas (con su brillo en la columna de fuera), que baja con phase (rodando hacia abajo)"""
    r = (y - phase) % 4
    return (HI if k == 0 else LUG) if r == 0 else LUG if r == 1 else RUB

def roll(j, phase, steer=0):
    """las bandas de las cuatro ruedas, en el fotograma phase (0-3); steer -1/1: las de delante, escalonadas (// o \\) por detras del
    guardabarros. Lo demas del jeep, tal cual"""
    body = np.pad(j, ((0, 0), (1, 1), (0, 0))); tires = np.zeros_like(body)    # (un pixel de margen a cada lado: la rueda girada asoma)
    for name, (y0, y1, xo, xs) in STRIPS.items():
        xo, xs = xo + 1, [x + 1 for x in xs]
        front = name.startswith("front")
        oxs = {}
        for y in range(y0, y1 + 1):
            for x in [xo] + xs: body[y, x] = 0                                # (la tira sale del jeep: va por detras)
            third = (y - y0) * 3 // (y1 - y0 + 1)                              # (arriba, en medio, abajo)
            dx = (steer * (1 - third)) if front else 0                         # (/: arriba a la derecha, abajo a la izquierda)
            out = 1 if xo < xs[0] else -1                                      # (hacia donde queda el guardabarros)
            ox, inner = xo + dx, xs[-1] + out                                  # el contorno, corrido; la banda, de el hasta el guardabarros:
            tires[y, ox] = OUT_C                                               #   asoma una columna mas o se mete debajo, sin huecos
            for k, x in enumerate(range(ox + out, inner, out)): tires[y, x] = tread(y, k, phase)
            oxs[y] = ox
        # cerrado: donde asoma de mas, el contorno sigue por la punta (arriba y abajo) y por cada escalon, como en las demas
        sticks = lambda y: (xo - oxs[y]) * out                                 # (cuanto asoma hacia fuera esa fila)
        def close(y, a, b):
            for x in range(min(a, b), max(a, b) + 1): tires[y, x] = OUT_C
        for y in range(y0 + 1, y1 + 1):
            if sticks(y - 1) > sticks(y): close(y, oxs[y], oxs[y - 1])
            elif sticks(y) > sticks(y - 1): close(y - 1, oxs[y - 1], oxs[y])
        if sticks(y0) > 0: close(y0, xo, oxs[y0])                             # (la punta, en la primera y la ultima fila de la tira: encima
        if sticks(y1) > 0: close(y1, xo, oxs[y1])                             #   y debajo de ella no hay rueda)
    keep = body[..., 3] > 0; tires[keep] = body[keep]
    return tires

def frame(j, phase, steer):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = (FW - j.shape[1]) // 2, FH - j.shape[0] - 3
    d.ellipse((ox + 1, oy + j.shape[0] - 8, ox + j.shape[1] - 1, oy + j.shape[0] + 3), fill=(10, 14, 22, 90))   # su sombra en el suelo
    im.alpha_composite(Image.fromarray(roll(j, phase, steer)), (ox, oy))
    return im, (ox + 1, oy)                                                     # (donde cae el jeep: roll le pone un pixel de margen)

def front(j, off, part):
    """lo del jeep que tapa a un pasajero (la ametralladora y FOOTWELL o WHEEL), en un fotograma (FW x FH) alineado con los del jeep"""
    m = np.zeros(j.shape[:2], bool)
    x0, x1, y0, y1 = GUN
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): m[y, x] = j[y, x, 3] > 0 and tuple(j[y, x, :3]) not in OLIVE
    if part == "FOOTWELL":
        x0, x1, y0, y1 = FOOTWELL; m[y0:y1 + 1, x0:x1 + 1] = True
    else:
        x0, x1, y0, y1 = WHEEL; cushion = set(); todo = [(y0, x0), (y0, x1)]
        while todo:
            y, x = todo.pop()
            if (y, x) in cushion or not (y0 - 3 <= y <= y1 and x0 <= x <= x1) or tuple(j[y, x, :3]) not in CUSHION: continue
            cushion.add((y, x)); todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): m[y, x] |= (y, x) not in cushion
    g = np.zeros_like(j); g[m] = j[m]
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); im.alpha_composite(Image.fromarray(g), off)
    return im

def main():
    j = jeep()
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for r, steer in enumerate((0, -1, 1, 0)):                                   # (abajo, izquierda, derecha, arriba: como las filas de un charset)
        for c in range(4):
            fr, off = frame(j, c, steer); sheet.alpha_composite(fr, (c * FW, r * FH))
    riders = {k: [off[0] + x, off[1] + y] for k, (x, y) in RIDERS.items()}    # (en el lienzo del fotograma)
    # vista previa (x3) con los sitios de los que van en el (solo las marcas: sus sprites los pone el juego) y el GIF
    prev = Image.new("RGBA", sheet.size, (70, 78, 86, 255)); prev.alpha_composite(sheet); pd = ImageDraw.Draw(prev)
    for c in range(4):
        for r in range(4):
            for k, (x, y) in riders.items(): pd.rectangle((c * FW + x - 1, r * FH + y - 1, c * FW + x + 1, r * FH + y + 1), outline=(240, 80, 80))
    prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("work/capturas/jeep_nuevo.png")
    frames = []
    for r, n in ((0, 8), (1, 8), (0, 4), (2, 8)):
        for k in range(n):
            f = Image.new("RGBA", (FW, FH), (70, 78, 86, 255)); f.alpha_composite(sheet.crop(((k % 4) * FW, r * FH, (k % 4 + 1) * FW, (r + 1) * FH)))
            frames.append(f.resize((FW * 4, FH * 4), Image.NEAREST).convert("RGB"))
    frames[0].save("work/capturas/jeep_nuevo.gif", save_all=True, append_images=frames[1:], duration=90, loop=0)
    json.dump({"frame": [FW * 2, FH * 2], "riders": {k: [x * 2, y * 2] for k, (x, y) in riders.items()}}, open("work/blocks/jeep_riders.json", "w"))
    print("-> work/capturas/jeep_nuevo.png y .gif", riders)
    # los volcados (el choque del final): el mismo jeep boca abajo, quieto; mirando abajo o arriba, la variante 1 (el de Snake), y a los
    # lados, la 3 (el de Liquid)
    ws = [Image.open(f).convert("RGBA") for f in SRC_WRECK]
    wreck = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for r in range(4):
        im = ws[0] if r in (0, 3) else ws[1]                                   # (mirando abajo o arriba, la 1; a los lados, la 3: el de Liquid)
        cell = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(cell)
        ox, oy = (FW - im.width) // 2, FH - im.height - 3
        d.ellipse((ox + 1, oy + im.height - 8, ox + im.width - 1, oy + im.height + 3), fill=(24, 34, 58, 70))   # (su sombra en la nieve)
        cell.alpha_composite(im, (ox, oy))
        for c in range(4): wreck.alpha_composite(cell, (c * FW, r * FH))
    pv = Image.new("RGBA", (FW * 2, FH), (226, 232, 240, 255)); pv.alpha_composite(wreck.crop((0, 0, FW, FH)), (0, 0))
    pv.alpha_composite(wreck.crop((0, FH, FW, FH * 2)), (FW, 0)); pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save("work/capturas/jeep_volcado.png")
    if "--install" in sys.argv:
        wreck.resize((wreck.width * 2, wreck.height * 2), Image.NEAREST).save("game/Graphics/Characters/$jeep_volcado.png")
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("game/Graphics/Characters/$jeep.png")
        for name, part in FRONTS.items(): front(j, off, part).resize((FW * 2, FH * 2), Image.NEAREST).save(f"game/Graphics/Pictures/{name}.png")
        print("-> game/Graphics/Characters/$jeep.png y game/Graphics/Pictures/", ", ".join(FRONTS))

if __name__ == "__main__":
    main()
