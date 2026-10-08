#!/usr/bin/env python3
"""Soldado Genoma en estilo Pokemon B/N: capucha artica, pasamontanas, gafas, FAMAS. Salida: trainer_GENOMESOLDIER.png"""
import sys
sys.path.insert(0, "tools/sprites")
from bwlib import norm, shift, sheet
from snake import walk

PAL = {"e": "#101018",
       "W": "#f4f7fa", "w": "#cdd6e2", "x": "#8f9bad",                    # parka / capucha
       "M": "#2a2e38", "m": "#4a5362",                                     # pasamontanas
       "o": "#8fdcf0", "O": "#3b86a8",                                     # gafas
       "g": "#9aa5b4", "G": "#6c788c",                                     # chaleco
       "R": "#1c1f26", "r": "#454c5a",                                     # FAMAS
       "D": "#2a2e36", "d": "#474d5a",                                     # botas / guantes
       "P": "#e0483c", "p": "#ffffff"}                                     # Poke Ball
HOOD = [
  "..............eeee..............",
  "...........eeeWWWWeee...........",
  "..........eWWxxWWWWwwe..........",
  ".........eWWWxWWWWxWwwe.........",
  "........eWxWWWWWWxxWwwxe........",
  "........eWxxWWWWWWWWwxxe........",
]
FRONT = HOOD + [
  ".......eWWwMMMMMMMMMMWwxe.......",
  ".......eMMMmmmmmmmmmmMMMe.......",
  ".......eMMOooOMMMMOooOMMe.......",
  ".......eMMOOoOMMMMOoOOMMe.......",
  ".......eWMMMMGGGGGGMMMMxe.......",
  "........eWMMGgxggxgGMMxe........",
  "........eWxMMGGGGGGMMwxe........",
  ".........eWWxWWWxWWwxxe.........",
  "..........eewWWWWWWwee..........",
  "...........eWeeWWeexe...........",
  "........deWWeGggggGexxed........",
  ".......dDWWe.GgrRgG.exxDd.......",
  ".......dDDe..GrRRgG..eRDd.......",
  "........ee..eRRggGxe.eRe........",
  "...........eRRwWWWwe............",
  "............eWWeeWxe............",
  "............eWwwwWxe............",
  "............eDDeeDDe............",
  "...........eDDDeeDDDe...........",
  "............eee..eee............",
]
BACK = HOOD + [
  ".......eWxWWWWWWxxWWWwxe........",
  ".......eMMMMMMMMMMMMMMMe........",
  ".......eWwWWWxWWWWWWwxxe........",
  ".......eWwwWWWWWWWWwwxxe........",
  "........eWwwwwwwwwwwxxe.........",
  "........eWWWWWWWWWWwxxe.........",
  ".........eWWWWWWWWwxxe..........",
  "..........eWWWWWWwxxe...........",
  "..........eewWWWWwwee...........",
  "...........eWeGGGGexe...........",
  "........deWWeGggggGexxed........",
  ".......dDWWe.GgGGgG.exxDd.......",
  ".......dDDe..GgGGgG..eDDd.......",
  "........ee..eGGGGGxe.ee.........",
  "...........ewWWWWWwe............",
  "............eWWeeWxe............",
  "............eWwwwWxe............",
  "............eDDeeDDe............",
  "...........eDDDeeDDDe...........",
  "............eee..eee............",
]
SIDE_HEAD = [
  "...........eeeee................",
  ".........eeWWWWWee..............",
  "........eWWWWWWWWwe.............",
  ".......eWWWWWWWWWWwe............",
  ".......eWWWWWWWWWWwwe...........",
  ".......eWWWWWWWWWWWwxe..........",
  ".......eMMMMMMWWxWWwxe..........",
  ".......eMmmmmmMMMMMMMe..........",
  ".......eOooOMMMMWWWwxe..........",
  ".......eOOoOMMMMWWwxe...........",
  "......eMGGGGMMMMWwxe............",
  "......eGgxgGMMMMWwxe............",
  ".......eMMMMMMMWwxe.............",
  "........eMMMMMWwxe..............",
  ".........eeewWwee...............",
]
SIDE_BODY = [
  "...........eWWeeWxe.............",
  "..........eWWGggGxxe............",
  "......eRRRRRRRdGgxxe............",
  ".......eerRRdddGgxxe............",
  "...........eeGGgxe..............",
  "...........ewWWWwe..............",
]
SIDE_LEGS = [
  "...........eWwWWxe..............",
  "...........eWweWxe..............",
  "...........eDDeDDe..............",
  "..........eDDDeDDDe.............",
  "...........eee.eee..............",
]
SIDE_LEGS_STEP = [
  "..........eWweeWxe..............",
  ".........eWwe..eWxe.............",
  ".........eDDe..eDDe.............",
  "........eDDDe..eDDDe............",
  ".........eee....eee.............",
]
BALL = [".ee.", "ePPe", "eWWe", ".ee."]                         # Poke Ball pequena colgada en la cintura (en vez del FAMAS)
def ball_instead_of_gun(g, at, gun_fill, clear_left_of=None, ball=True):
    g = [row[:] for row in g]
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch in "Rr": row[x] = gun_fill
            if clear_left_of is not None and x < clear_left_of and ch == "e" and y in (20, 21): row[x] = "."
    bx, by = at
    for j, r in enumerate(BALL if ball else []):
        for i, ch in enumerate(r):
            if ch != ".": g[by + j][bx + i] = ch
    return g

if __name__ == "__main__":
    front, back = norm(FRONT), norm(BACK)
    side, side_step = norm(SIDE_HEAD + SIDE_BODY + SIDE_LEGS), norm(SIDE_HEAD + SIDE_BODY + SIDE_LEGS_STEP)
    front = ball_instead_of_gun(front, (19, 22), "g")                         # su cadera derecha (a la derecha de la pantalla, de frente: espejo)
    back = ball_instead_of_gun(back, (9, 22), "g")                            # de espaldas, su derecha queda a la izquierda
    # perfil: mirando a la izquierda se ve su lado izquierdo (sin bola); a la derecha, el derecho (con bola)
    side_r = ball_instead_of_gun(side, (13, 22), ".", clear_left_of=10); side_step_r = ball_instead_of_gun(side_step, (13, 22), ".", clear_left_of=10)
    side = ball_instead_of_gun(side, (13, 22), ".", clear_left_of=10, ball=False); side_step = ball_instead_of_gun(side_step, (13, 22), ".", clear_left_of=10, ball=False)
    LL, RL, LA, RA = range(11, 16), range(16, 21), range(7, 11), range(21, 26)
    da, db = walk(front, LL, RL, [], []); ua, ub = walk(back, LL, RL, [], [])   # el fusil va cruzado: sin balanceo de brazos
    sheet(PAL, front, back, side, side_step, da, db, ua, ub, "game/Graphics/Characters/trainer_GENOMESOLDIER.png", "work/genome_preview.png")
    # la fila de la derecha (espejo de la izquierda en sheet) se rehace con el lado que lleva la bola
    from bwlib import render, bob
    from PIL import Image
    sh = Image.open("game/Graphics/Characters/trainer_GENOMESOLDIER.png").convert("RGBA")
    for c, g in enumerate([side_r, side_step_r, side_r, bob(side_step_r, 0)]):
        fr = render(PAL, g, flip=True).resize((64, 64), Image.NEAREST)
        sh.paste(Image.new("RGBA", (64, 64), (0, 0, 0, 0)), (c * 64, 128)); sh.alpha_composite(fr, (c * 64, 128))
    sh.save("game/Graphics/Characters/trainer_GENOMESOLDIER.png")
