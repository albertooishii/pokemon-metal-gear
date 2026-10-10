#!/usr/bin/env python3
"""El tanque de Vulcan Raven en el Canon (MGS1, cap. 7): el M1 del Hangar (tools/blocks/tanque.py), con la torreta aparte
para que gire hacia Snake (16 direcciones, dibujadas una a una: nada de girar pixeles) y quien asoma por la escotilla (el
artillero, el Soldado Genoma, o Raven en su presentacion). Salida: work/blocks/tank_hull.png, tank_turret.png (16 fotogramas en fila) y una vista previa
en work/capturas/tanque_canon.png. Con --install, los dos a Graphics/Pictures (los dibuja tanque.rb).
Uso: python3 tools/tank_sprite.py [--install]"""
import sys, math, shutil
sys.path.insert(0, "tools/blocks")
from PIL import Image, ImageDraw
from tanque import draw_tank, C

HW, HH = 80, 90                                                    # casco: 5x5 casillas (y lo que asoma por arriba)
TS = 72                                                            # lienzo de cada fotograma de la torreta (px de arte)
N = 16                                                             # direcciones (0 = sur, en el sentido de las agujas)
def front(charset): return Image.open(f"game/Graphics/Characters/{charset}.png").convert("RGBA").crop((0, 0, 64, 64)).resize((32, 32), Image.NEAREST)
GUNNER, RAVEN = front("trainer_GENOMESOLDIER"), front("raven")                 # (de frente, en px de arte)

SH = 6                                                             # su sombra al suelo, debajo
def hull():
    img = Image.new("RGBA", (HW, HH + SH), (0, 0, 0, 0))
    ImageDraw.Draw(img).rectangle((2, HH - 2, HW - 3, HH + SH - 3), fill=(24, 34, 58, 70))
    ImageDraw.Draw(img).rectangle((4, HH + SH - 3, HW - 5, HH + SH - 1), fill=(24, 34, 58, 32))
    draw_tank(img, 0, 0, HW, HH, turret=False)
    return img

# torreta vista en 3/4: la cuna del M1 (mas estrecha delante), con su costado en sombra debajo, el techo con luz, las
# escotillas y el canon; quien asoma por la escotilla de la izquierda (who: el artillero, Raven o nadie)
def turret(a, who=None):
    img = Image.new("RGBA", (TS, TS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cx, cy = TS // 2, TS // 2 - 4
    ca, sa = math.cos(a), math.sin(a)
    def P(x, y, dz=0): return (cx + x * ca - y * sa, cy + x * sa + y * ca + dz)       # local: +y = delante (el canon)
    body = [(-20, -16), (20, -16), (24, 2), (16, 16), (-16, 16), (-24, 2)]
    d.polygon([P(x, y, 5) for x, y in body], fill=C("#3f4432"), outline=C("#2f3226"))  # costado (en sombra)
    bx = [(-3, 14), (3, 14), (3, 44), (-3, 44)]                                      # canon: debajo, su sombra; encima, con luz
    d.polygon([P(x, y, 4) for x, y in bx], fill=C("#33372a"))
    d.polygon([P(x, y, 2) for x, y in bx], fill=C("#4b5039"), outline=C("#33372a"))
    d.polygon([P(x, y, 2) for x, y in [(-4, 38), (4, 38), (4, 44), (-4, 44)]], fill=C("#3a3e2d"))   # bocacha
    d.polygon([P(x, y) for x, y in body], fill=C("#646a4c"), outline=C("#2f3226"))
    d.polygon([P(x, y) for x, y in [(-17, -14), (17, -14), (21, 1), (-21, 1)]], fill=C("#80866a"))   # techo (con luz)
    x, y = P(8, -7); d.ellipse((x - 5, y - 3, x + 5, y + 3), fill=C("#5a5f47"), outline=C("#3a3e2d"))   # escotilla cerrada
    x, y = P(13, -12); d.rectangle((x - 1, y - 8, x, y), fill=C("#3a3e2d"))           # antena
    x, y = P(-9, -7); x, y = int(x), int(y)                                           # la del artillero, abierta: el hueco y su tapa
    d.ellipse((x - 6, y - 4, x + 6, y + 4), fill=C("#1d2119"), outline=C("#3a3e2d"))
    if who:                                                                           # de cintura para arriba: lo de abajo, dentro del
        top = who.crop((0, 0, 32, 21))                                                #   hueco (el borde de delante lo tapa)
        img.alpha_composite(top, (x - 16, y - 19))
        d.chord((x - 6, y - 4, x + 6, y + 4), 0, 180, fill=C("#1d2119"), outline=C("#3a3e2d"))
    return img

if __name__ == "__main__":
    H = hull()
    T = Image.new("RGBA", (TS * N, TS * 3), (0, 0, 0, 0))                           # filas: el artillero, nadie, Raven
    for i in range(N):
        for r, who in enumerate((GUNNER, None, RAVEN)): T.alpha_composite(turret(i * 2 * math.pi / N, who), (i * TS, r * TS))
    H.resize((H.width * 2, H.height * 2), Image.NEAREST).save("work/blocks/tank_hull.png")          # (a la escala del juego, x2)
    T.resize((T.width * 2, T.height * 2), Image.NEAREST).save("work/blocks/tank_turret.png")
    # vista previa: el tanque sobre la nieve del Canon apuntando a 8 de las 16 direcciones, a la escala del juego (x2)
    snow = Image.open("work/blocks/canon_preview.png").convert("RGBA").resize((1088 // 2, 1856 // 2), Image.NEAREST).crop((60, 160, 60 + 104, 160 + 110))
    prev = Image.new("RGBA", (8 * 104, 110))
    for k in range(8):
        tile = snow.copy(); tile.alpha_composite(H, (12, 14)); tile.alpha_composite(turret(k * 2 * math.pi / 8, RAVEN if k == 0 else GUNNER), (12 + HW // 2 - TS // 2, 14 + 10))
        prev.alpha_composite(tile, (k * 104, 0))
    prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save("work/capturas/tanque_canon.png")
    if "--install" in sys.argv:
        shutil.copy("work/blocks/tank_hull.png", "game/Graphics/Pictures/tank_hull.png")
        shutil.copy("work/blocks/tank_turret.png", "game/Graphics/Pictures/tank_turret.png")
    print("tanque listo")
