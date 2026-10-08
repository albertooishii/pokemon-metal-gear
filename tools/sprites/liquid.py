#!/usr/bin/env python3
"""Liquid Snake (provisional) en estilo B/N: melena rubia y gabardina marron abierta. Vistas de frente, espalda y perfil con paso. Salida: liquid.png"""
import sys
sys.path.insert(0, "tools/sprites")
from bwlib import norm, sheet, shift

PAL = {"e": "#101018",
       "h": "#8a6a2a", "i": "#d8b45a", "I": "#f4dc90",                    # pelo rubio
       "k": "#f6cfb2", "j": "#d0976f", "c": "#f8f8f8",                     # piel, ojos
       "o": "#5a3a22", "O": "#7e5432", "P": "#9c6c42",                     # gabardina
       "s": "#2a2a30", "S": "#40404a",                                     # pantalon
       "D": "#1d2028", "d": "#3a3f4d"}                                     # botas
HEAD = [
  "...........e.ee.ee.e............",
  "..........eieiieiieie...........",
  ".........eiiIIiiiIIiie..........",
  "........eiiIiiiiiiiIiie.........",
  "........eiiiiiiiiiiiiiie........",
  ".......eiiiIiiiiiiiiIiiie.......",
  ".......ehiiihhiiiihhiiihe.......",
  ".......ehiihhhhhhhhhhiihe.......",
  ".......ehhiehkkkkkkhehihe.......",
]
FRONT = HEAD + [
  ".......ehieekkkkkkkkeeihe.......",
  ".......ehiehhkkkkkkhheihe.......",
  ".......ehiekcekkkkeckeihe.......",
  ".......ehhekcekkkkeckehhe.......",
  "........eheejkkkkkkjeehe........",
  ".........eoeejkjjkjeeoe.........",
  "........eOOoeekkkkeeoOOe........",
  ".......eOPOoekkjjkkeoOPOe.......",
  ".......eOPOoeekkkkeeoOPOe.......",
  "......ekOPOoesssssseoOPOke......",
  "......ekOOOoesssssseoOOOke......",
  "........eOOoeSsseSSeoOOe........",
  "........eOOoesSeeSseoOOe........",
  "........eoooessee.eseooe........",
  "............eDDeeDDe............",
  "...........eDDDeeDDDe...........",
  "............eee..eee............",
]
BACK = HEAD[:8] + [
  ".......ehhiiiiiiiiiiiihhe.......",
  ".......ehiiiiiiiiiiiiiihe.......",
  ".......ehhiiiiiiiiiiiihhe.......",
  "........ehhiiiiiiiiiihhe........",
  "........eehhhhhhhhhhhhee........",
  ".........eoooooooooooe..........",
  "........eOOOOOOOOOOOOOe.........",
  ".......eOPOOOOOoOOOOOPOe........",
  ".......eOPOOOOOoOOOOOPOe........",
  "......ekOPOOOOOoOOOOOPOke.......",
  "......ekOOOOOOOoOOOOOOOke.......",
  "........eOOOOOOoOOOOOOe.........",
  "........eOOOOOOoOOOOOOe.........",
  "........eoooooeeeooooe..........",
  "............eDDeeDDe............",
  "...........eDDDeeDDDe...........",
  "............eee..eee............",
]
# perfil (mirando a la izquierda; la derecha es el espejo): melena rubia hacia atras y gabardina
SIDE_HEAD = [
  "..............e.ee..............",
  "............eeieiiee............",
  "...........eiiiIIiiie...........",
  "..........eiiIiiiiiIie..........",
  ".........eiiiiiiiiiiiie.........",
  ".........eiiiiIiiiiiIihe........",
  "........ehiiiiihhiiiiihe........",
  "........ehiihhhhhiiiiihe........",
  "........ehhkkkkkhiiiiihe........",
  "........ekkkkkkkhiiiiihe........",
  "........ekcekkkkkhiiiihe........",
  "........ekcekkkkjhiiiihe........",
  "........ekkkkkkjjhiiihe.........",
  ".........eejkkjjehiihe..........",
]
SIDE_BODY = [
  "..........eoOOkkOhiheo..........",
  ".........eOPOkkkkOhhOe..........",
  ".........eOPOkkkOOOOOe..........",
  ".........eOPOoeeoOOOe...........",
  ".........eOOOssssOOe............",
  ".........eOOOssssOOe............",
  ".........eoooSsSSooe............",
]
SIDE_LEGS = [
  "...........eSssSSe..............",
  "...........eSSeSSe..............",
  "...........eDDeDDe..............",
  "..........eDDDeDDDe.............",
  "...........eee.eee..............",
]
SIDE_LEGS_STEP = [
  "..........eSseeSse..............",
  ".........eSSe..eSSe.............",
  ".........eDDe..eDDe.............",
  "........eDDDe..eDDDe............",
  ".........eee....eee.............",
]
def walk(g, left_leg, right_leg):
    return shift(g, right_leg, -1, 24, 29), shift(g, left_leg, -1, 24, 29)

if __name__ == "__main__":
    f, b = norm(FRONT), norm(BACK)
    side, side_step = norm(SIDE_HEAD + SIDE_BODY + SIDE_LEGS), norm(SIDE_HEAD + SIDE_BODY + SIDE_LEGS_STEP)
    LL, RL = range(11, 16), range(16, 21)
    fa, fb = walk(f, LL, RL); ba, bb = walk(b, LL, RL)
    sheet(PAL, f, b, side, side_step, fa, fb, ba, bb, "game/Graphics/Characters/liquid.png", "work/liquid_preview.png")
