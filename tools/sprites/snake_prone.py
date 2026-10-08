#!/usr/bin/env python3
"""Snake tumbado (reptando), dibujado a mano pixel a pixel con la paleta y el estilo de su sprite de andar
(cabeza algo mas pequena para que el cuerpo tendido se lea). Vistas: hacia la camara, de lado (cara de perfil
sobre los antebrazos) y alejandose (manos junto a la cabeza, suelas hacia la camara). Dos fases de reptar.
Salida: Characters/snake_crouch.png"""
import sys
sys.path.insert(0, "tools/sprites")
from PIL import Image
from bwlib import norm, render, shift
S = 32
def sym(halves):                       # mitad izquierda (16 columnas) + su espejo
    return [h + h[::-1] for h in halves]
SIDE = [  # mirando a la izquierda, tendido; cabeza algo levantada sobre los antebrazos
  "....e.ee.e......................",
  "...eieiieie.....................",
  "..eiiIiiIiie....................",
  ".eiiIiiiiIiie...................",
  ".eiiiiiiiiiihe..................",
  ".ebbbbbbbbbbbbee................",
  ".eBBbbbbbbbbBbBBe...............",
  ".ehkkkkhiiiiiheBe..eeeeeeeeee...",
  ".ekkkkkkhiiiihe..eeSSLLSSSSSSee.",
  ".eckkkkkhiiihSSeeSSSLLSgGSSSSDDe",
  ".eckkkkjjhhhSSSSSSSSSGgGSSSSSDDe",
  "..ejkkjjeSSSSLLSSsSSsGgsSSSsSDDe",
  "edDeeeeedDDSSSSssssssssssssseee.",
  "eDDDDDDDDDDeeeeeeeeeeeeeeeeee...",
  ".eeeeeeeeee.....................",
]
UP = sym([  # alejandose: manos junto a la coronilla, codos pegados a la cabeza, nuca, espalda en escorzo, suelas
  "...........ee.ee",
  "..........eDDeie",
  "..........eSeiiI",
  ".........eSSeiIi",
  ".........eSeiiii",
  "........eSSehiii",
  "........eSSebbbb",
  "........eSSeiiib",
  ".........eSSShhb",
  ".........eSSSSSS",
  "........eSSLgSSS",
  "........eSSSSgGg",
  "........eSSSSSGg",
  ".........eSSSgSS",
  ".........eSSSSee",
  "..........eSSe..",
  "..........eDDe..",
  "..........edde..",
  "...........ee...",
])
DOWN = sym([  # hacia la camara: piernas al fondo, espalda, cabeza delante con la cara asomando, manos delante
  "..........eee...",
  ".........eDDe...",
  ".........eSSe.ee",
  ".........eSSeeSS",
  "........eSSSSSSS",
  "........eSLgSSSS",
  "........eSSSgGgg",
  "......eeeSSSSGgg",
  ".....eSSeeSSSSSS",
  "....eSSe.eiiIiii",
  "....eSSeeiiiiIii",
  "....eSSeiiiiiiii",
  "....eSSebbbbbbbb",
  ".....eSSeBkkkkkk",
  ".....eDDekkcekkk",
  "....eDDDDekjjjkk",
  ".....eeee.eeeee.",
])

def frames():
    side = norm(SIDE, top=15); up = norm(UP, top=10); down = norm(DOWN, top=12)
    side_b = shift(side, range(26, 32), -1, 22, 29)                       # piernas: una se recoge
    up_b = shift(shift(up, range(8, 12), -1, 10, 20), range(20, 24), 1, 10, 20)       # brazos alternos
    down_b = shift(shift(down, range(4, 8), 1, 18, 29), range(24, 28), -1, 18, 29)
    return {"down": (down, down_b), "left": (side, side_b), "up": (up, up_b)}

def build(path):
    from snake import PAL
    fr = frames(); sheet = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    rows = [("down", False), ("left", False), ("left", True), ("up", False)]
    for r, (k, flip) in enumerate(rows):
        a, b = fr[k]
        for c, g in enumerate((a, b, a, b)): sheet.alpha_composite(render(PAL, g, flip=flip), (c * S, r * S))
    sheet.resize((S * 8, S * 8), Image.NEAREST).save(path)

if __name__ == "__main__":
    build("game/Graphics/Characters/snake_crouch.png"); print("snake tumbado listo")
