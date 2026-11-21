#!/usr/bin/env python3
"""El jeep de la huida (MGS1, cap. 26), desde el diseno de Gemini elegido por el autor (work/gemini/jeep_sur/1.png, visto desde arriba mirando
hacia abajo), sin girarlo ni aplastarlo:
  - sus pixeles reales (grid_sample.py, bloques de 7) y a la mitad, bloque a bloque y sin emborronar (en cada 2x2 manda el contorno si ocupa
    la mitad; si no, el color que mas se repite): 49 x 71 px de arte, unas 3 x 4,5 casillas;
  - el jeep va siempre recto: solo se animan las ruedas. Filas 0 y 3 (abajo y arriba): las bandas de las cuatro ruedas avanzan (4 fotogramas);
    filas 1 y 2 (izquierda y derecha: esquivando), las de delante inclinadas (// o \\) y girando igual.
Los que van en el (Snake de pie tras la ametralladora; Meryl u Otacon, o Liquid, al volante) no se dibujan aqui: los pone el juego encima con
sus propios sprites de mapa (MGJeep, escape.rb), en RIDERS.
Uso: PYTHONPATH=tools/pilfix python3 tools/jeep_sprite.py [--install] -> work/capturas/jeep_nuevo.png (y el GIF jeep_nuevo.gif)"""
import sys, subprocess, json
import numpy as np
from collections import Counter
from PIL import Image, ImageDraw

SRC = "work/gemini/jeep_sur/1.png"
TMP = "work/gemini/jeep_sur/1_px.png"
FW, FH = 64, 80                                                                 # (el lienzo de cada fotograma, en px de arte; en el juego, x2)
REAR, FRONT = (13, 31), (47, 66)                                                # (filas de las ruedas de atras y de delante)
TIRE_W = 6                                                                      # (columnas de rueda a cada lado)
RIDERS = {"gunner": [23, 8], "driver": [33, 27]}                               # (donde van los pies de cada uno en el jeep, px de arte desde arriba izq.)

def half(a, oy=1, ox=0):
    H, W = a.shape[:2]; H2, W2 = (H - oy + 1) // 2, (W - ox + 1) // 2
    out = np.zeros((H2, W2, 4), np.uint8)
    for y in range(H2):
        for x in range(W2):
            blk = a[oy + 2 * y:oy + 2 * y + 2, ox + 2 * x:ox + 2 * x + 2].reshape(-1, 4)
            op = [tuple(p) for p in blk if p[3] > 0]
            if len(op) < 2: continue
            lum = [0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2] for p in op]
            dark = [p for p, l in zip(op, lum) if l < 48]
            if len(dark) >= 2: out[y, x] = min(dark, key=lambda p: sum(p[:3]))
            else: out[y, x] = Counter([p for p, l in zip(op, lum) if l >= 48] or op).most_common(1)[0][0]
    return out

def jeep():
    subprocess.run(["python3", "tools/gemini/grid_sample.py", SRC, TMP, "7"], check=True, capture_output=True)
    a = np.array(Image.open(TMP).convert("RGBA")).astype(int)
    ys, xs = np.nonzero(a[..., 3]); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    j = half(a); r, g, b = (j[..., k].astype(int) for k in range(3))
    j[(j[..., 3] > 0) & (r - g > 14) & (b - g > 14), :3] = (30, 34, 38)         # (restos del fondo magenta: al contorno)
    return j

def tire_mask(j, rows):
    m = np.zeros(j.shape[:2], bool); W = j.shape[1]
    m[rows[0]:rows[1] + 1, :TIRE_W] = True; m[rows[0]:rows[1] + 1, W - TIRE_W:] = True
    return m & (j[..., 3] > 0)

def roll(j, phase, steer=0):
    """las bandas de las ruedas avanzan (phase 0-3: lo de dentro de cada rueda baja phase px, en bucle; el contorno de arriba y abajo, quieto);
    steer: -1/1, las de delante inclinadas"""
    out = j.copy()
    for rows in (REAR, FRONT):
        a, b = rows[0] + 2, rows[1] - 1
        for xs in (range(0, TIRE_W), range(j.shape[1] - TIRE_W, j.shape[1])):
            for x in xs:
                col = j[a:b, x].copy()
                if col[..., 3].all(): out[a:b, x] = np.roll(col, phase, 0)
    if steer:                                                                   # las de delante, inclinadas: neumaticos limpios (contorno oscuro,
        tm = tire_mask(j, FRONT)                                                #   bandas que giran), por detras de la carroceria
        body = out.copy(); body[tm] = 0
        tires = np.zeros_like(out); yc = (FRONT[0] + FRONT[1]) / 2; W = j.shape[1]
        OUT_C, TREAD = (30, 34, 38, 255), ((44, 49, 46, 255), (62, 68, 64, 255))
        for y in range(FRONT[0] + 1, FRONT[1]):
            dx = int(round((y - yc) * 0.3 * steer))
            for x0 in (0, W - TIRE_W):
                xa = x0 + dx
                edge = y in (FRONT[0] + 1, FRONT[1] - 1)
                for x in range(max(0, xa), min(W, xa + TIRE_W)):
                    side = x in (xa, xa + TIRE_W - 1)
                    tires[y, x] = OUT_C if edge or side else TREAD[((y + phase) // 2) % 2]
        out = tires; keep = body[..., 3] > 0; out[keep] = body[keep]
    return out

def frame(j, phase, steer):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = (FW - j.shape[1]) // 2, FH - j.shape[0] - 3
    d.ellipse((ox + 1, oy + j.shape[0] - 8, ox + j.shape[1] - 1, oy + j.shape[0] + 3), fill=(10, 14, 22, 90))   # su sombra en el suelo
    im.alpha_composite(Image.fromarray(roll(j, phase, steer)), (ox, oy))
    return im, (ox, oy)

def main():
    j = jeep()
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    for r, steer in enumerate((0, -1, 1, 0)):                                   # (abajo, izquierda, derecha, arriba: como las filas de un charset)
        for c in range(4):
            fr, off = frame(j, c, steer); sheet.alpha_composite(fr, (c * FW, r * FH))
    riders = {k: [off[0] + x, off[1] + y] for k, (x, y) in RIDERS.items()}    # (en el lienzo del fotograma)
    # vista previa (x3) con los sitios de los que van en el (solo las marcas: sus sprites los pone el juego) y el GIF
    prev = Image.new("RGBA", sheet.size, (70, 78, 86, 255)); prev.alpha_composite(sheet); pd = ImageDraw.Draw(prev)
    for c in range(4):
        for r in range(4):
            for k, (x, y) in riders.items(): pd.rectangle((c * FW + x - 1, r * FH + y - 1, c * FW + x + 1, r * FH + y + 1), outline=(240, 80, 80))
    prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("work/capturas/jeep_nuevo.png")
    frames = []
    for r, n in ((0, 8), (1, 8), (0, 4), (2, 8)):
        for k in range(n):
            f = Image.new("RGBA", (FW, FH), (70, 78, 86, 255)); f.alpha_composite(sheet.crop(((k % 4) * FW, r * FH, (k % 4 + 1) * FW, (r + 1) * FH)))
            frames.append(f.resize((FW * 4, FH * 4), Image.NEAREST).convert("RGB"))
    frames[0].save("work/capturas/jeep_nuevo.gif", save_all=True, append_images=frames[1:], duration=90, loop=0)
    json.dump({"frame": [FW * 2, FH * 2], "riders": {k: [x * 2, y * 2] for k, (x, y) in riders.items()}}, open("work/blocks/jeep_riders.json", "w"))
    print("-> work/capturas/jeep_nuevo.png y .gif", riders)
    if "--install" in sys.argv:
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("game/Graphics/Characters/$jeep.png")
        print("-> game/Graphics/Characters/$jeep.png")

if __name__ == "__main__":
    main()
