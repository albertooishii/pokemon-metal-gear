#!/usr/bin/env python3
"""Recuerdo de Metal Gear Rex en la escena del Jefe DARPA (MGS1: "...un tanque andante con capacidad nuclear"; tambien Baker y Otacon):
Rex en la base subterranea de mantenimiento, en su andamiaje (la parte de en medio de referencias/vgcartography_mgs1/10; el autor, 18-nov-2026:
es la sala a la que lleva el pasillo de la puerta 7 del Pasaje, no la de la batalla final, que se confundio al hacerlo), vista desde arriba.
PROVISIONAL: sala y Rex dibujados a mano en sencillo (y con la sala de la batalla). Cuando exista el mapa de la base de mantenimiento y el
sprite de Rex, este script debe pintar ESE mapa (su _preview.png) con ESE Rex, para que la escena se actualice sola.
El tono (sepia lavado y, al final, verdoso) lo pone el plugin (flashback.rb) con Tone, no va en la imagen.
Salida: work/capturas/flash_rex.png (y game/Graphics/Pictures/flash_rex.png con --install). Uso: python3 tools/rex_flash.py"""
import sys
from PIL import Image, ImageDraw

W, H = 20 * 16, 15 * 16                                                          # arte a x1 (16 px por casilla); se amplia x2
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(c0, c1, f): a, b = hexc(c0), hexc(c1); return tuple(int(a[i] * (1 - f) + b[i] * f) for i in range(3)) + (255,)
im = Image.new("RGBA", (W, H), hexc("#1c2227")); d = ImageDraw.Draw(im)
def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)

# muro del fondo (4 filas), con dos pilares y vigas; se oscurece hacia abajo
WB = 64
for y in range(8, WB): R(16, y, W - 16, y + 1, lerp("#4a545b", "#2c343a", (y - 8) / (WB - 8)))
R(16, 6, W - 16, 8, "#6d7880")                                                   # canto de arriba
for y0 in (20, 40):
    R(16, y0, W - 16, y0 + 3, "#3a434a"); R(16, y0, W - 16, y0 + 1, "#5d6870")   # vigas
for px in (56, W - 72):                                                          # pilares
    for y in range(0, WB): R(px, y, px + 16, y + 1, lerp("#5a656c", "#353e44", y / WB))
    R(px, 0, px + 1, WB, "#76828a"); R(px + 15, 0, px + 16, WB, "#262d33")
# suelo: planchas de 32 con juntas, canaletas a los lados y muros laterales
for y in range(WB, H): R(16, y, W - 16, y + 1, lerp("#59636a", "#4c565d", (y - WB) / (H - WB)))
for x in range(16, W - 16, 32): R(x, WB, x + 1, H, "#424b52")
for y in range(WB, H, 32): R(16, y, W - 16, y + 1, "#424b52")
for gx in (16, W - 32): R(gx, WB, gx + 16, H, "#353d43"); R(gx + 7, WB, gx + 9, H, "#2a3137")
R(0, 0, 16, H, "#232a30"); R(W - 16, 0, W, H, "#232a30")
R(16, WB, W - 16, WB + 3, "#2b3238")                                             # sombra del muro en el suelo
# plataforma: octogono hundido con su circulo pintado
cx, cy = W // 2, 118
d.ellipse((cx - 104, cy - 50, cx + 104, cy + 50), outline=hexc("#8a949b"), width=2)
oct_ = lambda r, k: [(cx - r, cy - k), (cx - r + k, cy - 2 * k + 6), (cx + r - k, cy - 2 * k + 6), (cx + r, cy - k), (cx + r, cy + k - 6), (cx + r - k, cy + k + 2), (cx - r + k, cy + k + 2), (cx - r, cy + k - 6)]
d.polygon(oct_(78, 30), fill=hexc("#3b444a")); d.polygon(oct_(70, 26), fill=hexc("#474f56"))
R(cx - 34, cy - 30, cx + 34, cy + 22, "#555f66"); R(cx - 34, cy - 30, cx + 34, cy - 28, "#6b767d"); R(cx - 34, cy + 20, cx + 34, cy + 22, "#3c454b")

# Metal Gear Rex (provisional): de espaldas, piernas abiertas, cañon de riel a la izquierda y radomo a la derecha
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - 60, cy - 8, cx + 60, cy + 30), fill=(30, 40, 52, 90))
im.alpha_composite(sh)
LT, MD, DK, OL = "#9aa596", "#748070", "#525c50", "#353d35"
def poly(p, c, ol=OL): d.polygon(p, fill=hexc(c), outline=hexc(ol))
for s in (-1, 1):                                                                # piernas: muslo hacia fuera, espinilla, pie
    hx, kx, fx = cx + s * 20, cx + s * 52, cx + s * 58
    poly([(hx - 9, 62), (hx + 9, 62), (kx + 10, 100), (kx - 10, 104)], MD)       # muslo
    poly([(kx - 10, 98), (kx + 10, 96), (fx + 9, 128), (fx - 9, 130)], DK)       # espinilla (cara de abajo, en sombra)
    poly([(fx - 15, 126), (fx + 15, 126), (fx + 17, 140), (fx - 17, 140)], MD)   # pie: tapa
    R(fx - 17, 136, fx + 18, 142, DK)
    poly([(kx - 8, 92), (kx + 8, 92), (kx + 9, 104), (kx - 9, 104)], LT)         # rodilla
poly([(cx - 34, 26), (cx + 34, 26), (cx + 38, 54), (cx + 26, 72), (cx - 26, 72), (cx - 38, 54)], MD)   # cuerpo
poly([(cx - 30, 28), (cx + 30, 28), (cx + 32, 46), (cx - 32, 46)], LT)           # lomo (tapa, a la luz)
poly([(cx - 14, 50), (cx + 14, 50), (cx + 10, 84), (cx - 10, 84)], DK)           # cabina hacia delante
R(cx - 6, 60, cx + 6, 66, "#3e4a52"); R(cx - 4, 61, cx + 4, 62, "#8fa0a8")        # ventanilla
poly([(cx - 52, -4), (cx - 40, -4), (cx - 36, 70), (cx - 48, 72)], MD)           # cañon de riel (izquierda)
R(cx - 50, -4, cx - 41, 2, LT)
d.ellipse((cx + 32, 18, cx + 62, 48), fill=hexc(MD), outline=hexc(OL))           # radomo (derecha)
d.ellipse((cx + 36, 20, cx + 58, 40), fill=hexc(LT))
for k in range(3): d.ellipse((cx - 22 + k * 9, 34, cx - 16 + k * 9, 40), fill=hexc("#c9d0c6"), outline=hexc(OL))   # focos del lomo

big = im.resize((W * 2, H * 2), Image.NEAREST)
big.save("work/capturas/flash_rex.png")
if "--install" in sys.argv: big.save("game/Graphics/Pictures/flash_rex.png")
print("flash_rex", big.size)
