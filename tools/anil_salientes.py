#!/usr/bin/env python3
"""Saca de los mapas de cueva de Pokemon Anil (referencias/anil) los salientes oscuros de la roca (las piezas de prioridad alta de
Cueva1.png, filas 53-87 de su primer juego de colores: tapan a quien pasa por debajo) con su forma y el suelo/roca que tienen debajo
(la casilla de alrededor incluida), para ponerlos en la Cueva donde casen igual (tools/blocks/cueva_blocks.py).
Uso: python3 tools/anil_salientes.py  ->  tools/blocks/anil_salientes.json"""
import json, subprocess, tempfile, os, collections
R = "referencias/anil/Pokemon Anil v4.14/Data/"
DUMP = r'''
require_relative "#{ARGV[1]}/tools/rxdata"
require "json"
ts = rx_load(ARGV[0] + "Tilesets.rxdata"); infos = rx_load(ARGV[0] + "MapInfos.rxdata")
iv = ->(o, k) { o.instance_variable_get("@#{k}") }
caves = ts.each_with_index.select { |t, i| t && iv.(t, :tileset_name) == "Cueva1" }.map { |t, i| i }
maps = infos.keys.filter_map do |id|
  f = ARGV[0] + format("Map%03d.rxdata", id); next unless File.exist?(f)
  m = rx_load(f); next unless caves.include?(iv.(m, :tileset_id))
  raw = iv.(iv.(m, :data), :raw); _, xs, ys = raw[0, 20].unpack("l<5")
  { "w" => xs, "h" => ys, "data" => raw[20..].unpack("s<*") }
end
puts JSON.dump(maps)
'''
with tempfile.NamedTemporaryFile("w", suffix=".rb", delete=False) as f: f.write(DUMP)
maps = json.loads(subprocess.run(["ruby", f.name, R, os.getcwd()], capture_output=True, text=True, check=True).stdout); os.unlink(f.name)
OFFS = [0, 97, 194, 302, 402, 501]                                           # (Cueva1 repite el juego de piezas en varios colores)
def canon(t):
    if t < 384: return None
    i = t - 384; return i - 8 * max(o for o in OFFS if o <= i // 8)
WALLS = range(152, 246)                                                      # (el bloque de roca con hueco y la isla: paredes)
shapes = collections.defaultdict(set); count = collections.Counter()
for m in maps:
    w, h, d = m["w"], m["h"], m["data"]
    Tz = lambda x, y, z: canon(d[x + y * w + z * w * h])
    def floor(x, y):
        if not (0 <= x < w and 0 <= y < h): return False
        l0 = Tz(x, y, 0)
        return l0 is not None and l0 < 19 and all(Tz(x, y, z) not in WALLS for z in (1, 2))
    cells = {(x, y): Tz(x, y, z) for y in range(h) for x in range(w) for z in (1, 2) if Tz(x, y, z) is not None and 424 <= Tz(x, y, z) <= 703}
    seen = set()
    for s in cells:
        if s in seen: continue
        comp, todo = {}, [s]
        while todo:
            c = todo.pop()
            if c in seen or c not in cells: continue
            seen.add(c); comp[c] = cells[c]; todo += [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        x0, y0 = min(x for x, _ in comp), min(y for _, y in comp); x1, y1 = max(x for x, _ in comp), max(y for _, y in comp)
        key = tuple(sorted(((x - x0, y - y0), t) for (x, y), t in comp.items()))
        shapes[key].add("|".join("".join("." if floor(x, y) else "#" for x in range(x0 - 1, x1 + 2)) for y in range(y0 - 1, y1 + 2)))
        count[key] += 1
out = [{"cells": [[x, y, t] for (x, y), t in k], "ctx": sorted(shapes[k])} for k, n in count.most_common() if n >= 2 and len(k) >= 4]
json.dump(out, open("tools/blocks/anil_salientes.json", "w"))
print(len(out), "salientes;", sum(len(o["ctx"]) for o in out), "sitios")
