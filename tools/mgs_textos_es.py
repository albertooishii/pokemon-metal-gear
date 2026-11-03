#!/usr/bin/env python3
"""Textos del MGS1 de PS1 en castellano (SLES-01734/01734-1, la copia del autor en referencias/backup/): saca los archivos de cada disco
(ISO9660 de un .bin MODE2/2352) y vuelca sus textos, con la direccion delante, como el volcado en ingles (referencias/mgs_volcado_ingles/).
El texto va en ASCII; el salto de linea es 80 23 80 4E y las letras propias del castellano, 1F + un codigo (TABLA).
Salida: referencias/mgs_textos_es/<disco>_<archivo>.txt (los archivos del disco, en work/mgs_es/, se sacan una vez).
Uso: python3 tools/mgs_textos_es.py"""
import os, re, struct
DISCS = {"cd1": "referencias/backup/Metal Gear Solid CD-1.bin", "cd2": "referencias/backup/Metal Gear Solid CD-2.bin"}
FILES = ["RADIO.DAT", "STAGE.DIR", "DEMO.DAT", "BRF.DAT", "MGS1.EXE"]          # (el codec, las zonas, las escenas, los informes, el programa)
TABLA = {0x08: "á", 0x0f: "é", 0x13: "í", 0x18: "ó", 0x1d: "ú", 0x17: "ñ", 0x41: "¿", 0x42: "¡", 0x4a: "…"}
OUT = "referencias/mgs_textos_es"

def extract(src, out):
    f = open(src, "rb")
    def sec(n, count=1):
        f.seek(n * 2352); raw = f.read(count * 2352)
        return b"".join(raw[i * 2352 + 24:i * 2352 + 24 + 2048] for i in range(count))
    def walk(rec, path):
        lba, size = struct.unpack("<I", rec[2:6])[0], struct.unpack("<I", rec[10:14])[0]
        data = sec(lba, (size + 2047) // 2048)[:size]; i = 0
        while i < len(data):
            l = data[i]
            if l == 0: i = (i // 2048 + 1) * 2048; continue
            r = data[i:i + l]; name = r[33:33 + r[32]]
            if name not in (b"\0", b"\1"):
                p = os.path.join(path, name.decode("ascii", "replace").split(";")[0]); l2, s2 = struct.unpack("<I", r[2:6])[0], struct.unpack("<I", r[10:14])[0]
                if r[25] & 2: os.makedirs(os.path.join(out, p), exist_ok=True); walk(r, p)
                else: open(os.path.join(out, p), "wb").write(sec(l2, (s2 + 2047) // 2048)[:s2])
            i += l
    os.makedirs(out, exist_ok=True); walk(sec(16)[156:190], "")

CHUNK = re.compile(rb"(?:[\x20-\x7e]|\x1f[" + re.escape(bytes(TABLA)) + rb"]|\x80#\x80N)+")
def texts(data):
    for m in CHUNK.finditer(data):
        s = m.group(0).replace(b"\x80#\x80N", b" ")
        t = re.sub(rb"\x1f(.)", lambda k: TABLA[k.group(1)[0]].encode(), s).decode("utf-8")
        if len(t) >= 8 and sum(c.isalpha() for c in t) >= len(t) * 0.6 and " " in t: yield m.start(), t.strip()

os.makedirs(OUT, exist_ok=True)
for disc, src in DISCS.items():
    root = f"work/mgs_es/{disc}"
    if not os.path.exists(f"{root}/MGS"): extract(src, root)
    for name in FILES:
        f = f"{root}/MGS/{name}"
        if not os.path.exists(f) or (disc != "cd1" and open(f, "rb").read() == open(f"work/mgs_es/cd1/MGS/{name}", "rb").read()): continue   # (lo repetido
        data = open(f, "rb").read()                                                                                                         #   del disco 1, no)
        lines = [f"0x{o:x}: {t}" for o, t in texts(data)]
        open(f"{OUT}/{disc}_{name.split('.')[0].lower()}.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(disc, name, len(lines), "frases")
