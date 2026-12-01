#!/usr/bin/env python3
"""Puntos de bucle de la musica (game/Audio/BGM). mkxp-z los respeta de serie: en un MIDI, un evento CC#111 marca donde
vuelve la cancion al acabar (sin el, vuelve al principio y se repite la intro); en un OGG, las etiquetas LOOPSTART y
LOOPLENGTH (en muestras). Esta herramienta los pone o los lista; los puntos, de oido, en segundos o en compases.
  python3 tools/midi_loops.py list                          # el bucle de cada cancion
  python3 tools/midi_loops.py set "Combate jefe" 12.5       # el bucle empieza en el segundo 12.5
  python3 tools/midi_loops.py set "Combate jefe" 6b         # ... o en el compas 6 (empezando en el 0, de 4/4)
  python3 tools/midi_loops.py set "Entrenador" 20.08652 83.05169   # (un OGG: el bucle, desde ese segundo y de esa duracion, si no llega al final)
  python3 tools/midi_loops.py clear "Combate jefe"
  python3 tools/midi_loops.py cut "Combate Genoma" 236b     # quita todo desde el compas 236 (p. ej. un remate final que no encaja
                                                            # con el bucle): la cancion acaba (y vuelve al bucle) ahi
Necesita mido (venv de ~/mkxp-build) y, para los OGG, ffmpeg. Los MIDI con marcas de otros formatos (CC#116, texto
"loopStart") se convierten con: python3 tools/midi_loops.py convert"""
import glob, os, re, subprocess, sys
import mido
BGM = "game/Audio/BGM/"
CC_LOOP = 111

def find(name):
    for ext in (".mid", ".ogg"):
        if os.path.exists(BGM + name + ext): return BGM + name + ext
    if os.path.exists(name): return name
    sys.exit(f"no existe {name}")

def tempo_map(m):
    tm = []
    for tr in m.tracks:
        k = 0
        for msg in tr:
            k += msg.time
            if msg.type == "set_tempo": tm.append((k, msg.tempo))
    return sorted(tm) or [(0, 500000)]

def sec_to_tick(m, sec):
    tm, t, pt, pc = tempo_map(m), 0.0, 0, 500000
    for tk, tc in [(0, 500000)] + tm:
        dt = (tk - pt) * pc / 1e6 / m.ticks_per_beat
        if t + dt >= sec: break
        t += dt; pt, pc = tk, tc
    return round(pt + (sec - t) * 1e6 / pc * m.ticks_per_beat)

def bar_to_tick(m, bar):
    num, den = 4, 4
    for tr in m.tracks:
        for msg in tr:
            if msg.type == "time_signature": num, den = msg.numerator, msg.denominator; break
    return bar * num * m.ticks_per_beat * 4 // den

def rewrite(m, edit, end_tick=None):
    """edit(es_la_primera_pista, lista de (tick_absoluto, mensaje)) -> la lista nueva; se aplica a todas las pistas.
    El fin de cada pista se queda donde estaba, o en end_tick."""
    for tr in m.tracks:
        ab, k = [], 0
        for msg in tr: k += msg.time; ab.append((k, msg))
        ab = [e for e in edit(tr is m.tracks[0], ab) if e[1].type != "end_of_track"]
        end = end_tick if end_tick is not None else max([k] + [t for t, _ in ab])
        ab.append((end, mido.MetaMessage("end_of_track")))
        tr.clear(); prev = 0
        for t, msg in ab: tr.append(msg.copy(time=t - prev)); prev = t

def midi_loop(f):
    m = mido.MidiFile(f)
    for tr in m.tracks:
        k = 0
        for msg in tr:
            k += msg.time
            if msg.type == "control_change" and msg.control == CC_LOOP: return k
    return None

def set_midi(f, tick):
    m = mido.MidiFile(f)
    def edit(first, ab):
        ab = [e for e in ab if not (e[1].type == "control_change" and e[1].control == CC_LOOP)]
        if first: i = next((i for i, e in enumerate(ab) if e[0] > tick), len(ab)); ab.insert(i, (tick, mido.Message("control_change", channel=0, control=CC_LOOP, value=0)))
        return ab
    rewrite(m, edit); m.save(f)

def cut_midi(f, tick):
    """quita todo desde `tick`: las notas que suenan en ese momento se apagan alli"""
    m = mido.MidiFile(f)
    def edit(first, ab):
        out, on = [], {}
        for t, msg in ab:
            if t >= tick and msg.type != "end_of_track": continue
            if msg.type == "note_on" and msg.velocity > 0: on[(msg.channel, msg.note)] = msg
            elif msg.type in ("note_off", "note_on"): on.pop((msg.channel, msg.note), None)
            out.append((t, msg))
        return out + [(tick, mido.Message("note_off", channel=c, note=n, velocity=0)) for c, n in on]
    rewrite(m, edit, tick); m.save(f)

def ogg_info(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate:stream_tags:format=duration",
                        "-of", "default=nw=1", f], capture_output=True, text=True).stdout
    kv = dict(l.split("=", 1) for l in o.splitlines() if "=" in l)
    return int(kv["sample_rate"]), float(kv["duration"]), kv.get("TAG:LOOPSTART"), kv.get("TAG:LOOPLENGTH")

def set_ogg(f, sec, length=None):                                                # (length: lo que dura el bucle, si no llega hasta el final:
    rate, dur, *_ = ogg_info(f)                                                    #   una cancion con el tema dos veces y una cola)
    tags = ["-metadata:s:a:0", "LOOPSTART=", "-metadata:s:a:0", "LOOPLENGTH="]                  # (las etiquetas Vorbis son del flujo)
    if sec is not None:
        n = round(length * rate) if length else round(dur * rate) - round(sec * rate)
        tags = ["-metadata:s:a:0", f"LOOPSTART={round(sec * rate)}", "-metadata:s:a:0", f"LOOPLENGTH={n}"]
    tmp = f + ".tmp.ogg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-map", "0:a", "-c", "copy", *tags, tmp], check=True)
    os.replace(tmp, f)

def convert(f):                                                                   # marcas de otros formatos -> CC#111
    m = mido.MidiFile(f); found = None; k0 = None
    for tr in m.tracks:
        k = 0
        for msg in tr:
            k += msg.time
            txt = getattr(msg, "text", "").lower() if msg.type in ("marker", "text", "cue_marker") else ""
            if msg.type == "control_change" and msg.control == CC_LOOP: return None
            if (msg.type == "control_change" and msg.control == 116) or re.fullmatch(r"\[|loop[ _-]?start|loopstart|start", txt.strip()):
                found = found if found is not None else k
    return found

def main(a):
    if not a: sys.exit(__doc__)
    cmd = a[0]
    if cmd == "list":
        for f in sorted(glob.glob(BGM + "*.mid") + glob.glob(BGM + "*.ogg")):
            try:
                if f.endswith(".mid"):
                    t = midi_loop(f); print(f"{os.path.basename(f):38s} " + (f"bucle desde el tick {t}" if t is not None else "sin punto de bucle (vuelve al principio)"))
                else:
                    rate, dur, ls, ll = ogg_info(f); print(f"{os.path.basename(f):38s} " + (f"bucle desde {int(ls) / rate:.2f}s" if ls else "sin punto de bucle (vuelve al principio)"))
            except Exception as e: print(f"{os.path.basename(f):38s} ERROR: {e}")
    elif cmd == "convert":
        for f in sorted(glob.glob(BGM + "*.mid")):
            try: t = convert(f)
            except Exception: continue
            if t is not None: set_midi(f, t); print("convertido", os.path.basename(f), "tick", t)
    elif cmd == "cut":
        f = find(a[1]); m = mido.MidiFile(f); v = a[2]
        tick = bar_to_tick(m, int(v[:-1])) if v.endswith("b") else sec_to_tick(m, float(v))
        cut_midi(f, tick); print(f"{os.path.basename(f)}: recortada en el tick {tick}; dura {mido.MidiFile(f).length:.1f}s")
    elif cmd in ("set", "clear"):
        f = find(a[1])
        if f.endswith(".mid"):
            if cmd == "clear": m = mido.MidiFile(f); rewrite(m, lambda first, ab: [e for e in ab if not (e[1].type == "control_change" and e[1].control == CC_LOOP)]); m.save(f); return print("quitado")
            m = mido.MidiFile(f); v = a[2]
            tick = bar_to_tick(m, int(v[:-1])) if v.endswith("b") else sec_to_tick(m, float(v))
            set_midi(f, tick); print(f"{os.path.basename(f)}: bucle desde el tick {tick} ({tick / m.ticks_per_beat:.1f} tiempos)")
        else:
            set_ogg(f, None if cmd == "clear" else float(a[2]), float(a[3]) if len(a) > 3 else None); print("hecho")
    else: sys.exit(__doc__)

if __name__ == "__main__": main(sys.argv[1:])
