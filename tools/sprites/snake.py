#!/usr/bin/env python3
"""Snake en estilo Pokemon B/N (proporciones chibi de B/N). Salida: snake_walk.png / snake_run.png"""
import sys, shutil
sys.path.insert(0, "tools/sprites")
from bwlib import norm, shift, sheet

PAL = {"e": "#101018",
       "h": "#3a2820", "i": "#5e4030", "I": "#86603f",                    # pelo
       "b": "#2c3752", "B": "#4d5f86",                                     # bandana
       "k": "#f6cfb2", "j": "#d0976f", "c": "#f8f8f8",                     # piel, ojos
       "s": "#2b3242", "S": "#435069", "L": "#6a7a98",                     # traje de infiltracion
       "g": "#7c705a", "G": "#564c3c",                                     # correaje
       "D": "#1d2028", "d": "#3a3f4d"}                                     # guantes y botas
HEAD = [
  ".............e.ee.e.............",
  "...........eeieiieiee...........",
  "..........eiiiIIiiIiie..........",
  ".........eiiIiiiiiIiiie.........",
  "........eiiiiiiiiiiiiiie........",
  "........ehiiiIiiiiiiIihe........",
  ".......ehhiiihhhhhhiiihhe.......",
  ".......ebbbbbbbbbbbbbbbbe.......",
  ".......eBBbbbbbbbbbbbbBBee......",
]
FRONT = HEAD + [
  "......ehieekkkkkkkkkkeeihbbe....",
  ".......eiehhhkkkkkkhhheiebe.....",
  "........eekcekkkkkkeckeeee......",
  "........ehkcekkkkkkeckhe........",
  ".........ejkkkkkkkkkkje.........",
  "..........eejkkjjkkjee..........",
  "...........eSeeLLeeSe...........",
  ".........eSSeLsggsLeSSe.........",
  "........eSSDeLsgGsLeDSSe........",
  "........eDDeesLggLseeDDe........",
  ".........ee.esGggGse.ee.........",
  "............esssssse............",
  "............eSLeeLSe............",
  "............eSSeeSSe............",
  "............eDDeeDDe............",
  "...........eDDDeeDDDe...........",
  "............eee..eee............",
]
BACK = HEAD + [
  "......ehiiiiiiBbbiiiiiihe.......",
  ".......eiiiiiiibBbiiiiie........",
  "........ehiiiiiebbeiiihe........",
  "........ehhiiiiebbeiihhe........",
  ".........ehhhhhebbehhhe.........",
  "..........eeeeeebbeeee..........",
  "...........eSeeebbeeSe..........",
  ".........eSSeLsbbsLeSSe.........",
  "........eSSDeLsgGsLeDSSe........",
  "........eDDeesLggLseeDDe........",
  ".........ee.esGggGse.ee.........",
  "............esssssse............",
  "............eSLeeLSe............",
  "............eSSeeSSe............",
  "............eDDeeDDe............",
  "...........eDDDeeDDDe...........",
  "............eee..eee............",
]
SIDE_HEAD = [
  "...........e.ee.e...............",
  ".........eeieiieiee.............",
  "........eiiiIIiiIiie............",
  "........eiiIiiiiiIiie...........",
  "........eiiiiiiiiiiiie..........",
  "........eiiiiIiiiiiIhe..........",
  "........ehhiiihhhiiihe..........",
  "........ebbbbbbbbbbbbbe.........",
  "........eBBbbbbbbbbbBbbe........",
  "........ehhhkkkkhiiiheebbe......",
  "........ekkkkkkkhiiihe.ebe......",
  "........ekcekkkkkhiihe..ee......",
  "........ekcekkkkjhihe...........",
  "........ekkkkkkjjhhe............",
  ".........eejkkjjee..............",
]
SIDE_BODY = [
  "...........eSSeeLSe.............",
  "..........eSLLSsgSSe............",
  "..........eSDDLsgSSe............",
  "..........eSDDLggSSe............",
  "...........eeesGgse.............",
  "...........essssse..............",
]
SIDE_LEGS = [
  "...........eSLLSSe..............",
  "...........eSSeSSe..............",
  "...........eDDeDDe..............",
  "..........eDDDeDDDe.............",
  "...........eee.eee..............",
]
SIDE_LEGS_STEP = [
  "..........eSLeeLSe..............",
  ".........eSSe..eSSe.............",
  ".........eDDe..eDDe.............",
  "........eDDDe..eDDDe............",
  ".........eee....eee.............",
]
def walk(g, left_leg, right_leg, left_arm, right_arm):
    """Paso estilo B/N: una pierna se levanta 2 px y los brazos se balancean en sentidos opuestos."""
    a = shift(shift(shift(g, right_leg, -2, 24, 30), left_arm, -1, 18, 25), right_arm, 1, 18, 25)
    b = shift(shift(shift(g, left_leg, -2, 24, 30), right_arm, -1, 18, 25), left_arm, 1, 18, 25)
    return a, b

if __name__ == "__main__":
    front, back = norm(FRONT), norm(BACK)
    side, side_step = norm(SIDE_HEAD + SIDE_BODY + SIDE_LEGS), norm(SIDE_HEAD + SIDE_BODY + SIDE_LEGS_STEP)
    LL, RL, LA, RA = range(11, 16), range(16, 21), range(7, 11), range(21, 26)
    da, db = walk(front, LL, RL, LA, RA); ua, ub = walk(back, LL, RL, LA, RA)
    sheet(PAL, front, back, side, side_step, da, db, ua, ub, "game/Graphics/Characters/snake_walk.png", "work/snake_preview.png")
    shutil.copy("game/Graphics/Characters/snake_walk.png", "game/Graphics/Characters/snake_run.png")

# ---------------- agachado (sustituye a "correr"): cabeza y torso + piernas flexionadas, mas bajo
CROUCH_FRONT = ["..........eSSSeeSSSe............", ".........eDDDDeeDDDDe...........", ".........eeeee..eeeee..........."]
CROUCH_SIDE  = ["...........eSSSSSSe.............", "..........eDDDDeDDDe............", "..........eeeee.eeee............"]
CROUCH_SIDE2 = ["..........eSSSeSSSSe............", ".........eDDDe..eDDDe...........", ".........eeee...eeeee..........."]
def crouch(rows, legs):
    cut = next(i for i, r in enumerate(rows) if "eSLeeLSe" in r or "eSLLSSe" in r or "eSLeeLSe" in r.replace(".", ""))
    body = rows[:cut] + legs
    return norm(body, top=3 + (len(rows) - len(body)))
if __name__ == "__main__":
    cf, cb = crouch(FRONT, CROUCH_FRONT), crouch(BACK, CROUCH_FRONT)
    cs, cs2 = crouch(SIDE_HEAD + SIDE_BODY + SIDE_LEGS, CROUCH_SIDE), crouch(SIDE_HEAD + SIDE_BODY + SIDE_LEGS, CROUCH_SIDE2)
    fa = shift(cf, range(11, 16), -1, 26, 32); fb = shift(cf, range(16, 21), -1, 26, 32)
    ba = shift(cb, range(11, 16), -1, 26, 32); bb = shift(cb, range(16, 21), -1, 26, 32)
    sheet(PAL, cf, cb, cs, cs2, fa, fb, ba, bb, "game/Graphics/Characters/snake_crouch.png", "work/snake_crouch_preview.png")

if __name__ == "__main__":                                  # tumbado: dibujado aparte por direcciones (snake_prone.py)
    from snake_prone import build as build_prone
    build_prone("game/Graphics/Characters/snake_crouch.png")
