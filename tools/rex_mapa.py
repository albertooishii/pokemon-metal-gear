#!/usr/bin/env python3
"""Metal Gear REX en el mapa de la base de mantenimiento (MGS1, cap. 22): el andador nuestro (docs/diseno_pendiente.md) de frente, como las
maquinas grandes de los mapas de B/N, dibujado aqui sobre la guia de pose de frente (work/gemini/rex_frente/guia_pose.png: Gemini lo giraba
siempre como su sprite de combate), con la paleta del sprite de combate aprobado (Graphics/Pokemon/Front/REX.png). Cada volumen con sus caras:
la tapa clara, el frente mas oscuro hacia abajo y los costados a media luz (luz de arriba); el camuflaje gris a manchas suaves en el blindaje;
juntas, remaches y contornos en un tono oscuro del acero (nada negro). El canon de railes a la izquierda (su boca, hacia nosotros), el radar
redondo a la derecha, un lanzamisiles a cada lado y las dos patas.
Uso: PYTHONPATH=tools/pilfix python3 tools/rex_mapa.py -> work/capturas/rex_mapa_frente.png (y work/blocks/rex_mapa.png, a 1x)"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
T = [hx(c) for c in ("#22262c", "#2c3138", "#3e4447", "#4c5656", "#5b6364", "#6c7273", "#787c7c", "#8a8d8d", "#a7a8a6", "#b8b8b7")]   # de la paleta del sprite de combate
W, H = 208, 196
idx = np.full((H, W), -1, int)                                          # el tono de cada pixel (indice en T)
part = np.full((H, W), -1, int)                                         # de que pieza es (para los contornos)
armor = np.zeros((H, W), bool)                                          # blindaje: lleva camuflaje

def shape(draw_fn):
    m = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(m); dr.ink, dr.fill = 255, True   # (rellenas: sin esto, PIL solo traza el borde)
    draw_fn(dr); return np.asarray(m) > 0
def paint(mask, tone, pid, cam=True):
    """tone(x, y) -> indice; sobre lo pintado antes (orden: de atras adelante)"""
    ys, xs = np.nonzero(mask)
    for x, y in zip(xs, ys): idx[y, x] = int(np.clip(round(tone(x, y)), 0, len(T) - 1))
    part[mask] = pid; armor[mask] = cam
def grad(v0, v1, y0, y1): return lambda x, y: v0 + (v1 - v0) * (y - y0) / max(1, y1 - y0)

pid = 0
# Vista de los mapas de B/N: de frente y desde arriba. Las tapas (techo del casco, cabina, cajas de misiles, rodillas, pies) se ven grandes y
# en profundidad; los frentes, cortos; las patas, acortadas bajo el casco; el canon, tumbado sobre el casco hacia abajo de la pantalla, con
# la boca asomando por el borde; el radar, subiendo del casco
# los bajos del casco, entre las patas: en sombra (detras de ellas)
pid += 1
paint(shape(lambda d: d.rectangle((44, 116, 164, 124))), lambda x, y: 2, pid, cam=False)
# las patas: la rodilla (su tapa con luz y su frente con la rotula), la espinilla que se estrecha (luz a la izquierda) con el piston de dentro y
# el pie ancho (su tapa, en profundidad, con sus dos dedos, y su frente)
for x0, inner in ((58, 1), (122, -1)):
    pid += 1
    paint(shape(lambda d: d.polygon([(x0 - 1, 140), (x0 + 25, 140), (x0 + 22, 166), (x0 + 2, 166)])),
          lambda x, y: (5.8 if x < x0 + 5 else 4.6) - (y - 140) / 26 * 1.2, pid)
    px = x0 + (19 if inner == 1 else 2)
    paint(shape(lambda d: d.rectangle((px, 134, px + 3, 162))), lambda x, y: 6.5 if x == px else 3, pid, cam=False)   # piston
    pid += 1
    paint(shape(lambda d: d.rectangle((x0 - 6, 118, x0 + 30, 141))), lambda x, y: 7.6 if y < 128 else 5.3 - (y - 128) / 13 * 1.3, pid)   # rodilla
    for yy in range(118, 123):                                          # (la sombra del casco sobre lo alto de la rodilla)
        for xx in range(x0 - 6, x0 + 31):
            if idx[yy, xx] >= 0: idx[yy, xx] = max(1, idx[yy, xx] - 2)
    pid += 1
    paint(shape(lambda d: d.ellipse((x0 + 7, 129, x0 + 17, 139))), lambda x, y: 7.5 if y < 133 else 4.5, pid, cam=False)   # su rotula
    pid += 1
    paint(shape(lambda d: d.polygon([(x0 - 8, 164), (x0 + 32, 164), (x0 + 40, 178), (x0 - 16, 178)])), grad(8, 7, 164, 178), pid)   # pie: tapa
    paint(shape(lambda d: d.polygon([(x0 - 16, 178), (x0 + 40, 178), (x0 + 40, 186), (x0 + 36, 190), (x0 - 12, 190), (x0 - 16, 186)])),
          grad(5, 3.6, 178, 190), pid)                                  #   y frente
    for yy in range(168, 191): idx[yy, x0 + 11:x0 + 13] = 1             # (la junta entre sus dos dedos)
    for rx in (x0 - 12, x0 + 36): idx[183, rx] = 7                      # (sus remaches)
# las cajas de misiles a los lados: su tapa (en profundidad) y su frente, con las bocas de los tubos mirando hacia nosotros
for x0 in (10, 178):
    pid += 1
    paint(shape(lambda d: d.rectangle((x0, 56, x0 + 20, 80))), grad(8, 7.2, 56, 80), pid)
    paint(shape(lambda d: d.rectangle((x0, 80, x0 + 20, 100))), grad(5.2, 4, 80, 100), pid)
    for i in range(2):
        for j in range(2):
            cx, cy = x0 + 6 + i * 9, 85 + j * 9
            paint(shape(lambda d: d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3))), lambda x, y: 0, pid, cam=False)
            idx[cy - 3, cx - 1:cx + 1] = 6
# el casco: el techo (grande, en profundidad: mas estrecho al fondo, claro), su canto de luz y el frente (corto, mas oscuro hacia abajo)
pid += 1
paint(shape(lambda d: d.polygon([(50, 34), (158, 34), (178, 92), (30, 92)])), grad(8.8, 7.2, 34, 92), pid)
paint(shape(lambda d: d.polygon([(30, 92), (178, 92), (178, 108), (170, 116), (38, 116), (30, 108)])), grad(5.6, 3.6, 92, 116), pid)
HULL = pid
for x in range(31, 178): idx[92, x] = 9                                 # (el canto del techo con el frente, con luz)
for x in range(40, 169): idx[64, x] = 6                                 # (una junta del techo, a lo ancho)
pid += 1                                                                # la escotilla del techo, al fondo (pieza aparte: su contorno)
paint(shape(lambda d: d.rectangle((90, 38, 118, 48))), lambda x, y: 6.6 if y < 41 else 5.2, pid, cam=False)
for xx in range(96, 113): idx[44, xx] = 2                               # (su asa)
# la cabina cuadrada, sobre el techo hacia delante: su tapa (grande), su frente (corto) con la ranura y el piloto, y su sombra en el canto
pid += 1
paint(shape(lambda d: d.rectangle((86, 54, 122, 80))), grad(9, 8, 54, 80), pid)
paint(shape(lambda d: d.rectangle((86, 80, 122, 92))), grad(6.4, 5, 80, 92), pid)
CABIN = pid
for yy in range(93, 96):
    for xx in range(86, 123): idx[yy, xx] = max(1, idx[yy, xx] - 2)
# el canon de railes, a la izquierda: su cuna sobre el techo (tapa y frente) y el tubo tumbado hacia abajo de la pantalla (un cilindro: luz a
# la izquierda, con sus railes a los lados), que asoma por el canto del casco, con el freno de boca (su tapa, su frente con las ranuras y el anima)
pid += 1
paint(shape(lambda d: d.rectangle((40, 44, 70, 66))), grad(8.4, 7.4, 44, 66), pid)
paint(shape(lambda d: d.rectangle((40, 66, 70, 74))), grad(5.4, 4.4, 66, 74), pid)
pid += 1
paint(shape(lambda d: d.rectangle((49, 64, 61, 102))), lambda x, y: 7.2 - abs(x - 52) * 0.5, pid, cam=False)
for x in (49, 60): idx[64:102, x] = 2                                   # (los railes)
paint(shape(lambda d: d.rectangle((45, 98, 65, 103))), lambda x, y: 7.6, pid, cam=False)   # el freno de boca: su tapa
paint(shape(lambda d: d.rectangle((45, 103, 65, 112))), lambda x, y: 5 if x < 61 else 4, pid, cam=False)   #   y su frente
for xx in (46, 63): idx[105:110, xx:xx + 2] = 1                          # (sus ranuras)
paint(shape(lambda d: d.ellipse((50, 104, 60, 112))), lambda x, y: 0, pid, cam=False)   # (el anima, hacia nosotros)
# el radar redondo, a la derecha: su mastil, que sube del techo, y el plato, que mira hacia delante y algo hacia arriba
pid += 1
paint(shape(lambda d: d.rectangle((147, 38, 152, 72))), lambda x, y: 6.5 if x < 149 else 4, pid, cam=False)
paint(shape(lambda d: d.rectangle((143, 70, 156, 74))), lambda x, y: 5, pid, cam=False)   # (su pie, sobre el techo)
paint(shape(lambda d: d.ellipse((130, 8, 170, 44))), lambda x, y: 8.5 if (x - 150) + (y - 26) < -6 else 4.5, pid, cam=False)
paint(shape(lambda d: d.ellipse((134, 12, 166, 40))), lambda x, y: 5 + (y - 12) / 28 * 2.6, pid, cam=False)
paint(shape(lambda d: d.ellipse((146, 22, 154, 30))), lambda x, y: 3 if y > 25 else 7.5, pid, cam=False)

# el camuflaje: manchas de borde nitido (las del sprite de combate), grandes e irregulares, oscuras y claras, sin pixeles sueltos
rng = np.random.default_rng(11)
def blotches(sigma, thr, seed):
    n = ndimage.gaussian_filter(np.random.default_rng(seed).random((H, W)), sigma, mode="wrap"); n = (n - n.min()) / (n.max() - n.min())
    m = n > thr
    return ndimage.binary_opening(ndimage.binary_closing(m, np.ones((3, 3))), np.ones((3, 3)))
dark_b, lite_b = blotches(4.0, 0.60, 11), blotches(3.5, 0.64, 23) 
on = (idx >= 0) & armor
idx[on & dark_b] -= 2
idx[on & lite_b & ~dark_b] += 1
idx[(idx < 0) & (part >= 0)] = 0
idx = np.where(part >= 0, np.clip(idx, 0, len(T) - 1), -1)
# juntas de las planchas del frente del casco y sus remaches; la ranura de la cabina con su piloto
for x in (66, 104, 142):
    for y in range(94, 115):
        if part[y, x] == HULL: idx[y, x] = 1; idx[y, x + 1] = min(len(T) - 1, idx[y, x + 1] + 1)
for x in (66, 104, 142):
    for y in (99, 110): idx[y, x - 3] = idx[y, x + 4] = 8
idx[84:87, 92:117] = 0
col = np.array([T[i] for i in range(len(T))])
img = np.zeros((H, W, 4), np.uint8)
img[idx >= 0, :3] = col[idx[idx >= 0]]; img[idx >= 0, 3] = 255
img[85:86, 102:106, :3] = (110, 220, 150)                               # (el piloto verde de la cabina)
# contornos: donde una pieza da al fondo, el tono mas oscuro; donde da a otra pieza (por delante), uno algo menos oscuro
pad = np.pad(part, 1, constant_values=-1)
for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    nb = pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
    edge = (part >= 0) & (nb != part)
    img[edge & (nb < 0), :3] = T[0]
    img[edge & (nb >= 0) & (part > nb), :3] = T[1]
Image.fromarray(img).save("work/blocks/rex_mapa.png")
out = Image.new("RGBA", (W * 3 + 20, H * 3 + 20), (40, 46, 52, 255))
out.alpha_composite(Image.fromarray(img).resize((W * 3, H * 3), Image.NEAREST), (10, 10))
out.save("work/capturas/rex_mapa_frente.png")
print("REX de frente:", (W, H))
