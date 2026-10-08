#!/usr/bin/env python3
"""Snake de espaldas para el combate (5 fotogramas de lanzamiento, 80x80 arte -> 160x160) y retrato frontal.
Salida: game/Graphics/Trainers/SNAKE_back.png (800x160) y SNAKE.png (128x128)."""
import sys
sys.path.insert(0, "tools/sprites")
from PIL import Image
from celart import Cel
import random

def messy_hair(c, x0, x1, ytop, ybase, seed):
    """Mechones irregulares: distintas alturas, anchos e inclinaciones."""
    r = random.Random(seed); x = x0
    while x < x1:
        w = r.randint(5, 9); h = r.randint(5, 11); lean = r.randint(-4, 4)
        c.part(lambda d, x=x, w=w, h=h, lean=lean: d.polygon([(x, ybase), (x + w // 2 + lean, ybase - h), (x + w, ybase)]), "hair")
        x += w - r.randint(1, 3)

RAMPS = {"hair": ("#86603f", "#5e4030", "#3a2820"), "band": ("#5a6d96", "#34425f", "#1f283a"),
         "suit": ("#6a7a98", "#435069", "#2b3242"), "strap": ("#8a7c62", "#62563f", "#433a2b"),
         "skin": ("#f6cfb2", "#dea27c", "#b77a58"), "glove": ("#4a505e", "#2b2f38", "#191b21"),
         "ball_r": ("#ff6b5a", "#e0402e", "#a02a20"), "ball_w": ("#ffffff", "#e6e6ee", "#b8b8c8")}
# posicion de la mano del brazo derecho (lado derecho de la imagen) en cada fotograma, y si lleva la Poke Ball
ARM = [((56, 60), (66, 80), False), ((58, 60), (72, 74), True), ((58, 58), (70, 32), True), ((58, 56), (79, 44), False), ((58, 58), (74, 66), False)]

def back_frame(k):
    c = Cel(80, RAMPS)
    (sx, sy), (hx, hy), ball = ARM[k]
    c.part(lambda d: d.polygon([(14, 62), (22, 58), (22, 80), (12, 80)]), "suit")                  # brazo izquierdo
    c.part(lambda d: d.ellipse((9, 74, 18, 80)), "glove")
    c.part(lambda d: d.polygon([(18, 60), (62, 60), (66, 80), (14, 80)]), "suit")                  # espalda
    c.part(lambda d: d.polygon([(22, 61), (26, 60), (58, 78), (54, 80)]), "strap")                 # correaje en X
    c.part(lambda d: d.polygon([(58, 61), (54, 60), (22, 78), (26, 80)]), "strap")
    c.part(lambda d: d.rounded_rectangle((32, 66, 48, 76), 2), "strap")                            # mochila pequena
    c.part(lambda d: d.rectangle((35, 52, 45, 61)), "skin")                                          # cuello
    c.part(lambda d: d.ellipse((21, 24, 59, 60)), "hair")                                            # cabeza (pelo)
    messy_hair(c, 20, 58, 20, 31, 7)                                                                  # mechones encima
    c.part(lambda d: d.chord((21, 30, 59, 52), 180, 360), "hair")
    c.part(lambda d: d.polygon([(21, 38), (59, 38), (59, 44), (21, 44)]), "band", line=False)      # banda
    c.part(lambda d: d.ellipse((37, 39, 45, 46)), "band")                                            # nudo
    c.part(lambda d: d.polygon([(42, 44), (46, 44), (54, 64), (50, 66)]), "band")                   # cintas
    c.part(lambda d: d.polygon([(40, 45), (43, 45), (46, 66), (42, 67)]), "band")
    c.part(lambda d: d.ellipse((19, 44, 25, 52)), "skin")                                            # oreja
    c.part(lambda d: d.line((sx, sy, (sx + hx) // 2, (sy + hy) // 2 + 2, hx, hy), width=11, joint="curve"), "suit")  # brazo derecho
    c.part(lambda d: d.ellipse((hx - 5, hy - 5, hx + 5, hy + 5)), "glove")
    if ball:
        c.part(lambda d: d.pieslice((hx - 4, hy - 9, hx + 4, hy - 1), 180, 360), "ball_r")
        c.part(lambda d: d.pieslice((hx - 4, hy - 9, hx + 4, hy - 1), 0, 180), "ball_w")
    return c.image(2, cut_bottom=True)

strip = Image.new("RGBA", (800, 160), (0, 0, 0, 0))
for k in range(5): strip.alpha_composite(back_frame(k), (k * 160, 0))
strip.save("game/Graphics/Trainers/SNAKE_back.png")

# retrato frontal (ficha de entrenador): busto de frente
c = Cel(64, RAMPS)
c.part(lambda d: d.polygon([(10, 46), (54, 46), (60, 64), (4, 64)]), "suit")
c.part(lambda d: d.polygon([(16, 47), (21, 46), (44, 64), (39, 64)]), "strap"); c.part(lambda d: d.polygon([(48, 47), (43, 46), (20, 64), (25, 64)]), "strap")
c.part(lambda d: d.rectangle((26, 38, 38, 48)), "skin")
c.part(lambda d: d.ellipse((17, 10, 47, 44)), "skin")
c.part(lambda d: d.chord((15, 4, 49, 34), 180, 360), "hair")
messy_hair(c, 13, 51, 2, 14, 3)
c.part(lambda d: d.rectangle((16, 17, 48, 22)), "band", line=False)
c.part(lambda d: d.polygon([(47, 18), (58, 26), (55, 29), (46, 22)]), "band")
for ex in (24, 35):
    c.part(lambda d, ex=ex: d.rectangle((ex, 26, ex + 5, 29)), "ball_w", line=False); c.part(lambda d, ex=ex: d.rectangle((ex + 2, 26, ex + 4, 29)), "glove", line=False)
    c.part(lambda d, ex=ex: d.line((ex - 1, 24, ex + 6, 23), width=2), "hair", line=False)
c.part(lambda d: d.line((28, 37, 36, 37), width=1), "glove", line=False)
c.image(2).save("game/Graphics/Trainers/SNAKE.png")

bg = Image.new("RGBA", (928, 160), (70, 90, 110, 255)); bg.alpha_composite(strip); bg.alpha_composite(Image.open("game/Graphics/Trainers/SNAKE.png"), (800, 16))
bg.resize((1392, 240), Image.NEAREST).save("work/snake_battle_preview.png"); print("ok")
