#!/usr/bin/env python3
"""Aplica las actualizaciones oficiales de la 9.a generacion del Generation 9 Pack (sus "Auto-Updates": evoluciones nuevas,
aprendizajes, potencias y PP de movimientos, descripciones...) a nuestros PBS, seccion por seccion y clave por clave, sin
tocar nada mas (lo mismo que su Compiler.update_gen9). items.txt se actualiza en tools/orig (de ahi lo saca tools/pbs.rb).
Uso: python3 tools/pbs_gen9_update.py  (y despues ruby tools/pbs.rb)"""
import re, sys

UPD = "work/gen9/ext/PBS/Gen 9 backup/Auto-Updates/"
HEAD = re.compile(r"^\[(.+)\]\s*$")

def sections(text):                                         # [(cabecera, [lineas])] (la primera, lo de antes de la 1.a seccion)
    out = [(None, [])]
    for line in text.split("\n"):
        m = HEAD.match(line.rstrip("\r"))
        if m: out.append((m.group(1), []))
        out[-1][1].append(line)
    return out

def apply(target, updates, only=None, name=lambda h: h):
    crlf = "\r\n" in open(target, encoding="utf-8", newline="").read()
    secs = sections(open(target, encoding="utf-8").read())
    index = {h: i for i, (h, _) in enumerate(secs) if h}
    missing, changed = [], 0
    for h, lines in sections(updates)[1:]:
        if only and not only(h): continue
        h = name(h)
        if h not in index: missing.append(h); continue
        body = secs[index[h]][1]
        for l in lines[1:]:
            if " = " not in l: continue
            key, val = (x.strip() for x in l.split(" = ", 1))
            for k, old in enumerate(body):
                if old.split(" = ", 1)[0].strip() == key:
                    if val == "nil": del body[k]; changed += 1                     # ("nil": se quita esa clave)
                    elif old.rstrip("\r") != l.rstrip("\r"): body[k] = l.rstrip("\r"); changed += 1
                    break
            else:
                if val == "nil": continue                                           # clave nueva: al final de la seccion (antes de su separador)
                k = len(body)
                while k > 1 and (body[k - 1].strip() == "" or body[k - 1].startswith("#")): k -= 1
                body.insert(k, l.rstrip("\r")); changed += 1
    text = "\n".join("\n".join(l.rstrip("\r") for l in b) for _, b in secs)
    open(target, "w", encoding="utf-8", newline="").write(text.replace("\n", "\r\n") if crlf else text)
    print(f"{target}: {changed} lineas cambiadas" + (f"; sin seccion: {missing}" if missing else ""))

upd = lambda f: open(UPD + f, encoding="utf-8").read()
apply("game/PBS/abilities.txt", upd("abilities.txt"))
apply("game/PBS/moves.txt", upd("moves.txt"))
apply("tools/orig/items.txt", upd("items.txt"))
FORM = re.compile(r"^(.+)_(\d+)$")                           # (las formas vienen como ESPECIE_N: en pokemon_forms son [ESPECIE,N])
apply("game/PBS/pokemon.txt", upd("pokemon.txt"), lambda h: not FORM.match(h))
apply("game/PBS/pokemon_forms.txt", upd("pokemon.txt"), lambda h: bool(FORM.match(h)), lambda h: FORM.sub(r"\1,\2", h))

# evoluciones oficiales nuevas de Pokemon antiguos (Leyendas: Arceus y 9.a generacion) que el pack no trae en sus datos
# (si trae los objetos y los metodos): se anaden a las que ya tenga cada uno
NEW_EVOS = {
    "SCYTHER": "KLEAVOR,Item,BLACKAUGURITE",          # (y sigue evolucionando a Scizor por intercambio con Revestimiento Metalico)
    "URSARING": "URSALUNA,Item,PEATBLOCK",
    "STANTLER": "WYRDEER,LevelUseMoveCount,PSYSHIELDBASH",
    "PRIMEAPE": "ANNIHILAPE,LevelUseMoveCount,RAGEFIST",
    "GIRAFARIG": "FARIGIRAF,HasMove,TWINBEAM",
    "DUNSPARCE": "DUDUNSPARCE,HasMove,HYPERDRILL",
    "BISHARP": "KINGAMBIT,LevelDefeatItsKindWithItem,LEADERSCREST",
    "APPLIN": "DIPPLIN,Item,SYRUPYAPPLE",
}
def add_evos(target):
    crlf = "\r\n" in open(target, encoding="utf-8", newline="").read()
    secs = sections(open(target, encoding="utf-8").read()); n = 0
    for h, body in secs:
        if h not in NEW_EVOS: continue
        new = NEW_EVOS[h]
        for k, l in enumerate(body):
            if l.startswith("Evolutions = "):
                if new.split(",")[0] not in l.split(" = ", 1)[1].split(","): body[k] = l.rstrip("\r") + "," + new; n += 1
                break
        else:
            k = len(body)
            while k > 1 and (body[k - 1].strip() == "" or body[k - 1].startswith("#")): k -= 1
            body.insert(k, "Evolutions = " + new); n += 1
    text = "\n".join("\n".join(l.rstrip("\r") for l in b) for _, b in secs)
    open(target, "w", encoding="utf-8", newline="").write(text.replace("\n", "\r\n") if crlf else text)
    print(f"{target}: {n} evoluciones nuevas")
add_evos("game/PBS/pokemon.txt")

# Cordon Union (Leyendas: Arceus): los que evolucionan por intercambio lo hacen tambien usando el Cordon Union; los que
# necesitan un objeto equipado al intercambiarse, usandolo mientras lo llevan (metodo LinkingCordHoldItem: plugin [MG], objetos.rb)
def add_linking_cord(target):
    crlf = "\r\n" in open(target, encoding="utf-8", newline="").read()
    secs = sections(open(target, encoding="utf-8").read()); n = 0
    for h, body in secs:
        for k, l in enumerate(body):
            if not l.startswith("Evolutions = "): continue
            v = l.rstrip("\r").split(" = ", 1)[1].split(",")
            evos = [v[i:i + 3] for i in range(0, len(v), 3)]
            have = {(e[0], e[1]) for e in evos}
            for sp, method, param in list(evos):
                new = {"Trade": [sp, "Item", "LINKINGCORD"], "TradeSpecies": [sp, "Item", "LINKINGCORD"],
                       "TradeItem": [sp, "LinkingCordHoldItem", param]}.get(method)
                if new and (new[0], new[1]) not in have: evos.append(new); have.add((new[0], new[1])); n += 1
            body[k] = "Evolutions = " + ",".join(",".join(e) for e in evos)
    text = "\n".join("\n".join(l.rstrip("\r") for l in b) for _, b in secs)
    open(target, "w", encoding="utf-8", newline="").write(text.replace("\n", "\r\n") if crlf else text)
    print(f"{target}: {n} evoluciones con el Cordon Union")
add_linking_cord("game/PBS/pokemon.txt")
