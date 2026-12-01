#!/usr/bin/env python3
"""Sobreescrituras Metal Gear sobre la traduccion. Uso: python3 tools/overrides.py (tras trans.py merge)."""
D = "game/Text_spanish_core"
# clave inglesa -> (nombre, plural, descripcion)
ITEMS = {
 "Potion":       ("Ración", "Raciones", "Pienso de campaña del ejército, con bayas prensadas. Restaura 20 PS a un Pokémon."),
 "Super Potion": ("Ración Doble", "Raciones Dobles", "Doble ración de pienso de campaña con bayas prensadas. Restaura 60 PS a un Pokémon."),
 "Hyper Potion": ("Ración Militar", "Raciones Militares", "La ración completa que reparten a los Pokémon de la tropa. Restaura 120 PS a un Pokémon."),
 "Max Potion":   ("Ración Completa", "Raciones Completas", "Un festín de bayas y pienso que solo prueban los Pokémon de los oficiales. Restaura todos los PS de un Pokémon."),
 "Full Restore": ("Restaurar Todo", "Restaurar Todo", "Un medicamento que restaura todos los PS y cura cualquier problema de estado de un Pokémon."),
 # curativos de estado y de PP: su nombre oficial (solo las raciones se renombran); van aqui para deshacer los nombres de antes
 "Full Heal":    ("Cura Total", "Curas Totales", "Un medicamento en spray. Cura todos los problemas de estado de un Pokémon."),
 "Awakening":    ("Despertar", "Despertares", "Un medicamento en spray. Despierta a un Pokémon del sueño."),
 "Burn Heal":    ("Antiquemar", "Antiquemar", "Un medicamento en spray. Cura a un Pokémon que sufre una quemadura."),
 "Paralyze Heal":("Antiparalizador", "Antiparalizadores", "Un medicamento en spray. Cura la parálisis de un Pokémon."),
 "Ice Heal":     ("Antihielo", "Antihielos", "Un medicamento en spray. Descongela a un Pokémon que se ha quedado congelado."),
 "Ether":        ("Éter", "Éteres", "Restaura hasta 10 PP de un movimiento de un Pokémon."),
 "Max Ether":    ("Éter Máximo", "Éteres Máximos", "Restaura todos los PP de un movimiento de un Pokémon."),
 "Elixir":       ("Elixir", "Elixires", "Restaura 10 PP de todos los movimientos de un Pokémon."),
 "Max Elixir":   ("Elixir Máximo", "Elixires Máximos", "Restaura todos los PP de todos los movimientos de un Pokémon."),
 "Repel":        ("Repelente", "Repelentes", "Evita que aparezcan Pokémon salvajes débiles durante 100 pasos."),
 "Super Repel":  ("Superrepelente", "Superrepelentes", "Evita que aparezcan Pokémon salvajes débiles durante 200 pasos."),
 "Max Repel":    ("Máximo Repelente", "Máximos Repelentes", "Evita que aparezcan Pokémon salvajes débiles durante 250 pasos."),
 "Bicycle":      ("Moto", "Motos", "Una moto plegable, mucho más rápida que ir corriendo."),
 "Escape Rope":  ("Cuerda Huida", "Cuerdas Huida", "Una cuerda larga y resistente. Permite salir al instante de una cueva o un lugar cerrado."),
}
# descripcion inglesa (clave) -> se busca en PBS/items.txt
import re
pbs = open("game/PBS/items.txt", encoding="utf-8-sig").read()
NAME2DESC = {}
for blk in re.split(r"\r?\n(?=\[)", pbs):
    n, d = re.search(r"Name = (.*)", blk), re.search(r"Description = (.*)", blk)
    if n and d: NAME2DESC[n.group(1).strip()] = d.group(1).strip()

def load(name):
    raw = open(f"{D}/{name}.txt", encoding="utf-8-sig", newline="").read().split("\r\n")
    return raw[:4], raw[4:-1]
def save(name, head, body):
    open(f"{D}/{name}.txt", "w", encoding="utf-8-sig", newline="").write("\r\n".join(head + body) + "\r\n")

h, names = load("ITEM_NAMES"); hp, plur = load("ITEM_NAME_PLURALS"); hd, desc = load("ITEM_DESCRIPTIONS")
for i in range(0, len(names), 2):
    o = ITEMS.get(names[i])
    if o: names[i + 1] = o[0]; plur[i + 1] = o[1]
didx = {desc[i]: i for i in range(0, len(desc), 2)}
for k, o in ITEMS.items():
    j = didx.get(NAME2DESC.get(k))
    if j is not None: desc[j + 1] = o[2]
    else: print("sin descripcion:", k)
save("ITEM_NAMES", h, names); save("ITEM_NAME_PLURALS", hp, plur); save("ITEM_DESCRIPTIONS", hd, desc)
print("overrides aplicados")

# Textos de los plugins (work/tr/PLUGINS.*.en/.es) anadidos al final de SCRIPT_TEXTS si no estan ya
import glob as _g
h, st = load("SCRIPT_TEXTS"); have = set(st[0::2])
for en_f in sorted(_g.glob("work/tr/PLUGINS.*.en")):
    en = open(en_f, encoding="utf-8").read().split("\n")[:-1]; es = open(en_f[:-2] + "es", encoding="utf-8").read().split("\n")[:len(en)]
    esc = lambda t: t.replace("[", "<<[>>").replace("]", "<<]>>") if t[:1] in "[]" else t
    for a, b in zip(en, es):
        a, b = esc(a), esc(b)
        if a not in have: st += [a, b]; have.add(a)
save("SCRIPT_TEXTS", h, st)
print("textos de plugins anadidos")

# Correccion del extractor de Essentials: "\\n" literal del codigo se guardo como "\" + salto real ("\<<n>>").
def fix_lit_n(t):
    if "\\<<n>>" not in t: return t
    t = t.replace("\\<<n>>", "\\n")
    if not any(m in t for m in ("<<n>>", "<<r>>", "<<t>>", "<<1>>")) and not t.startswith(("<<[>>", "<<]>>")):
        t = t.replace("<<[>>", "[").replace("<<]>>", "]")
    return t
h, st = load("SCRIPT_TEXTS"); st = [fix_lit_n(t) for t in st]; save("SCRIPT_TEXTS", h, st)
print("saltos literales corregidos")

# Textos de Essentials que cambian en este juego (inglés -> español)
SCRIPT = {"Badges:": "Jefes:", "Badges": "Jefes"}                        # (las pantallas de continuar y de guardar: los jefes vencidos, ficha.rb; no hay medallas)
h, st = load("SCRIPT_TEXTS")
for i in range(0, len(st), 2):
    if st[i] in SCRIPT: st[i + 1] = SCRIPT[st[i]]
save("SCRIPT_TEXTS", h, st)
print("textos de Essentials cambiados")
