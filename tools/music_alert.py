#!/usr/bin/env python3
"""Temas ORIGINALES de sigilo: 'Alerta.mid' (150 bpm) y 'Evasion.mid' (108 bpm) en game/Audio/BGM/."""
import sys; sys.path.insert(0, "tools")
from midi import Track, save, m, TPQ, BAR
E8 = TPQ // 2; S16 = TPQ // 4
# ---------------- ALERTA: mi menor, 8 compases
drums, bass, brass, lead = Track(9, None, 110), Track(1, 38, 110), Track(2, 61, 95), Track(3, 81, 80)
RIFF = [("E", 2), ("E", 2), ("G", 2), ("E", 2), ("A", 2), ("E", 2), ("Bb", 2), ("B", 2)]
CH = [[("E", 4), ("G", 4), ("B", 4)], [("C", 4), ("E", 4), ("G", 4)], [("A", 3), ("C", 4), ("E", 4)], [("B", 3), ("Eb", 4), ("F#", 4)]]
for bar in range(8):
    t0 = bar * BAR
    for k in range(8):
        drums.note(t0 + k * E8, E8 // 2, 42, 70)                         # charles
        nm, o = RIFF[k]; shift = [0, 0, -4, -4, -7, -7, -5, -5][bar]    # el riff sigue la armonia
        bass.note(t0 + k * E8, E8 - 20, m(nm, o) + shift, 100)
    for k in (0, 2): drums.note(t0 + k * TPQ, E8, 36, 110)             # bombo
    for k in (1, 3): drums.note(t0 + k * TPQ, E8, 38, 100)             # caja
    if bar % 2 == 0: drums.note(t0, TPQ, 49, 90)                       # plato
    for nm, o in CH[(bar // 2) % 4]:                                    # golpes de metales
        brass.note(t0, E8, m(nm, o), 100); brass.note(t0 + 3 * E8, E8, m(nm, o), 90); brass.note(t0 + 6 * E8, S16 * 3, m(nm, o), 95)
MOTIF = [(0, "B", 4, 2), (2, "A", 4, 1), (3, "G", 4, 1), (4, "F#", 4, 2), (6, "E", 4, 2)]
for rep in (4, 6):
    for pos, nm, o, ln in MOTIF: lead.note(rep * BAR + pos * E8, ln * E8 - 10, m(nm, o), 90)
save("game/Audio/BGM/Alerta.mid", 150, [drums, bass, brass, lead])
# ---------------- EVASION: tension contenida, 8 compases
strings, pulse, hat = Track(0, 44, 85), Track(1, 38, 95), Track(9, None, 70)
EV = [[("E", 3), ("G", 3), ("B", 3)], [("C", 3), ("E", 3), ("B", 3)], [("A", 2), ("C", 3), ("E", 3)], [("B", 2), ("Eb", 3), ("F#", 3), ("A", 3)]]
ROOT = [("E", 2), ("C", 2), ("A", 1), ("B", 1)]
for bar in range(8):
    t0 = bar * BAR; i = (bar // 2) % 4
    if bar % 2 == 0:
        for nm, o in EV[i]: strings.note(t0, 2 * BAR - 30, m(nm, o), 70)
    for k in range(4): pulse.note(t0 + k * TPQ, TPQ // 2, m(*ROOT[i]), 85 if k == 0 else 60)
    for k in range(8): hat.note(t0 + k * E8, E8 // 2, 42, 45 if k % 2 else 60)
save("game/Audio/BGM/Evasion.mid", 108, [strings, pulse, hat])
print("temas de alerta y evasion generados")
