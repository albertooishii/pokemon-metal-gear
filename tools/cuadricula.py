"""Vista previa de un mapa con su cuadricula y las coordenadas de cada casilla (para que el autor diga donde va algo).
Las casillas son de 32 px (16 de arte x2), como las vistas previas de tools/blocks (work/blocks/*preview.png).
Uso: python3 tools/cuadricula.py work/blocks/preview.png work/capturas/muelle_cuadricula.png [--desde X,Y --hasta X,Y]"""
import sys
from PIL import Image, ImageDraw, ImageFont

T, M = 32, 28                                                         # casilla y margen para los numeros
src, out = sys.argv[1], sys.argv[2]
arg = lambda k, d: tuple(map(int, sys.argv[sys.argv.index(k) + 1].split(","))) if k in sys.argv else d
im = Image.open(src).convert("RGB")
x0, y0 = arg("--desde", (0, 0)); x1, y1 = arg("--hasta", (im.width // T - 1, im.height // T - 1))
im = im.crop((x0 * T, y0 * T, (x1 + 1) * T, (y1 + 1) * T))
W, H = im.size
c = Image.new("RGB", (W + 2 * M, H + 2 * M), (24, 26, 30)); c.paste(im, (M, M))
d = ImageDraw.Draw(c, "RGBA")
f = ImageFont.truetype("DejaVuSans-Bold.ttf", 13)
fs = ImageFont.truetype("DejaVuSans.ttf", 8)
for i in range(W // T + 1):
    d.line([(M + i * T, M), (M + i * T, M + H)], fill=(255, 255, 255, 150 if (x0 + i) % 5 == 0 else 60), width=1)
for j in range(H // T + 1):
    d.line([(M, M + j * T), (M + W, M + j * T)], fill=(255, 255, 255, 150 if (y0 + j) % 5 == 0 else 60), width=1)
for i in range(W // T):
    for y in (M // 2, M + H + M // 2):
        d.text((M + i * T + T // 2, y), str(x0 + i), font=f, fill=(255, 230, 120), anchor="mm")
for j in range(H // T):
    for x in (M // 2, M + W + M // 2):
        d.text((x, M + j * T + T // 2), str(y0 + j), font=f, fill=(140, 220, 255), anchor="mm")
for i in range(W // T):                                               # cada casilla, su x,y pequeno en la esquina
    for j in range(H // T):
        d.text((M + i * T + 2, M + j * T + 1), f"{x0 + i},{y0 + j}", font=fs, fill=(255, 255, 255, 170), stroke_width=1, stroke_fill=(0, 0, 0, 170))
c.save(out)
print(out, c.size)
