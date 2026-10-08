#!/usr/bin/env python3
"""Traduce al espanol los textos de datos que aun no tienen traduccion (lo del Generation 9 Pack y lo que cambio con su
actualizacion): nombres, categorias y entradas de la Pokedex, formas, movimientos, habilidades y objetos. Saca los textos
oficiales de PokeAPI (work/pokeapi/*.csv, data/v2/csv del repositorio PokeAPI/pokeapi; idioma 7 = espanol de Espana) y
los que no esten ahi, de tools/trans_pack_extra.tsv (revisados a mano en la web). Anade los pares que faltan al final de
cada game/Text_spanish_core/*.txt y apunta en work/tr_pack_pendientes.txt lo que no encuentre.
Uso: python3 tools/trans_pack.py   (y despues ruby tools/compile_text.rb)"""
import csv, glob, os, re, sys
from collections import defaultdict

D, API, EXTRA = "game/Text_spanish_core", "work/pokeapi", "tools/trans_pack_extra.tsv"
ES, EN = "7", "9"
key = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())                 # SPRIGATITO, PSYSHIELDBASH, LINKINGCORD...
flat = lambda s: re.sub(r"\s+", " ", s.replace("­\n", "").replace("-\n", "-")).strip()   # (los saltos de linea de los juegos)

def rows(name): return csv.DictReader(open(f"{API}/{name}.csv", encoding="utf-8"))

# --- PokeAPI: identificador -> textos en espanol (y por el nombre ingles, por si el identificador no casa) ---
def names(table, idcol, ident_table, extra_cols=("name",)):
    ident = {r["id"]: key(r["identifier"]) for r in rows(ident_table)}
    by_id, by_en = defaultdict(dict), {}
    for r in rows(table):
        if r["local_language_id"] == ES: by_id[r[idcol]].update({c: r[c] for c in extra_cols})
        if r["local_language_id"] == EN: by_en[r["name"]] = r[idcol]
    return {ident[i]: v for i, v in by_id.items() if i in ident}, {en: by_id.get(i, {}) for en, i in by_en.items()}, ident

def flavor(table, idcol, textcol):                                     # el texto mas reciente en espanol de cada uno
    best = {}
    for r in rows(table):
        if r["language_id"] != ES: continue
        vg = int(r.get("version_group_id") or r.get("version_id") or 0)
        if r[idcol] not in best or vg >= best[r[idcol]][0]: best[r[idcol]] = (vg, flat(r[textcol]))
    return {i: t for i, (_, t) in best.items()}

species, species_en, sp_ident = names("pokemon_species_names", "pokemon_species_id", "pokemon_species", ("name", "genus"))
moves, moves_en, mv_ident = names("move_names", "move_id", "moves")
abils, abils_en, ab_ident = names("ability_names", "ability_id", "abilities")
items, items_en, it_ident = names("item_names", "item_id", "items")
dex = {sp_ident[i]: t for i, t in flavor("pokemon_species_flavor_text", "species_id", "flavor_text").items() if i in sp_ident}
mdesc = {mv_ident[i]: t for i, t in flavor("move_flavor_text", "move_id", "flavor_text").items() if i in mv_ident}
adesc = {ab_ident[i]: t for i, t in flavor("ability_flavor_text", "ability_id", "flavor_text").items() if i in ab_ident}
idesc = {it_ident[i]: t for i, t in flavor("item_flavor_text", "item_id", "flavor_text").items() if i in it_ident}
forms = {}                                                              # nombre ingles de la forma -> espanol
fn = defaultdict(dict)
for r in rows("pokemon_form_names"): fn[r["pokemon_form_id"]][r["local_language_id"]] = r["form_name"] or r["pokemon_name"]
for v in fn.values():
    if v.get(EN) and v.get(ES): forms.setdefault(v[EN], v[ES])
extra = {}
if os.path.exists(EXTRA):
    for line in open(EXTRA, encoding="utf-8"):
        if line.strip() and not line.startswith("#"): t, en, es = line.rstrip("\n").split("\t"); extra[(t, en)] = es

# --- lo que hay que traducir: los textos ingleses de los PBS ---
def pbs(pattern, folder="game/PBS"):
    for f in sorted(glob.glob(f"{folder}/{pattern}")):
        sec = {}
        for line in open(f, encoding="utf-8-sig"):
            line = line.rstrip("\r\n")
            if line.startswith("["):
                if sec: yield sec
                sec = {"_id": line.strip("[]")}
            elif " = " in line: k, v = line.split(" = ", 1); sec[k.strip()] = v.strip()
        if sec: yield sec

def plural(es):                                                         # plural del objeto: la primera palabra
    if es.endswith(" Ball"): return es + "s"                           # (Super Balls, Ocaso Balls)
    if es.split(" ")[0].endswith(".") and " " in es:                     # (Revest. Metálico: el plural va en la ultima palabra)
        head, _, last = es.rpartition(" "); return head + " " + plural(last)
    w, _, rest = es.partition(" ")
    tr = str.maketrans("áéíóú", "aeiou")
    if w[-1] in "aeiouáéó": p = w + "s"
    elif w[-1] == "z": p = w[:-1] + "ces"
    elif w[-2:] in ("ón", "ín", "án", "és", "ún") : p = (w[:-2] + w[-2].translate(tr) + w[-1]) + "es"
    elif w[-1] in "sx" and len(w) > 3 and w[-2] not in "aeiou": p = w
    else: p = w + "es"
    return p + ((" " + rest) if rest else "")

_old = {}
for line_en, line_es in zip(*[iter(open(f"{D}/ITEM_NAMES.txt", encoding="utf-8-sig").read().split("\n")[4:])] * 2): _old[line_en.strip()] = line_es.strip()
def spanish_item(en): return _old.get(en) or items_en.get(en, {}).get("name")

# La Base de Sky (Essentials v21.1 en espanol, SkyFangames, CC BY-NC-SA 4.0; work/basesky): sus PBS en espanol, con las
# categorias, las entradas de la Pokedex y las descripciones de la 9.a generacion (las mismas claves que las nuestras)
SKY = {}
for f in ("pokemon", "pokemon_forms", "moves", "items", "abilities"):
    for sec in pbs(f + ".txt", "work/basesky"): SKY[(f, sec["_id"])] = sec
norm = lambda t: re.sub(r"[^a-z0-9]|\b(forma|de|del|raza|variedad)\b", "", re.sub(r"^mega-?", "", t.lower().translate(str.maketrans("áéíóúü", "aeiouu"))))   # ("de Hisui" = "Forma Hisui")
def sky(f, i, field): return SKY.get((f, i), {}).get(field)
ids = lambda f: {l.strip()[1:-1] for l in open(f, encoding="utf-8-sig") if l.startswith("[")}
OURS = ids("game/PBS/items.txt") - ids("tools/orig/items.txt") - ids("game/PBS/items_Gen_9_Pack.txt")
want = defaultdict(dict)                                                # archivo -> {ingles: espanol o None}
def need(t, en, es): want[t].setdefault(en, extra.get((t, en)) or es)
for s in pbs("pokemon*.txt"):
    if "metrics" in s.get("_id", "") or "Name" not in s and "FormName" not in s: pass
    i = key(s["_id"].split(",")[0])
    if "," not in s["_id"]:
        if "Name" in s: need("SPECIES_NAMES", s["Name"], species.get(i, {}).get("name") or species_en.get(s["Name"], {}).get("name"))
        if "Category" in s:
            g = species.get(i, {}).get("genus"); need("SPECIES_CATEGORIES", s["Category"], sky("pokemon", s["_id"], "Category") or (g and re.sub(r"^Pokémon\s+", "", g)))
        if "Pokedex" in s: need("POKEDEX_ENTRIES", s["Pokedex"], sky("pokemon", s["_id"], "Pokedex") or dex.get(i))
    else:
        if "FormName" in s:
            f = s["FormName"]; m = re.match(r"^Mega (.+)$", f)        # (las megas, como las demas del juego: Mega-Charizard X)
            need("SPECIES_FORM_NAMES", f, ("Mega-" + m.group(1)) if m else forms.get(f))
        # (de una forma, solo si en La Base de Sky es la misma forma: su nombre casa con el nuestro)
        fe = extra.get(("SPECIES_FORM_NAMES", s.get("FormName", ""))) or ("Mega-" + s["FormName"][5:] if s.get("FormName", "").startswith("Mega ") else forms.get(s.get("FormName", "")))
        sf = norm(sky("pokemon_forms", s["_id"], "FormName") or ""); same = bool(fe and sf) and (norm(fe) in sf or sf in norm(fe))
        if "Category" in s: need("SPECIES_CATEGORIES", s["Category"], same and sky("pokemon_forms", s["_id"], "Category"))
        if "Pokedex" in s: need("POKEDEX_ENTRIES", s["Pokedex"], same and sky("pokemon_forms", s["_id"], "Pokedex"))
for s in pbs("moves*.txt"):
    i = key(s["_id"])
    need("MOVE_NAMES", s["Name"], moves.get(i, {}).get("name") or moves_en.get(s["Name"], {}).get("name"))
    if "Description" in s: need("MOVE_DESCRIPTIONS", s["Description"], sky("moves", s["_id"], "Description") or mdesc.get(i))
for s in pbs("abilities*.txt"):
    i = key(s["_id"])
    need("ABILITY_NAMES", s["Name"], abils.get(i, {}).get("name") or abils_en.get(s["Name"], {}).get("name"))
    if "Description" in s: need("ABILITY_DESCRIPTIONS", s["Description"], sky("abilities", s["_id"], "Description") or adesc.get(i))
for s in pbs("items*.txt"):
    i = key(s["_id"]); es = items.get(i, {}).get("name") or items_en.get(s["Name"], {}).get("name")
    es = extra.get(("ITEM_NAMES", s["Name"])) or es
    if s["_id"] in OURS: continue                                       # (los objetos de MGS ya van en espanol: tools/pbs.rb)
    hb = re.match(r"^Hyper (.+ Berry)$", s["Name"])                     # Hyper X Berry (Z-A): Baya X D
    if not es and hb: es = (spanish_item(hb.group(1)) or "") + " D" if spanish_item(hb.group(1)) else None
    need("ITEM_NAMES", s["Name"], es)
    if "NamePlural" in s: need("ITEM_NAME_PLURALS", s["NamePlural"], es and plural(es))
    if "Description" in s: need("ITEM_DESCRIPTIONS", s["Description"], sky("items", s["_id"], "Description") or idesc.get(i))

for (t, en), es in extra.items(): need(t, en, es)                     # (y lo demas de la lista revisada: los mensajes del plugin, SCRIPT_TEXTS)

# --- anadir lo que falte a cada archivo ---
pend = []
for t, pairs in sorted(want.items()):
    path = f"{D}/{t}.txt"
    raw = open(path, encoding="utf-8-sig", newline="").read()
    body = raw.split("\r\n")[4:]
    have = set(body[0::2])
    add = []
    for en, es in pairs.items():
        if en in have: continue
        if es: add += [en, es]
        else: pend.append(f"{t}\t{en}")
    if add:
        raw = raw.rstrip("\r\n") + "\r\n" + "\r\n".join(add) + "\r\n"
        open(path, "w", encoding="utf-8-sig", newline="").write(raw)
    print(f"{t}: {len(add) // 2} anadidos")
# --- nombres antiguos o erroneos de la traduccion de base: al nombre oficial actual (PokeAPI). Despues se vuelven a aplicar
# los cambios de MGS (tools/overrides.py: Racion, Cargador...)
CURRENT = {"MOVE_NAMES": moves_en, "ABILITY_NAMES": abils_en, "ITEM_NAMES": items_en}
renamed = {}
for t, cur in CURRENT.items():
    path = f"{D}/{t}.txt"
    raw = open(path, encoding="utf-8-sig", newline="").read().split("\r\n")
    n = 0
    for k in range(4, len(raw) - 1, 2):
        new = cur.get(raw[k], {}).get("name")
        if new and raw[k + 1] != new and not extra.get((t, raw[k])):
            if t == "ITEM_NAMES": renamed[raw[k]] = new
            raw[k + 1] = new; n += 1
    open(path, "w", encoding="utf-8-sig", newline="").write("\r\n".join(raw))
    print(f"{t}: {n} nombres actualizados al oficial")
if renamed:                                                             # (y el plural de los objetos renombrados)
    path = f"{D}/ITEM_NAME_PLURALS.txt"; raw = open(path, encoding="utf-8-sig", newline="").read().split("\r\n")
    plur_of = {s["NamePlural"]: s["Name"] for s in pbs("items*.txt") if "NamePlural" in s}
    for k in range(4, len(raw) - 1, 2):
        if plur_of.get(raw[k]) in renamed: raw[k + 1] = plural(renamed[plur_of[raw[k]]])
    open(path, "w", encoding="utf-8-sig", newline="").write("\r\n".join(raw))

open("work/tr_pack_pendientes.txt", "w", encoding="utf-8").write("\n".join(pend) + "\n")
print(f"pendientes: {len(pend)} (work/tr_pack_pendientes.txt)")
import subprocess; subprocess.run([sys.executable, "tools/overrides.py"], check=True)   # (encima, los nombres de MGS: Racion...)
