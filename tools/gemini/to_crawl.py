#!/usr/bin/env python3
"""Hojas de gatear de Gemini (una por direccion: abajo, izquierda, arriba; rejilla de 4 fotogramas dibujados con
bloques de 16 px, como la referencia x16) -> charset 4x4 (abajo, izquierda, derecha = espejo, arriba) con los pixeles
exactos de cada fotograma, centrado y apoyado en la base de la vineta de 32. Uso: to_crawl.py abajo.png izq.png arriba.png salida.png"""
import sys, numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from grid_sample import sample
S = 32

def frames(path, block=16):
    """Pixeles exactos de toda la hoja; fuera las lineas de rejilla; cada fotograma = una silueta (8-conexa),
    con sus trocitos sueltos cercanos; las 4 mayores, en orden de lectura"""
    nat, _ = sample(path, block); a = np.asarray(nat).copy()
    line = (a[..., 3] > 0) & (a[..., :3].astype(int).sum(2) < 150)              # rejilla: lineas oscuras de lado a lado
    for y in range(a.shape[0]):
        if line[y].mean() > 0.9: a[y, :, 3] = 0
    for x in range(a.shape[1]):
        if line[:, x].mean() > 0.9: a[:, x, 3] = 0
    op = a[..., 3] > 0
    lab, n = ndimage.label(op, structure=np.ones((3, 3)))
    sls = ndimage.find_objects(lab); sizes = ndimage.sum(op, lab, range(1, n + 1))
    main = sorted(range(n), key=lambda i: -sizes[i])[:4]
    groups = {i: [i] for i in main}
    for j in range(n):                                                          # trozos sueltos -> la silueta mas cercana
        if j in main or sizes[j] < 2: continue
        cy, cx = [(s_.start + s_.stop) / 2 for s_ in sls[j]]
        best = min(main, key=lambda i: abs(cy - (sls[i][0].start + sls[i][0].stop) / 2) + abs(cx - (sls[i][1].start + sls[i][1].stop) / 2))
        groups[best].append(j)
    order = sorted(main, key=lambda i: (round(sls[i][0].start / 20), sls[i][1].start))
    out = []
    for i in order:
        m = np.isin(lab, [g + 1 for g in groups[i]]); ys, xs = np.where(m)
        crop = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(); crop[~m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 3] = 0
        f = Image.fromarray(crop)
        if f.width > S or f.height > S: f = f.crop((max(0, (f.width - S) // 2), max(0, f.height - S), max(0, (f.width - S) // 2) + min(S, f.width), f.height))
        fr = Image.new("RGBA", (S, S), (0, 0, 0, 0)); fr.alpha_composite(f, ((S - f.width) // 2, S - f.height - 1 if f.height < S else 0))
        out.append(fr)
    return out

def build(down, left, up, dst):
    rows = [frames(down), frames(left), None, frames(up)]
    rows[2] = [ImageOps.mirror(f) for f in rows[1]]
    sheet = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    for r, fr in enumerate(rows):
        for c, f in enumerate(fr[:4]): sheet.alpha_composite(f, (c * S, r * S))
    sheet.resize((S * 8, S * 8), Image.NEAREST).save(dst)

if __name__ == "__main__":
    build(*sys.argv[1:5])
