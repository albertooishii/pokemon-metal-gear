#!/usr/bin/env python3
"""Recorta un MIDI al tramo [start, start+duracion] segundos con fundido final (CC7) y cierre de notas.
Los cambios de programa/controles/tempo anteriores al inicio se conservan (al principio). Requiere mido (venv).
Uso: midi_clip.py origen.mid destino.mid DURACION [--start S] [--fade F] [--speed X]
(DURACION y --start en segundos del original; --speed acelera el tempo)"""
import argparse, bisect, mido

def tempo_map(m):
    pts = [(0, 0.0, 500000)]; tick = 0; sec = 0.0; tempo = 500000
    for msg in mido.merge_tracks(m.tracks):
        sec += mido.tick2second(msg.time, m.ticks_per_beat, tempo); tick += msg.time
        if msg.type == "set_tempo": tempo = msg.tempo; pts.append((tick, sec, tempo))
    return pts

def clip(src, dst, dur, start=0.0, fade=0.6, speed=1.0):
    m = mido.MidiFile(src); tpb = m.ticks_per_beat; pts = tempo_map(m); ticks = [p[0] for p in pts]
    def sec(tick):
        b = pts[bisect.bisect_right(ticks, tick) - 1]; return b[1] + mido.tick2second(tick - b[0], tpb, b[2])
    out = mido.MidiFile(ticks_per_beat=tpb, type=m.type)
    for tr in m.tracks:
        nt = mido.MidiTrack(); abs_t = 0; last_out = None; on = set(); chans = set(); vol = {}; start_tick = None
        pre = []
        for msg in tr:
            abs_t += msg.time; s = sec(abs_t)
            if msg.is_meta and msg.type == "end_of_track": continue
            if s > start + dur: break
            if hasattr(msg, "channel"): chans.add(msg.channel)
            if msg.type == "control_change" and msg.control == 7: vol[msg.channel] = msg.value
            is_note = msg.type in ("note_on", "note_off")
            if s < start:
                if not is_note: pre.append(msg.copy(time=0))                 # estado previo (instrumentos, tempo...)
                continue
            if start_tick is None:
                start_tick = abs_t; nt.extend(pre); last_out = abs_t
            if msg.type == "note_on" and msg.velocity > 0: on.add((msg.channel, msg.note))
            if msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                if (msg.channel, msg.note) not in on: continue                  # nota empezada antes del corte
                on.discard((msg.channel, msg.note))
            nt.append(msg.copy(time=abs_t - last_out)); last_out = abs_t
        if start_tick is None: nt.extend(pre)
        for ch in sorted(chans):                                              # fundido final
            v0 = vol.get(ch, 100)
            for k in range(1, 9): nt.append(mido.Message("control_change", channel=ch, control=7, value=int(v0 * (1 - k / 8)), time=int(tpb * fade / 8)))
        for ch, note in sorted(on): nt.append(mido.Message("note_off", channel=ch, note=note, velocity=0, time=0))
        nt.append(mido.MetaMessage("end_of_track", time=tpb // 4)); out.tracks.append(nt)
    if speed != 1.0:
        for tr in out.tracks:
            for msg in tr:
                if msg.type == "set_tempo": msg.tempo = int(msg.tempo / speed)
        if not any(x.type == "set_tempo" for tr in out.tracks for x in tr):
            out.tracks[0].insert(0, mido.MetaMessage("set_tempo", tempo=int(500000 / speed)))
    out.save(dst)
    return mido.MidiFile(dst).length

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("dur", type=float)
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--fade", type=float, default=0.6)
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args(); print(a.dst, round(clip(a.src, a.dst, a.dur, a.start, a.fade, a.speed), 1), "s")
