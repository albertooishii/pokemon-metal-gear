#!/usr/bin/env python3
"""Hojas correderas para las puertas del mismo mapa (B1), del alto de Snake (encima queda el dintel del muro): cerradas
hacen de muro y al abrirse se meten en el muro hacia la derecha y dejan el hueco entero para pasar.
  door_b1   : puerta de nivel 1 (acero, como el muro, con marco y nervios)
  door_cell : puerta de celda (acero grueso con mirilla, bisagras, ranura de la bandeja y cerrojo); por la mirilla
              (semitransparente) se ve a quien esta detras
  door_block: transparente (cierra las otras casillas del hueco mientras la puerta esta cerrada)
  door_wood_l / door_wood_r: las dos hojas de la puerta doble de madera de la sala del Comandante (MGS1: dorada, de nivel 5), con
              plafones y el tirador de laton en el centro; la izquierda se mete en el muro hacia la izquierda
  door_b1_ice: la door_b1 helada (la de la pasarela entre las torres, en el piso 3 de la Torre A: MGS1, "esa puerta a veces se hiela"): el
              acero apenas tenido de hielo, escarcha a parches y por los cantos, y carambanos colgando de arriba
  door_b1_l / door_b1_r: las dos hojas de acero (las de door_b1, en espejo) de la puerta doble de la sala de tortura (por la que sale
              Liquid, a la sala de la celda)
Charset 4x4 de fotogramas de 18x30 de arte (x2; la hoja 18x28 sobre 2 de umbral): filas = cerrada, abriendo, abriendo, abierta (vacia).
Salida en work/blocks/. Uso: python3 tools/door_full.py"""
import random
from PIL import Image, ImageDraw

FW, FH = 18, 30                                                                 # hoja de 18x28 (la de la primera version) y 2 de umbral abajo
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(c0, c1, f): a, b = hexc(c0), hexc(c1); return tuple(int(a[i] * (1 - f) + b[i] * f) for i in range(3)) + (255,)

ICE = [hexc(c) for c in ("#e6f0f7", "#c4dcec", "#9ec3dc", "#7aa6c4")]           # de claro a oscuro (sin blanco puro)
def frost(im):
    r = random.Random(7); H = FH - 2; P = lambda x, y, c: im.putpixel((x, y), c)
    for y in range(H):                                                           # el acero, con un tono helado (apenas)
        for x in range(FW):
            P(x, y, tuple(int(a * 0.72 + b * 0.28) for a, b in zip(im.getpixel((x, y))[:3], ICE[1])) + (255,))
    for _ in range(12):                                                          # escarcha a parches
        x, y = r.randrange(0, FW - 1), r.randrange(0, H - 1)
        P(x, y, ICE[0]); P(x + 1, y, ICE[1]); P(x, y + 1, ICE[2])
    for y in range(H):                                                           # y por los cantos
        if r.random() < 0.6: P(0, y, ICE[1]); P(1, y, ICE[2])
        if r.random() < 0.5: P(FW - 1, y, ICE[2])
    for x in range(FW):
        P(x, H - 1, ICE[1])
        if r.random() < 0.7: P(x, H - 2, ICE[2])
    for x in range(0, FW, 2):                                                    # carambanos colgando de arriba
        L = r.randrange(2, 7)
        for k in range(L): P(x, k, ICE[0] if k == 0 else ICE[1] if k < L - 1 else ICE[2])
    return im

def leaf(kind):                                                                  # hoja de la primera version: 18 de ancho (1 px dentro del
    if kind == "b1_ice": return frost(leaf("b1"))
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)       # marco a cada lado), 28 de alto, sobre el umbral
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)
    H = FH - 2
    if kind == "wood":                                                           # madera clara dorada: dos plafones y el tirador en el centro
        for k, y in enumerate(range(0, H)): R(0, y, FW, y + 1, lerp("#b8955a", "#8a6a3a", k / (H - 1)))
        R(0, 0, FW, 1, "#dcc08a"); R(0, 0, 1, H, "#c8a870"); R(FW - 1, 0, FW, H, "#5e4626")
        for a, b in ((3, 12), (15, H - 3)):
            R(3, a, FW - 4, b, "#9c7a44"); R(3, a, FW - 4, a + 1, "#6e5230"); R(3, a, 4, b, "#6e5230"); R(3, b - 1, FW - 4, b, "#d0b07a"); R(FW - 5, a, FW - 4, b, "#d0b07a")
        R(FW - 3, 12, FW - 1, 17, "#e8d090"); R(FW - 3, 16, FW - 1, 17, "#7a5a2a")   # tirador de laton, junto a la otra hoja
        return im
    top0, top1 = ("#66737b", "#46515a") if kind == "b1" else ("#6d7880", "#4b555c")
    for k, y in enumerate(range(0, H)): R(0, y, FW, y + 1, lerp(top0, top1, k / (H - 1)))
    R(0, 0, FW, 1, "#95a1a9"); R(0, 0, 1, H, "#86929a"); R(FW - 1, 0, FW, H, "#3a444b")   # canto de luz arriba y a la izquierda
    if kind == "b1":
        R(4, 4, FW - 4, H - 7, "#4f5b63"); R(4, 4, FW - 4, 5, "#7a868e"); R(4, H - 8, FW - 4, H - 7, "#353e45")   # panel hundido
        R(4, 13, FW - 4, 14, "#3d474e"); R(4, 14, FW - 4, 15, "#6f7b83")         # nervio
        R(FW - 5, 9, FW - 3, 13, "#2f373d")                                     # tirador (ranura)
        for y in range(H - 5, H - 1, 2):                                        # franja de aviso abajo
            for x in range(1, FW - 1): im.putpixel((x, y), hexc("#a8913e") if ((x + y) // 2) % 2 == 0 else hexc("#2b3036"))
    else:
        R(4, 9, FW - 4, 14, (26, 33, 38, 110))                                  # mirilla: hueco oscuro que deja ver lo de detras (a la altura de
        for x in (7, 10): R(x, 9, x + 1, 14, "#59656d")                          #   los ojos de quien esta al otro lado; con barrotes)
        R(4, 19, FW - 4, 21, "#363f45")                                         # ranura de la bandeja
        R(FW - 5, 15, FW - 3, 18, "#a7b1b8")                                    # cerrojo
    return im

def sheet(kind, mirror_leaf=False):
    out = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    base = leaf(kind) if kind != "block" else Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    if mirror_leaf: base = base.transpose(Image.FLIP_LEFT_RIGHT)
    for row, shift in enumerate((0, 6, 12, FW)):                                # se mete en el muro hacia la derecha
        fr = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); fr.paste(base.crop((0, 0, FW - shift, FH)), (shift, 0)) if shift < FW else None
        if 0 < shift < FW and kind != "block":                          # (la transparente, sin canto)
            dd = ImageDraw.Draw(fr); dd.rectangle((shift - 1, 0, shift - 1, FH - 3), fill=(14, 18, 22, 255))   # el canto que asoma
        for col in range(4): out.paste(fr, (col * FW, row * FH))
    return out.resize((out.width * 2, out.height * 2), Image.NEAREST)

for kind, name in (("b1", "door_b1"), ("b1_ice", "door_b1_ice"), ("cell", "door_cell"), ("block", "door_block")):
    sheet(kind).save(f"work/blocks/{name}.png"); print(name)
r = sheet("wood", True); r.save("work/blocks/door_wood_r.png")                   # la derecha: el tirador a su izquierda, se abre hacia la derecha
r.transpose(Image.FLIP_LEFT_RIGHT).save("work/blocks/door_wood_l.png"); print("door_wood_l/r")   # la izquierda, su espejo
r = sheet("b1", True); r.save("work/blocks/door_b1_r.png")                       # las de acero, igual (el tirador, junto a la otra hoja)
r.transpose(Image.FLIP_LEFT_RIGHT).save("work/blocks/door_b1_l.png"); print("door_b1_l/r")

