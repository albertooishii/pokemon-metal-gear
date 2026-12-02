#!/usr/bin/env python3
"""Estudio de equilibrio (el autor): con que nivel se llega a cada jefe y a la liga VR jugando la historia en orden, con los Pokemon
que se capturan y el entrenamiento normal. Lee los datos reales del juego (game/PBS: trainers, encounters, pokemon) y simula la
experiencia: la de la 9.a generacion (formula escalada, sin el extra de los entrenadores) con Repartir Experiencia siempre activo (los
que no combaten, la mitad: objetos.rb). El orden del juego, los soldados de cada zona y cuando aparecen salen del inventario de los
mapas (work/tests/inventario_combates.rb); los niveles de los salvajes al llegar a cada zona, de las etapas (salvajes_reparto.py).

Uso: python3 tools/equilibrio.py [--md docs/equilibrio.md] [--entrenador 1.5] [--repartir 1.0]
Modelo: el equipo empieza con el inicial a nivel 5 y captura uno en cada zona nueva con salvajes (al nivel bajo de la zona) hasta 6;
en cada combate pelea el Pokemon de menos nivel (el que se entrena) y los demas se llevan la mitad. Tres jugadores: sigiloso (pocos
soldados y pocos salvajes), normal y completista (todos los soldados y bastantes salvajes)."""
import re, sys, math

PBS = "game/PBS/"

def parse_blocks(path):
    out, cur = {}, None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = re.match(r"^\[([^\]]+)\]", line)
        if m: cur = m.group(1); out[cur] = []; continue
        if cur is not None and line.strip() and not line.startswith("#"): out[cur].append(line)
    return out

# especies: experiencia base y crecimiento
SPECIES = {}
for f in ("pokemon.txt", "pokemon_base_Gen_9_Pack.txt"):
    try: blocks = parse_blocks(PBS + f)
    except FileNotFoundError: continue
    for k, lines in blocks.items():
        d = dict(l.split(" = ", 1) for l in lines if " = " in l)
        if "BaseExp" in d: SPECIES.setdefault(k.split(",")[0], (int(d["BaseExp"]), d.get("GrowthRate", "Medium")))

GROWTH = {"Fast": lambda n: 4 * n ** 3 // 5, "Medium": lambda n: n ** 3, "Parabolic": lambda n: max(0, 6 * n ** 3 // 5 - 15 * n * n + 100 * n - 140),
          "Slow": lambda n: 5 * n ** 3 // 4}
def level_of(exp, growth):
    f = GROWTH.get(growth, GROWTH["Medium"]); n = 1
    while n < 100 and f(n + 1) <= exp: n += 1
    return n

# entrenadores: sus Pokemon [(especie, nivel)]
TRAINERS = {}
for k, lines in parse_blocks(PBS + "trainers.txt").items():
    TRAINERS[k] = [(m.group(1), int(m.group(2))) for l in lines if (m := re.match(r"^Pokemon = ([A-Z0-9_]+),(\d+)", l))]
def team(key):
    for k in (key, key + ",0"):
        if k in TRAINERS: return TRAINERS[k]
    raise KeyError(key)

# salvajes: la tabla de cada mapa en una etapa (la mas alta que ya tenga), con su peso
ENC = parse_blocks(PBS + "encounters.txt")
def wild_table(map_id, stage):
    best = None
    for k in ENC:
        m = re.match(r"^0*(\d+)(?:,(\d+))?", k)
        if m and int(m.group(1)) == map_id and int(m.group(2) or 0) <= stage and (best is None or int(m.group(2) or 0) > best[0]):
            best = (int(m.group(2) or 0), k)
    if not best: return []
    out = []
    for l in ENC[best[1]]:
        m = re.match(r"^\s+(\d+),([A-Z0-9_]+),(\d+)(?:,(\d+))?", l)
        if m: out.append((int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4) or m.group(3))))
    return out

def exp_gain(species, foe_lv, my_lv, trainer=False):                  # (9.a generacion: escalada; TRAINER_X, el extra por ser de entrenador)
    b = SPECIES.get(species, (60, ""))[0]
    g = math.floor((b * foe_lv / 5) * ((2 * foe_lv + 10) / (foe_lv + my_lv + 10)) ** 2.5) + 1
    return math.floor(g * TRAINER_X) if trainer else g
TRAINER_X, SHARE = 1.5, 0.5                                            # (el juego: x1,5 por ser de entrenador, objetos.rb; los que no combaten, la mitad)

# el juego en orden: (zona, mapa de salvajes o None, etapa, soldados [(entrenador, opcional?)], jefe (nombre, nivel maximo, clave o None))
S = lambda n, opt=False: ("GENOMESOLDIER," + n, opt)
ROUTE = [
    ("Muelle", 76, 0, [S("Alfa"), S("Bravo"), S("Charlie")], None),
    ("Helipuerto y conductos", 77, 0, [S("Delta"), S("Eco"), S("Foxtrot"), S("Golf"), S("Hotel"), S("India"), S("Juliet")], None),
    ("Conductos", 83, 0, [], None),
    ("Hangar de tanques", None, 0, [S("Kilo"), S("Lima"), S("Mike")], None),
    ("Sótano B1", 87, 0, [S("Papa"), S("Quebec"), S("Tango")], None),
    ("Armería (B2)", 89, 0, [S("Uniform"), S("Romeo"), S("Sierra"), S("Kappa", True), S("Lambda", True), S("Sigma", True)], None),
    ("Armería Sur", None, 0, [], ("Ocelot", "OCELOT,Ocelot")),
    ("Cañón", 91, 1, [], None),
    ("Almacén 1F", None, 1, [S("Victor"), S("Whiskey"), S("Yankee")], None),
    ("Almacén B1", None, 2, [S("Oscar"), S("Xray")], None),
    ("Laboratorio de Otacon", None, 2, [], ("Ninja", "NINJA,Ninja")),
    ("Sala del Comandante", None, 3, [("MERYLMANTIS,controlada", False)], ("Psycho Mantis", "PSYCHOMANTIS,Mantis")),
    ("Cueva", 98, 4, [], ("Lycanroc dominante", None, 27)),
    ("Pasillo subterráneo", None, 5, [S("Gamma"), S("Zeta", True)], None),
    ("Armería, vuelta (rayos)", None, 5, [S("Zulu", True), S("November", True), S("Omega", True)], None),
    ("Torre A", None, 5, [S("Rho"), S("Chi"), S("Theta"), S("Beta"), S("Iota"), S("Mu"), S("Nu"), S("Epsilon"), S("Xi"), S("Pi"), S("Tau"),
                         S("Phi"), S("Upsilon")], None),
    ("Torre B", 106, 5, [], ("Hind D (3 contra 1)", None, 34)),
    ("Torre B, tras el Hind", 108, 6, [S("Alfa 2"), S("Charlie 2"), S("Bravo 2"), S("Delta 2")], None),
    ("Campo nevado", 110, 6, [], ("Sniper Wolf", "SNIPERWOLF,Wolf")),
    ("Alto horno", 115, 7, [S("Eta"), S("Ómicron")], None),
    ("Montacargas", 118, 7, [S("Eco 2"), S("Golf 2"), S("Foxtrot 2"), S("Hotel 2")], ("Vulcan Raven", "RAVEN,Raven")),
    ("Pasaje subterráneo", 124, 8, [], None),
    ("Base de REX", 126, 8, [S("India 2"), S("Juliett 2"), S("Kilo 2"), S("Lima 2"), S("Mike 2"), S("Oscar 2"), S("Papa 2")],
     ("Metal Gear REX (3 contra 1)", None, 46)),
    ("Hangar de REX", None, 9, [], ("Liquid", "LIQUID,Snake")),
]
VR_ORDER = ["VERDE", "ECO", "KRIS", "AZUL", "LANCE", "BRUNO", "AURA", "MAXIMO", "PLUBIO", "CINTIA", "HILBERT", "HILDA", "N,",
            "MIRTO", "IRIS", "NATE", "ROSA", "GIOVANNI", "OAK", "ROJO"]
PLAYERS = {"sigiloso": (0.3, 2), "normal": (0.7, 6), "completista": (1.0, 12)}   # (parte de los soldados obligatorios; salvajes por zona)

WILD_ROWS = []
def simulate(share, wilds):
    WILD_ROWS.clear()
    mons = [["inicial", "Parabolic", GROWTH["Parabolic"](5)]]          # [nombre, crecimiento, experiencia]
    rows, caught = [], set()
    lv = lambda m: level_of(m[2], m[1])
    def fight(foes, trainer=False):
        for sp, l in foes:
            fighter = min(mons, key=lv)                                 # (el que se entrena)
            for m in mons:
                g = exp_gain(sp, l, lv(m), trainer)
                m[2] += g if m is fighter else int(g * SHARE)
    for zone, wmap, stage, soldiers, boss in ROUTE:
        if wmap:                                                        # (los salvajes de la zona, frente al equipo al llegar)
            tab = wild_table(wmap, stage); levels = sorted(lv(m) for m in mons)
            sold = [l for s, _ in soldiers for _, l in (TRAINERS.get(s) or TRAINERS.get(s + ",0") or [])]
            WILD_ROWS.append((zone, min(t[2] for t in tab), max(t[3] for t in tab), round(sum(levels) / len(levels), 1),
                              f"{min(sold)}-{max(sold)}" if sold else "—"))
        if wmap and len(mons) < 6 and wmap not in caught:               # (una captura por zona nueva)
            tab = wild_table(wmap, stage)
            if tab:
                w, sp, lo, hi = max(tab); mons.append([sp, SPECIES.get(sp, (0, "Medium"))[1], GROWTH.get(SPECIES.get(sp, (0, "Medium"))[1], GROWTH["Medium"])(lo)])
                caught.add(wmap)
        if wmap:
            tab = wild_table(wmap, stage); tot = sum(t[0] for t in tab)
            for i in range(wilds):                                        # (salvajes de la zona, en proporcion a su peso)
                acc, pick = 0, tab[0]
                for t in tab:
                    acc += t[0]
                    if acc * wilds >= (i + 0.5) * tot: pick = t; break
                fight([(pick[1], (pick[2] + pick[3]) // 2)])
        mand = [s for s in soldiers if not s[1]]
        for k, (s, _) in enumerate(mand):
            if k < round(len(mand) * share):
                try: fight(team(s), True)
                except KeyError: pass
        if share >= 1.0:
            for s, opt in soldiers:
                if opt:
                    try: fight(team(s), True)
                    except KeyError: pass
        if boss:
            name, key = boss[0], boss[1]
            foes = team(key) if key else [("X", boss[2])]
            levels = sorted(lv(m) for m in mons)
            rows.append((zone, name, max(l for _, l in foes), round(sum(levels) / len(levels), 1), levels[-1], levels[0], len(mons)))
            if key: fight(foes, True)
            else: fight([("RAYQUAZA", boss[2])] * 3)                     # (las maquinas: mucha experiencia)
    # el posjuego: salvajes del posjuego (50-60) en las zonas de antes; la isla Akun; y la liga VR
    for _ in range(wilds * 4): fight([("LAPRAS", 55)])
    island = [("Costa", [1, 2, 13, 14]), ("Bosque", [3, 4, 5, 15, 16]), ("Túneles de lava", [6, 7, 17, 18]), ("Laderas", [8, 9, 10, 11, 12, 19, 20])]
    for zone, ns in island:
        for _ in range(wilds): fight([("LAPRAS", 56)])
        for k, n in enumerate(ns):
            if k < round(len(ns) * max(share, 0.5)): fight(team(f"UNIDAD,Sierra {n}"), True)
    levels = sorted(lv(m) for m in mons)
    rows.append(("Cráter (isla Akun)", "General Hardwick", 67, round(sum(levels) / len(levels), 1), levels[-1], levels[0], len(mons)))
    fight(team("JEFEUNIDAD,Hardwick"), True)
    for f in range(20):                                                 # (la torre VR: 4 ligas de 5; se juega entera)
        key = next(k for k in TRAINERS if k.startswith("VR_") and k.count(",") == 1 and VR_ORDER[f] in k)
        foes = team(key)
        if f % 5 == 0 or f % 5 == 4:
            levels = sorted(lv(m) for m in mons)
            rows.append((f"Liga VR {f // 5 + 1}", ("campeón: " if f % 5 == 4 else "1.º: ") + key.split(",")[1], max(l for _, l in foes),
                         round(sum(levels) / len(levels), 1), levels[-1], levels[0], len(mons)))
        fight(foes, True)
    return rows, sorted(lv(m) for m in mons)

def main():
    global TRAINER_X, SHARE
    md = "--md" in sys.argv
    if "--entrenador" in sys.argv: TRAINER_X = float(sys.argv[sys.argv.index("--entrenador") + 1])   # (p. ej. 1.5: el extra de las gen. 1-6)
    if "--repartir" in sys.argv: SHARE = float(sys.argv[sys.argv.index("--repartir") + 1])           # (p. ej. 1.0: todos, la entera)
    out = []
    p = lambda s="": out.append(s)
    p("# Estudio de equilibrio (tools/equilibrio.py)\n")
    p("Nivel del equipo al llegar a cada jefe, jugando la historia en orden. El inicial empieza a nivel 5 y se captura un Pokémon en "
      "cada zona nueva con salvajes. En cada combate pelea el de menos nivel y los demás reciben la mitad (Repartir Experiencia). "
      "**Sigiloso**: el 30 % de los soldados y 2 salvajes por zona; **normal**: el 70 % y 6; **completista**: todos (también los de "
      "los rayos y opcionales) y 12.\n")
    finals = {}
    for pname, (share, wilds) in PLAYERS.items():
        rows, final = simulate(share, wilds); finals[pname] = final
        p(f"## Jugador {pname}\n")
        p("| Zona | Jefe | Nivel máx. del jefe | Media del equipo | Mejor | Peor | Pokémon |")
        p("|---|---|---|---|---|---|---|")
        for z, n, bl, avg, best, worst, cnt in rows:
            p(f"| {z} | {n} | {bl} | {avg} | {best} | {worst} | {cnt} |")
        p(f"\nAl acabar la historia: equipo a niveles {final}.\n")
        if pname == "normal":
            p("### Salvajes de cada zona, frente al equipo al llegar (jugador normal)\n")
            p("| Zona | Salvajes | Media del equipo | Diferencia (salvaje más alto) | Soldados de la zona |")
            p("|---|---|---|---|---|")
            for z, lo, hi, avg, sold in WILD_ROWS: p(f"| {z} | {lo}-{hi} | {avg} | {hi - avg:+.0f} | {sold} |")
            p()
    print("\n".join(out))
    if md: open(sys.argv[sys.argv.index("--md") + 1], "w", encoding="utf-8").write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
