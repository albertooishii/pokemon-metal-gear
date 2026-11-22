#!/usr/bin/env python3
"""El jeep de la huida (MGS1, cap. 26): el diseno del autor (variante 1 de work/gemini/jeep_v3/, la de Gemini redibujada ya a su tamano de juego
sobre la rejilla del diseno 1 de jeep_sur: 49 x 71 px de arte, unas 3 x 4,5 casillas; sus pixeles, con su paleta limpia, en
work/gemini/jeep_v3/1_px.png), visto desde arriba mirando hacia abajo, sin girarlo ni reducirlo:
  - el jeep va siempre recto: solo se animan las ruedas. Filas 0 y 3 (abajo y arriba): las bandas de las cuatro ruedas avanzan (4 fotogramas);
    filas 1 y 2 (izquierda y derecha: esquivando), las de delante inclinadas (// o \\) y girando igual.
  - los volcados del choque del final ($jeep_volcado): el mismo jeep boca abajo (work/gemini/jeep_volcado/, sobre la misma rejilla),
    quieto; mirando abajo, la variante 1 (el de Snake), y a los lados, la 3 (el de Liquid).
La ametralladora (MGS1: atras, apuntando hacia atras, a Liquid) va en el propio jeep, apuntando hacia arriba, detras de Snake: la de
1_px.png, que apuntaba hacia abajo por el pasillo, se quita (sin_arma: el asiento de atras, el pasillo, el respaldo del conductor y la punta
del capo, rellenados desde el propio jeep) y se pone volteada (gun_up: la caja de municion sin voltear, con la luz arriba), con las
empunaduras en la fila GUN_ROW; el canon sobresale por detras del jeep (por eso el lienzo es mas alto: FH).
Los que van en el (Snake de pie en el pasillo, tras la ametralladora; el conductor al volante) no se dibujan aqui: sus sitios, en RIDERS
(work/blocks/jeep_riders.json), de cuerpo entero. Al conductor le tapa el volante (WHEEL, recortado por su contorno, sin el cojin de
alrededor): va en una capa aparte, Graphics/Pictures/jeep_volante.png, alineada con el fotograma (MGJeep la pone encima de el).
Uso: PYTHONPATH=tools/pilfix python3 tools/jeep_sprite.py [--install] -> work/capturas/jeep_nuevo.png (y el GIF jeep_nuevo.gif)"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw

SRC = "work/gemini/jeep_v3/1_px.png"
SRC_WRECK = ["work/gemini/jeep_volcado/1_px.png", "work/gemini/jeep_volcado/3_px.png"]   # (los volcados: las variantes 1 y 3, elegidas por el autor)
FW, FH = 64, 86                                                                 # (el lienzo de cada fotograma, en px de arte; en el juego, x2)
# lo que asoma de cada rueda por fuera del guardabarros: una tira (filas y0..y1; columnas: el contorno de fuera y la banda), sin sus puntas
# redondeadas, que no se tocan. Atras, 2 columnas de banda; delante, 1
STRIPS = {"rear_l": (15, 28, 0, [1, 2]), "rear_r": (15, 28, 48, [47, 46]), "front_l": (50, 64, 0, [1]), "front_r": (50, 64, 48, [47])}
OUT_C, RUB, LUG, HI = (13, 16, 26, 255), (40, 42, 36, 255), (74, 73, 57, 255), (100, 100, 72, 255)
RIDERS = {"gunner": [24, 31], "driver": [35, 45]}                             # (donde van los pies de cada uno en el jeep, px de arte desde arriba
                                                                                #   izq.: Snake, centrado en el arma, de pie en el pasillo; el conductor,
                                                                                #   en su asiento, con la cintura en lo alto del volante)
# la ametralladora de 1_px.png: las columnas que ocupa en cada fila (de las empunaduras, arriba, a la boca, sobre el capo) y su caja de municion
GUN_SPANS = {16: [22, 26], 17: range(21, 27), 18: range(21, 27), 24: range(21, 26), 25: range(21, 26), 31: range(22, 27), 32: range(22, 27),
             33: range(22, 27), 34: range(21, 28), 35: range(21, 28), 43: range(22, 26), 45: range(23, 26),
             **{y: range(22, 26) for y in (19, 20, 21, 22, 23, 26, 27, 28, 29, 30, 36, 37)}, **{y: range(23, 25) for y in (38, 39, 40, 41, 42, 44, 46)}}
GUN_BOX = (26, 33, 22, 27)                                                      # (la caja de municion: columnas y filas)
GUN_ROW = 18                                                                    # (la volteada: la fila del jeep de sus empunaduras, a la altura del pecho
                                                                                #   de Snake; la boca, 30 filas mas arriba, por detras del jeep)
WHEEL = (29, 39, 36, 42)                                                        # (el volante: lo de ese recuadro que no es el cojin de alrededor, el que se
CUSHION = {(133, 131, 92), (85, 86, 58), (99, 97, 66)}                          #   llega por sus colores desde sus esquinas de arriba)
SHADE, FLOOR, EDGE = (53, 53, 43, 255), (85, 86, 58, 255), (10, 16, 26, 255)    # (el pasillo: en sombra y su suelo; el borde de los asientos)

def source():
    return np.array(Image.open(SRC).convert("RGBA"))

def jeep():
    """el jeep sin la ametralladora de 1_px.png: lo que tapaba, rellenado desde el propio jeep"""
    src = source(); j = src.copy()
    for y in range(13, 22):                                                     # el asiento de atras: como su columna 18
        j[y, 21:27] = src[y, 18]
    for y in range(22, 43):                                                     # el pasillo: la sombra junto al asiento izquierdo; arriba, en
        for x in range(20, 28): j[y, x] = SHADE if x == 20 or y <= 36 else FLOOR   #   sombra, y abajo, su suelo
    j[22, 22:34] = SHADE                                                        # el hueco de debajo del asiento de atras sigue
    for y in range(23, 28):                                                     # el respaldo del conductor, donde estaba la caja: su borde
        j[y, 28] = EDGE; j[y, 29:34] = src[y, 35]                               #   y su relleno
    j[43, 21:28] = SHADE; j[44, 21:28] = src[44, 18]                            # el salpicadero
    for y in (45, 46): j[y, 21:27] = src[y, 18]                                 # el capo, sin la boca
    return j

def gun_up():
    """la ametralladora de 1_px.png volteada (la boca arriba, las empunaduras abajo), con su caja de municion sin voltear; columnas 18-35"""
    src = source(); g = np.zeros_like(src)
    for y, xs in GUN_SPANS.items():
        for x in xs: g[y, x] = src[y, x]
    up = g[16:47][::-1].copy()
    x0, x1, y0, y1 = GUN_BOX; top = 46 - y1; box = src[y0:y1 + 1, x0:x1 + 1]
    up[top:top + y1 - y0 + 1, x0:x1 + 1] = box
    return up[:, 18:36]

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

def frame(j, phase, steer, gun=None):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = (FW - j.shape[1]) // 2, FH - j.shape[0] - 3
    d.ellipse((ox + 1, oy + j.shape[0] - 8, ox + j.shape[1] - 1, oy + j.shape[0] + 3), fill=(10, 14, 22, 90))   # su sombra en el suelo
    im.alpha_composite(Image.fromarray(roll(j, phase, steer)), (ox, oy))
    if gun is not None: im.alpha_composite(Image.fromarray(gun), (ox + 1 + 18, oy + GUN_ROW - gun.shape[0] + 1))
    return im, (ox + 1, oy)                                                     # (donde cae el jeep: roll le pone un pixel de margen)

def wheel(j, off):
    """lo que tapa al conductor: el volante (WHEEL sin el cojin de alrededor), en un fotograma (FW x FH) alineado con los del jeep"""
    x0, x1, y0, y1 = WHEEL; cushion = set(); todo = [(y0, x0), (y0, x1)]
    while todo:
        y, x = todo.pop()
        if (y, x) in cushion or not (y0 - 3 <= y <= y1 and x0 <= x <= x1) or tuple(j[y, x, :3]) not in CUSHION: continue
        cushion.add((y, x)); todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    g = np.zeros_like(j)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (y, x) not in cushion: g[y, x] = j[y, x]
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); im.alpha_composite(Image.fromarray(g), off)
    return im

def main():
    j, gun = jeep(), gun_up()
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for r, steer in enumerate((0, -1, 1, 0)):                                   # (abajo, izquierda, derecha, arriba: como las filas de un charset)
        for c in range(4):
            fr, off = frame(j, c, steer, gun); sheet.alpha_composite(fr, (c * FW, r * FH))
    riders = {k: [off[0] + x, off[1] + y] for k, (x, y) in RIDERS.items()}    # (en el lienzo del fotograma)
    # el de Liquid ($jeep_liquid): la ametralladora de 1_px.png tal cual, mirando hacia delante (dispara al de Snake, que va delante)
    lsrc = source(); liquid = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for r, steer in enumerate((0, -1, 1, 0)):
        for c in range(4): liquid.alpha_composite(frame(lsrc, c, steer)[0], (c * FW, r * FH))
    lp = Image.new("RGBA", (FW * 2, FH), (70, 78, 86, 255)); lp.alpha_composite(sheet.crop((0, 0, FW, FH))); lp.alpha_composite(liquid.crop((0, 0, FW, FH)), (FW, 0))
    lp.resize((lp.width * 3, lp.height * 3), Image.NEAREST).save("work/capturas/jeep_liquid.png")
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
        liquid.resize((liquid.width * 2, liquid.height * 2), Image.NEAREST).save("game/Graphics/Characters/$jeep_liquid.png")
        wheel(j, off).resize((FW * 2, FH * 2), Image.NEAREST).save("game/Graphics/Pictures/jeep_volante.png")
        print("-> game/Graphics/Characters/$jeep.png, $jeep_liquid.png, $jeep_volcado.png y game/Graphics/Pictures/jeep_volante.png")

if __name__ == "__main__":
    main()
