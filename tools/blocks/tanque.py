#!/usr/bin/env python3
"""El tanque M1 de MGS1 visto en 3/4 (el del Hangar de tanques, aprobado): lo pintan hangar_blocks.py (en el mapa) y
tools/tank_sprite.py (el del Canon, como evento, con la torreta aparte para que gire)."""
from PIL import ImageDraw

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))

# cadenas a los lados, casco con el glacis delante (al sur) y, con turret, la torreta en cuna con el canon hacia el sur
def draw_tank(img, X0, Y0, X1, Y1, turret=True):
  d = ImageDraw.Draw(img)
  def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=C(c))
  TW = 14                                                                                     # ancho de cada cadena
  for cx0 in (X0, X1 - TW):                                                                   # cadenas: guardabarros arriba (con luz), cadena en sombra
      R(cx0, Y0, cx0 + TW, Y1, "#2c2f24"); R(cx0, Y0, cx0 + TW, Y0 + 3, "#5a5f47")
      R(cx0 + 1, Y0 + 3, cx0 + TW - 1, Y1 - 14, "#4f543d"); R(cx0 + 1, Y0 + 3, cx0 + TW - 1, Y0 + 5, "#6e7356")   # faldon (tapa de la cadena)
      for yy in range(Y0 + 12, Y1 - 16, 6): R(cx0 + 2, yy, cx0 + TW - 2, yy + 1, "#444935")
      for yy in range(Y1 - 14, Y1 - 1, 3): R(cx0 + 1, yy, cx0 + TW - 1, yy + 1, "#4a4d3c")   # eslabones a la vista delante
      R(cx0, Y1 - 2, cx0 + TW, Y1, "#1f2119")
  HX0, HX1 = X0 + TW, X1 - TW; GL = Y1 - 22                                                    # casco entre las cadenas; glacis desde GL
  for k, yy in enumerate(range(Y0, GL)):                                                       # techo del casco (con luz, mas claro arriba)
      R(HX0, yy, HX1, yy + 1, lerp("#7a7f5f", "#6a6f52", k / (GL - Y0)))
  for k, yy in enumerate(range(GL, Y1)):                                                       # por debajo del glacis, el casco (costados en sombra):
      R(HX0, yy, HX1, yy + 1, lerp("#474c38", "#2f3326", k / (Y1 - GL)))                       # sin huecos a los lados de la plancha ni de la proa
  for k, yy in enumerate(range(GL, Y1 - 6)):                                                   # glacis: plancha inclinada, a media luz
      R(HX0 + k // 4, yy, HX1 - k // 4, yy + 1, lerp("#868b6a", "#5d6249", k / (Y1 - 6 - GL)))
  R(HX0 + 4, Y1 - 6, HX1 - 4, Y1, "#3a3e2d")                                                   # proa en sombra
  R(HX0, GL, HX1, GL + 1, "#a3a884")                                                           # canto iluminado
  for lx in (HX0 + 8, HX1 - 12): R(lx, Y1 - 10, lx + 4, Y1 - 7, "#d9d2a0")                       # faros
  R(HX0, Y0, HX1, Y0 + 2, "#959a77")
  if turret:
    tcx = (HX0 + HX1) // 2; TY0, TY1 = Y0 + 8, Y0 + 40                                           # torreta en cuna (M1)
    d.polygon([(tcx - 20, TY0), (tcx + 20, TY0), (tcx + 24, TY0 + 18), (tcx + 16, TY1), (tcx - 16, TY1), (tcx - 24, TY0 + 18)], fill=C("#646a4c"), outline=C("#2f3226"))
    d.polygon([(tcx - 18, TY0 + 1), (tcx + 18, TY0 + 1), (tcx + 22, TY0 + 17), (tcx - 22, TY0 + 17)], fill=C("#80866a"))   # techo de la torreta (con luz)
    R(tcx - 22, TY0 + 17, tcx + 22, TY0 + 18, "#a3a884")
    d.ellipse((tcx - 14, TY0 + 4, tcx - 4, TY0 + 10), fill=C("#5a5f47"), outline=C("#3a3e2d")); d.ellipse((tcx + 4, TY0 + 5, tcx + 12, TY0 + 10), fill=C("#5a5f47"), outline=C("#3a3e2d"))   # escotillas
    R(tcx + 14, TY0 + 2, tcx + 16, TY0 + 9, "#3a3e2d")                                           # antena
    R(tcx - 3, TY1 - 2, tcx + 3, Y1 - 3, "#4b5039"); R(tcx - 3, TY1 - 2, tcx - 1, Y1 - 3, "#767b5c"); R(tcx + 2, TY1 - 2, tcx + 3, Y1 - 3, "#33372a")   # canon hacia el sur
    R(tcx - 4, Y1 - 7, tcx + 4, Y1 - 2, "#3a3e2d"); R(tcx - 4, Y1 - 7, tcx + 4, Y1 - 6, "#6e7356")   # bocacha
  d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=C("#24271d"))
