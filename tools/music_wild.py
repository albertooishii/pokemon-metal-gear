#!/usr/bin/env python3
"""Tema ORIGINAL de combate contra Pokemon salvaje: 'Combate salvaje.mid' (170 bpm, mi menor).
Energia de combate salvaje de Pokemon B/N (bajo galopante, melodia de onda cuadrada) con caracter de MGS
(caja militar, golpes de metales, el "!" al empezar). Intro de 2 compases y cuerpo de 16 que se repite
(marca de bucle CC111 de RPG Maker al empezar el cuerpo)."""
import sys; sys.path.insert(0, "tools")
from midi import Track, save, m, TPQ, BAR
E8 = TPQ // 2; S16 = TPQ // 4
drums, bass = Track(9, None, 112), Track(1, 38, 112)
lead, harm = Track(2, 80, 92), Track(3, 81, 70)          # onda cuadrada y diente de sierra
brass, pad = Track(4, 61, 96), Track(5, 48, 70)
INTRO = 2

def n(name):                                              # "E5" -> numero MIDI
    return m(name[:-1], int(name[-1]))

# ---------------- intro: el "!" (golpe de metales + caja) y escalada cromatica del bajo
for k, nm in enumerate(["E2", "F2", "F#2", "G2", "Ab2", "A2", "Bb2", "B2"]):
    bass.note(k * E8, E8 - 10, n(nm), 105)
for chord_t in (0, 3 * E8, 6 * E8):
    for nm in ("E4", "G4", "B4", "E5"): brass.note(chord_t, E8, n(nm), 110)
drums.note(0, TPQ, 49, 120); drums.note(0, E8, 36, 120)
for k in range(16): drums.note(BAR + k * S16, S16 // 2, 38, 60 + k * 4)          # redoble que crece
for nm in ("B4", "Eb5", "F#5", "B5"): brass.note(BAR, TPQ * 3, n(nm), 105)          # acorde de dominante
lead.note(BAR + 3 * TPQ, E8, n("B5"), 100); lead.note(BAR + 3 * TPQ + E8, E8, n("Eb6"), 100)

# ---------------- cuerpo (16 compases que se repiten)
HARM = ["Em", "C", "D", "B", "Em", "C", "D", "B", "Am", "Em", "F", "B7", "Em", "C", "Bb", "B"]
CH = {"Em": ["E", "G", "B"], "C": ["C", "E", "G"], "D": ["D", "F#", "A"], "B": ["B", "Eb", "F#"], "Am": ["A", "C", "E"],
      "F": ["F", "A", "C"], "B7": ["B", "Eb", "A"], "Bb": ["Bb", "D", "F"]}
ROOT = {"Em": "E", "C": "C", "D": "D", "B": "B", "Am": "A", "F": "F", "B7": "B", "Bb": "Bb"}
MELODY = [  # (nota, corcheas) por compas; 8 corcheas por compas
    [("E5", 2), ("G5", 1), ("B5", 3), ("A5", 1), ("G5", 1)],
    [("E5", 2), ("C5", 1), ("E5", 1), ("G5", 4)],
    [("F#5", 2), ("A5", 1), ("D6", 3), ("C6", 1), ("B5", 1)],
    [("B5", 6), ("A5", 1), ("F#5", 1)],
    [("E5", 2), ("G5", 1), ("B5", 3), ("E6", 2)],
    [("E6", 1), ("D6", 1), ("C6", 2), ("B5", 2), ("G5", 2)],
    [("A5", 2), ("F#5", 1), ("A5", 1), ("D6", 4)],
    [("Eb6", 4), ("B5", 4)],
    [("C6", 3), ("B5", 1), ("A5", 2), ("E5", 2)],
    [("G5", 3), ("F#5", 1), ("E5", 4)],
    [("F5", 2), ("A5", 2), ("C6", 2), ("F6", 2)],
    [("Eb6", 3), ("C6", 1), ("B5", 4)],
    [("B4", 1), ("E5", 1), ("G5", 1), ("B5", 1), ("E6", 4)],
    [("E6", 2), ("D6", 2), ("C6", 2), ("G5", 2)],
    [("F5", 2), ("Bb5", 2), ("D6", 4)],
    [("Eb6", 2), ("F#6", 2), ("B6", 4)],
]
def below(note, chord):                                    # segunda voz: la nota del acorde justo por debajo (a 3+ semitonos)
    pcs = {N_[c] for c in chord}
    x = note - 3
    while x % 12 not in pcs: x -= 1
    return x
from midi import N as N_
t_loop = INTRO * BAR
drums.ev.append((t_loop, bytes([0xB9, 111, 0])))           # inicio del bucle (CC111)
for bar in range(16):
    t0 = (INTRO + bar) * BAR; h = HARM[bar]; root = ROOT[h]
    # bajo galopante: octavas en corcheas con un salto a la quinta al final
    lo = m(root, 2) if m(root, 2) >= m("E", 2) - 2 else m(root, 3)
    for k in range(8):
        note = lo + (12 if k % 2 else 0)
        if k == 7: note = lo + 7
        bass.note(t0 + k * E8, E8 - 15, note, 108 if k % 2 == 0 else 92)
    # bateria: bombo 1 y 3 (+ anticipo), caja 2 y 4, charles en corcheas, redoble militar al cerrar frase
    for k in range(8): drums.note(t0 + k * E8, E8 // 2, 42, 72 if k % 2 else 88)
    for t in (0, 2 * TPQ, 3 * TPQ + E8): drums.note(t0 + t, E8, 36, 112)
    for t in (TPQ, 3 * TPQ): drums.note(t0 + t, E8, 38, 104)
    if bar % 4 == 0: drums.note(t0, TPQ, 49, 100)
    if bar % 4 == 3:
        for k in range(8): drums.note(t0 + 2 * TPQ + k * S16, S16 // 2, 38, 70 + k * 6)
    # metales: golpes sincopados (1, 2y, 4)
    for t in (0, TPQ + E8, 3 * TPQ):
        for nm in CH[h]: brass.note(t0 + t, E8 - 10, m(nm, 4), 96 if t == 0 else 84)
    # colchon de cuerdas
    for nm in CH[h]: pad.note(t0, BAR - 20, m(nm, 3), 62)
    # melodia (cuadrada) y segunda voz una sexta por debajo (sierra)
    pos = 0
    for nm, ln in MELODY[bar]:
        lead.note(t0 + pos * E8, ln * E8 - 12, n(nm), 100)
        harm.note(t0 + pos * E8, ln * E8 - 12, below(n(nm), CH[h]), 70)
        pos += ln
save("game/Audio/BGM/Combate salvaje.mid", 170, [drums, bass, lead, harm, brass, pad])
print("tema de combate salvaje generado")
