#!/usr/bin/env python3
"""El reparto de los Pokemon de la Pokedex de Shadow Moses (tools/pokedex.txt: el autor, 30-nov-2026; sin legendarios ni singulares) entre
las zonas de salvajes (el autor): las
familias que no salen ya en ningun encuentro se asignan por tipo a la zona que les pega en Shadow Moses; durante la historia, cada jefe
anade 2 o 3 de ellas (en su forma basica, al nivel de la zona) a cada zona ya visitada; en el posjuego, todas, evolucionadas, a nivel 50-56.
Las que no pegan con Shadow Moses (planta, bicho, hada o dragon sin otro tipo que encaje), al bosque de la isla Akun (posjuego).
Lee los PBS de game/PBS (especies, evoluciones, tipos y Flags) y las tablas de siempre (MG_STAGES de tools/pbs.rb, en encounters.txt).
Salida: tools/salvajes_reparto.json (lo lee tools/pbs.rb) y docs/salvajes.md (el reparto, para revisarlo).
Uso: python3 tools/salvajes_reparto.py [--de-nuevo] (despues de ruby tools/pbs.rb, que escribe encounters.txt; --de-nuevo: sin lo que se
repartio la vez anterior, con encounters.txt escrito sin el: echo '{"waiting": []}' > tools/salvajes_reparto.json; ruby tools/pbs.rb)"""
import sys
import re, json, random, collections

PBS = "game/PBS"
BAD = {"Legendary", "Mythical", "MGNoDex", "UltraBeast", "Paradox"}
FIT = {"ICE", "ROCK", "GROUND", "STEEL", "ELECTRIC", "POISON", "FIRE", "DARK", "GHOST", "FIGHTING", "NORMAL", "PSYCHIC", "WATER", "FLYING"}
NOFIT = {"GRASS", "BUG", "FAIRY", "DRAGON"}
# por tipo, las zonas que le pegan (mapas; 108 y 118 llevan tambien la tabla de 109 y 120)
ZONES_BY_TYPE = {
    "ICE": [77, 91, 110], "ROCK": [98, 91, 89], "GROUND": [98, 91, 89], "STEEL": [89, 126, 106], "ELECTRIC": [106, 89],
    "POISON": [124, 126, 82, 83], "FIRE": [115], "GHOST": [108, 98], "DARK": [108, 98], "FLYING": [118, 76, 77],
    "WATER": [76, 83, 124], "FIGHTING": [89, 106], "PSYCHIC": [123], "NORMAL": [82, 87, 83, 89],
}
NAMES = {76: "Muelle", 77: "Helipuerto", 82: "Conducto alto", 83: "Conducto inundado", 87: "Conducto del B1", 89: "B2 Sur", 91: "Cañón",
         98: "Cueva", 106: "Torre B, escaleras", 108: "Torre B, planta baja y pasillo", 110: "Campo nevado", 115: "Alto horno",
         118: "Montacargas", 123: "Laboratorio secreto", 124: "Pasaje subterráneo", 126: "Base de REX"}
ARRIVAL = {76: 0, 77: 0, 82: 0, 83: 0, 87: 0, 89: 0, 91: 1, 98: 4, 106: 6, 108: 6, 110: 6, 115: 7, 118: 7, 123: 8, 124: 8, 126: 8}
LEVELS = {76: (2, 3), 77: (5, 6), 82: (6, 8), 83: (6, 8), 87: (8, 9), 89: (13, 16), 91: (14, 16), 98: (22, 25), 106: (29, 31),
          108: (31, 33), 110: (33, 35), 115: (35, 37), 118: (36, 38), 123: (38, 41), 124: (39, 41), 126: (40, 42)}
STARTERS = {"BULBASAUR", "CHARMANDER", "SQUIRTLE", "CHIKORITA", "CYNDAQUIL", "TOTODILE", "TREECKO", "TORCHIC", "MUDKIP", "TURTWIG", "CHIMCHAR",
            "PIPLUP", "SNIVY", "TEPIG", "OSHAWOTT", "CHESPIN", "FENNEKIN", "FROAKIE", "ROWLET", "LITTEN", "POPPLIO", "GROOKEY", "SCORBUNNY",
            "SOBBLE", "SPRIGATITO", "FUECOCO", "QUAXLY"}                     # (los iniciales: solo en el posjuego)
BOSSES = ["Ocelot", "el tanque", "el Ninja", "Mantis", "Wolf (Pasillo)", "el Hind", "Wolf (campo nevado)", "Raven", "Liquid"]

def species():
    sp = {}
    for f in ("pokemon.txt", "pokemon_base_Gen_9_Pack.txt", "pokemon_mg.txt"):
        cur = None
        for line in open(f"{PBS}/{f}", encoding="utf-8-sig"):
            m = re.match(r"^\[([A-Za-z0-9_]+)\]", line)
            if m: cur = m.group(1); sp.setdefault(cur, {"evo": [], "flags": set(), "types": [], "name": cur}); continue
            if not cur: continue
            k, _, v = line.partition("="); k, v = k.strip(), v.strip()
            if k == "Evolutions": sp[cur]["evo"] = v.split(",")[0::3]
            elif k == "Flags": sp[cur]["flags"] |= set(v.split(","))
            elif k == "Types": sp[cur]["types"] = v.split(",")
            elif k == "Name": sp[cur]["name"] = v
            elif k == "BaseStats": sp[cur]["bst"] = sum(int(x) for x in v.split(","))
    return sp

def main():
    sp = species()
    parent = {}
    for s, d in sp.items():
        for t in d["evo"]: parent.setdefault(t, s)
    def root(s):
        while s in parent: s = parent[s]
        return s
    def final(s):                                                       # (la ultima de su linea principal)
        while sp.get(s, {}).get("evo"): s = sp[s]["evo"][0]
        return s
    fam = collections.defaultdict(list)
    for s in sp: fam[root(s)].append(s)
    enc = set()                                                         # (solo los mapas de Shadow Moses: los de ejemplo de Essentials, del
    for blk in re.split(r"^\[", open(f"{PBS}/encounters.txt", encoding="utf-8-sig").read(), flags=re.M)[1:]:   #  2 al 75, no se visitan)
        if int(blk[:3]) >= 76: enc |= set(re.findall(r"^\s+\d+,([A-Za-z0-9_]+),", blk, re.M))
    try:                                                                # (lo que repartio la vez anterior ya esta en encounters.txt: no cuenta;
        prev = json.load(open("tools/salvajes_reparto.json"))          #  se queda como estaba y solo se reparten las familias nuevas)
    except FileNotFoundError:
        prev = {"waiting": []}
    if "--de-nuevo" in sys.argv: prev = {"waiting": []}
    dex = {l.strip() for l in open("tools/pokedex.txt", encoding="utf-8") if l.strip() and not l.startswith("#")}   # (solo los de la Pokedex)
    zs = [z for k, z in prev.items() if k != "waiting"]
    mine = {x[1] for z in zs for l in z["adds"].values() for x in l} | {x[1] for z in zs for x in z["post"]} | {x[1] for x in prev["waiting"]}
    old = {root(x) for x in mine}
    enc -= {m for r in old for m in fam[r]}
    todo = sorted(r for r, m in fam.items() if not any(sp[x]["flags"] & BAD for x in m) and not (set(m) & enc) and r in dex)
    pools = collections.defaultdict(list); wait = []
    for k, z in prev.items():
        if k != "waiting": pools[int(k)] = sorted({root(x[1]) for x in z["post"]})
    FOSSIL = {"OMANYTE", "KABUTO", "AERODACTYL"}                       # (no son salvajes: tools/pbs.rb, FOSSIL_LINES)
    surf = []                                                           # (las de agua que no salian: al surf de la isla Akun (el autor),
    for r in todo:                                                      #  MG_WATER de tools/pbs.rb; las nuevas, aun sin zona)
        if r in old or r in FOSSIL: continue                            # (los fosiles se reviven en la maquina de Otacon: tools/fosiles.rb)
        types = sp[final(r)]["types"] or sp[r]["types"]
        if "WATER" in sp[r]["types"]: surf.append(r); continue             # (por la forma basica: Eevee y Bidoof, a tierra)
        fits = [t for t in types if t in FIT]
        if not fits or (types[0] in NOFIT and not any(t in FIT - {"NORMAL", "FLYING", "WATER", "PSYCHIC"} for t in types)):
            wait.append(r); continue
        cands = [z for t in fits for z in ZONES_BY_TYPE[t]]
        z = min(dict.fromkeys(cands), key=lambda z: (len(pools[z]), cands.index(z)))   # (la que menos tenga, por orden de su tipo)
        pools[z].append(r)
    # durante la historia, solo familias que evolucionan (en su forma basica), sin iniciales: lo de una sola etapa y los iniciales, al
    # posjuego (Pokemon acordes al momento: nada fuerte a nivel bajo); las muy fuertes (la ultima, 600 o mas), raras en las dos
    strong = lambda r: sp.get(final(r), {}).get("bst", 0) >= 600
    weight = lambda r: 4 if strong(r) else 10
    story_ok = lambda r: bool(sp[r]["evo"]) and r not in STARTERS
    rnd = random.Random(1998); out = {}; doc = []
    for z in sorted(NAMES):
        lo, hi = LEVELS[z]; d = prev.get(str(z), {"adds": {}, "post": []})
        adds = {int(st): l for st, l in d["adds"].items()}; post = list(d["post"])
        new = [r for r in pools[z] if r not in old]
        pool = [r for r in new if story_ok(r)]; rnd.shuffle(pool)
        for r in pool:                                                  # (las nuevas, en la etapa que menos tenga, desde que se llega)
            st = min(range(ARRIVAL[z] + 1, 10), key=lambda st: (len(adds.get(st, [])), st))
            adds.setdefault(st, []).append([weight(r), r, lo, hi])
        post += [[weight(r), final(r)] for r in new]
        adds = dict(sorted(adds.items()))
        out[z] = {"adds": adds, "post": post}
        doc.append(f"## {NAMES[z]} (mapa {z}{', y 109' if z == 108 else ', y 120' if z == 118 else ''}; nivel {lo}-{hi})\n")
        for st, l in adds.items():
            doc.append(f"- Tras {BOSSES[st - 1]}: " + ", ".join(sp[r]["name"] for _, r, _, _ in l))
        doc.append(f"- Posjuego (nv. 50-56), ademas de las de siempre: " + (", ".join(sp[f]["name"] for _, f in post) or "ninguna nueva") + "\n")
    out["waiting"] = prev["waiting"] + [[weight(r), final(r)] for r in wait]                 # (las que esperaban zonas nuevas: el bosque de la isla Akun, pbs.rb)
    json.dump(out, open("tools/salvajes_reparto.json", "w"), indent=1)
    head = (f"# Salvajes: el reparto de la Pokédex de Shadow Moses\n\nGenerado por `tools/salvajes_reparto.py` (no editar a mano). {len(todo)} familias que no "
            f"salían en ningún encuentro (sin legendarios, singulares, ultraentes ni paradojas): {len(todo) - len(out['waiting']) - len(surf)} repartidas por tipo en las "
            f"zonas de Shadow Moses, {len(out['waiting'])} en el bosque de la isla Akun (posjuego) y {len(surf)} de agua esperando al surf de la isla. "
            f"Durante la historia, cada jefe añade 2 o más "
            f"(en su forma básica, al nivel de la zona; solo familias que evolucionan y sin iniciales) a cada zona ya visitada; en el posjuego, todas, evolucionadas, a nivel 50-56 (las muy fuertes, las que acaban en 600 o más, raras). Las de "
            f"siempre (las de cada zona antes de esto) siguen igual (`MG_STAGES` de `tools/pbs.rb`).\n\n")
    tail = "\n## El bosque de la isla Akun (posjuego, mapa 138; nivel 50-56): las que no pegan con Shadow Moses\n\n" + ", ".join(sp[f]["name"] for _, f in out["waiting"]) + "\n"
    if surf: tail += "\n## Para el surf de la isla Akun (por hacer): las de agua que no salían\n\n" + ", ".join(sp[r]["name"] for r in surf) + "\n"
    open("docs/salvajes.md", "w").write(head + "\n".join(doc) + tail)
    if surf: print("para el surf (sin zona aun): " + ", ".join(sp[r]["name"] for r in surf))
    print(f"{len(todo)} familias: {len(todo) - len(out['waiting']) - len(surf)} en zonas, {len(out['waiting'])} en el bosque, {len(surf)} al surf; por zona: " +
          ", ".join(f"{NAMES[z]} {len(pools[z])}" for z in sorted(NAMES)))

if __name__ == "__main__":
    main()
