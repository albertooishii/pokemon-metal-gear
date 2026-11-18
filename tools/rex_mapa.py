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
W, H = 208, 204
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
# los bajos del casco, entre las patas: en sombra (detras de ellas)
pid += 1
paint(shape(lambda d: d.rectangle((48, 108, 156, 118))), lambda x, y: 2, pid, cam=False)
# las patas, gruesas: el muslo blindado (su tapa con luz, el frente y el costado de fuera a media luz), la rodilla con su rotula, la espinilla
# que se estrecha hacia el tobillo con su placa y su canto de luz, el piston de dentro y el pie ancho con sus dos dedos
for x0, inner in ((58, 1), (122, -1)):
    out_side = (x0 - 4, x0 - 1) if inner == 1 else (x0 + 25, x0 + 28)
    pid += 1
    paint(shape(lambda d: d.rectangle((x0 - 4, 104, x0 + 28, 128))),
          lambda x, y: (7.4 if y < 108 else 5.2 - (y - 108) / 20) - (1.2 if out_side[0] <= x <= out_side[1] else 0), pid)
    pid += 1
    paint(shape(lambda d: d.polygon([(x0 - 1, 146), (x0 + 25, 146), (x0 + 22, 176), (x0 + 2, 176)])),
          lambda x, y: (5.6 if x < x0 + 5 else 4.6) - (y - 146) / 30 * 1.3, pid)
    px = x0 + (19 if inner == 1 else 2)                                 # el piston hidraulico, por la cara de dentro
    paint(shape(lambda d: d.rectangle((px, 128, px + 3, 170))), lambda x, y: 6.5 if x == px else 3, pid, cam=False)
    pid += 1
    paint(shape(lambda d: d.rectangle((x0 - 6, 125, x0 + 30, 147))), lambda x, y: 7.6 if y < 129 else 5.3 - (y - 129) / 18 * 1.4, pid)   # rodilla
    pid += 1
    paint(shape(lambda d: d.ellipse((x0 + 6, 129, x0 + 18, 141))), lambda x, y: 7.5 if y < 134 else 4.5, pid, cam=False)          # su rotula
    pid += 1
    paint(shape(lambda d: d.polygon([(x0 - 10, 176), (x0 + 34, 176), (x0 + 40, 183), (x0 + 40, 196), (x0 - 16, 196), (x0 - 16, 183)])),
          lambda x, y: 7.6 if y < 182 else 5 - (y - 182) / 14 * 1.6, pid)  # pie: su tapa y su frente
    for yy in range(186, 197): idx[yy, x0 + 11:x0 + 13] = 1             # (la junta entre sus dos dedos)
    for rx in (x0 - 12, x0 + 36): idx[189, rx] = 7                      # (sus remaches)
    for yy in range(104, 112):                                          # (la sombra del casco sobre lo alto del muslo)
        for xx in range(x0 - 4, x0 + 29):
            if idx[yy, xx] >= 0: idx[yy, xx] = max(1, idx[yy, xx] - 2)
# los lanzamisiles a los lados: la caja (tapa y frente) y sus tubos
for x0 in (14, 170):
    pid += 1
    paint(shape(lambda d: d.rectangle((x0, 68, x0 + 22, 102))), lambda x, y: 7.4 if y < 72 else 5.2 - (y - 72) / 30 * 1.4, pid)
    for i in range(2):
        for j in range(3):
            cx, cy = x0 + 6 + i * 10, 79 + j * 8
            paint(shape(lambda d: d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3))), lambda x, y: 0, pid, cam=False)
            idx[cy - 3, cx - 1:cx + 1] = 6                              # (el borde de arriba del tubo, con luz)
# el casco: la tapa (clara, con su canto de luz) y la cara de delante (mas oscura hacia abajo), con los chaflanes a media luz
pid += 1
paint(shape(lambda d: d.polygon([(52, 48), (152, 48), (170, 68), (34, 68)])), grad(8.6, 7.4, 48, 68), pid)
paint(shape(lambda d: d.polygon([(34, 68), (170, 68), (170, 100), (157, 113), (47, 113), (34, 100)])), grad(5.6, 3.4, 68, 113), pid)
paint(shape(lambda d: d.polygon([(34, 100), (47, 113), (47, 100)])), lambda x, y: 4, pid)
paint(shape(lambda d: d.polygon([(170, 100), (157, 113), (157, 100)])), lambda x, y: 3, pid)
HULL = pid
for x in range(35, 170): idx[68, x] = 9                                 # (el canto de la tapa con el frente, con luz)
pid += 1                                                                # (pieza aparte: su contorno la separa de la tapa)
paint(shape(lambda d: d.rectangle((124, 52, 140, 61))), lambda x, y: 6.4 if y < 54 else 5, pid, cam=False)
for xx in range(128, 137): idx[57, xx] = 2                             # (su asa)   # la escotilla de la tapa, a la derecha
for yy in range(71, 74):                                                # (la sombra de la cabina sobre el frente del casco)
    for xx in range(87, 118): idx[yy, xx] = max(1, idx[yy, xx] - 2)
# la cabina cuadrada: su tapa, su frente y la ranura, con un piloto verde
pid += 1
paint(shape(lambda d: d.rectangle((87, 36, 117, 47))), grad(9, 8, 36, 47), pid)
paint(shape(lambda d: d.rectangle((87, 47, 117, 70))), grad(6.4, 4.6, 47, 70), pid)
CABIN = pid
# el canon de railes, a la izquierda, apuntando hacia nosotros: su cuna sobre el casco (tapa y frente), el tubo que asoma hacia delante y abajo
# (un cilindro: luz a la izquierda, sombra a la derecha, con sus raíles arriba y abajo) y el freno de boca con sus ranuras y el anima
pid += 1
paint(shape(lambda d: d.rectangle((42, 38, 70, 56))), lambda x, y: 7.8 if y < 43 else 5.4 - (y - 43) / 13, pid)
paint(shape(lambda d: d.rectangle((49, 50, 63, 66))), lambda x, y: 7 - abs(x - 53) * 0.45, pid, cam=False)
for x in (49, 62): idx[50:66, x] = 2                                    # (los railes, a los lados del tubo)
paint(shape(lambda d: d.rounded_rectangle((44, 62, 68, 80), 4)), lambda x, y: (7 if y < 66 else 5) - (0.8 if x > 60 else 0), pid, cam=False)
paint(shape(lambda d: d.rectangle((44, 68, 47, 74))), lambda x, y: 1, pid, cam=False)   # las ranuras del freno de boca
paint(shape(lambda d: d.rectangle((65, 68, 68, 74))), lambda x, y: 1, pid, cam=False)
paint(shape(lambda d: d.ellipse((50, 65, 62, 77))), lambda x, y: 2, pid, cam=False)
paint(shape(lambda d: d.ellipse((52, 67, 60, 75))), lambda x, y: 0, pid, cam=False)
# el radar redondo, a la derecha: su mastil y el plato (el borde con luz arriba a la izquierda, el cuenco y la antena del centro)
pid += 1
paint(shape(lambda d: d.rectangle((145, 28, 151, 50))), lambda x, y: 6.5 if x < 147 else 4, pid, cam=False)
paint(shape(lambda d: d.ellipse((132, 4, 164, 36))), lambda x, y: 8.5 if (x - 148) + (y - 20) < -4 else 4.5, pid, cam=False)
paint(shape(lambda d: d.ellipse((136, 8, 160, 32))), lambda x, y: 5 + (y - 8) / 24 * 2.4, pid, cam=False)
paint(shape(lambda d: d.ellipse((144, 16, 152, 24))), lambda x, y: 3 if y > 19 else 7, pid, cam=False)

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
# juntas de las planchas del casco y sus remaches; la ranura de la cabina con su piloto
for x in (70, 102, 134):
    for y in range(72, 110):
        if part[y, x] == HULL: idx[y, x] = 1; idx[y, x + 1] = min(len(T) - 1, idx[y, x + 1] + 1)
for y, (x0, x1) in ((86, (40, 165)),):
    for x in range(x0, x1):
        if part[y, x] == HULL: idx[y, x] = 1; idx[y + 1, x] = min(len(T) - 1, idx[y + 1, x] + 1)
for x in (70, 102, 134):
    for y in (78, 96): idx[y, x - 3] = idx[y, x + 4] = 8
idx[57:61, 92:113] = 0
col = np.array([T[i] for i in range(len(T))])
img = np.zeros((H, W, 4), np.uint8)
img[idx >= 0, :3] = col[idx[idx >= 0]]; img[idx >= 0, 3] = 255
img[58:60, 101:104, :3] = (110, 220, 150)                               # (el piloto verde de la cabina)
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
