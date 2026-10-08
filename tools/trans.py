#!/usr/bin/env python3
"""Traduccion por lotes de game/Text_spanish_core.
  split           -> work/tr/NOMBRE.NNN.en (un texto por linea)
  check PREFIJO   -> valida work/tr/PREFIJO.es contra .en (n lineas, marcas)
  merge           -> escribe traducciones en los .txt (segunda linea de cada par)
"""
import glob, os, re, sys
D, W = "game/Text_spanish_core", "work/tr"
SIZE = {"POKEDEX_ENTRIES": 100, "ITEM_DESCRIPTIONS": 250, "MOVE_DESCRIPTIONS": 250, "ABILITY_DESCRIPTIONS": 260}
TOK = re.compile(r"\{[^}]*\}|<<[^>]*>>|\\[a-zA-Z]+\[[^\]]*\]|\\[a-zA-Z]|%[sd]|\\[\\.|^!]")

def load(name):
    raw = open(f"{D}/{name}.txt", encoding="utf-8-sig", newline="").read().split("\r\n")
    head, body = raw[:4], raw[4:]
    if body[-1] == "": body = body[:-1]
    return head, body

def chunks(name, n):
    s = SIZE.get(name, 300)
    return [(i // s, i, min(i + s, n)) for i in range(0, n, s)]

def split():
    os.makedirs(W, exist_ok=True)
    for f in sorted(glob.glob(f"{D}/*.txt")):
        name = os.path.basename(f)[:-4]
        _, body = load(name)
        keys = body[0::2]
        for k, a, b in chunks(name, len(keys)):
            open(f"{W}/{name}.{k:03d}.en", "w", encoding="utf-8", newline="\n").write("\n".join(keys[a:b]) + "\n")
    print("ok", len(os.listdir(W)))

def check(prefix):
    en = open(f"{W}/{prefix}.en", encoding="utf-8").read().split("\n")[:-1]
    es = open(f"{W}/{prefix}.es", encoding="utf-8").read().split("\n")
    if es and es[-1] == "": es = es[:-1]
    if len(en) != len(es):
        print(f"{prefix}: LINEAS {len(en)} != {len(es)}"); return False
    bad = [i + 1 for i, (a, b) in enumerate(zip(en, es)) if sorted(TOK.findall(a)) != sorted(TOK.findall(b))]
    if bad:
        print(f"{prefix}: marcas distintas en lineas {bad[:20]}"); return False
    print(f"{prefix}: OK"); return True

def merge():
    for f in sorted(glob.glob(f"{D}/*.txt")):
        name = os.path.basename(f)[:-4]
        head, body = load(name)
        n = sum(len(open(f, encoding="utf-8").read().split("\n")) - 1 for f in glob.glob(f"{W}/{name}.[0-9][0-9][0-9].en"))
        body = body[:2 * n]                       # descarta lo anadido despues (plugins, overrides)
        keys = body[0::2]; out = list(body)
        for k, a, b in chunks(name, len(keys)):
            p = f"{W}/{name}.{k:03d}.es"
            if not os.path.exists(p):
                print("falta", p); continue
            es = open(p, encoding="utf-8").read().split("\n")
            if es[-1] == "": es = es[:-1]
            assert len(es) == b - a, p
            for j, t in enumerate(es): out[2 * (a + j) + 1] = t
        text = "\r\n".join(head + out) + "\r\n"
        open(f, "w", encoding="utf-8-sig", newline="").write(text)
    print("merged")

{"split": split, "merge": merge}.get(sys.argv[1], lambda: check(sys.argv[2]))()
