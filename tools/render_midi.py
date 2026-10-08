#!/usr/bin/env python3
"""Renderiza un MIDI a WAV con libfluidsynth y la soundfont del juego (para escuchar los temas fuera del juego).
Uso: render_midi.py entrada.mid salida.wav [repeticiones]"""
import ctypes, sys
fl = ctypes.CDLL("libfluidsynth.so.3")
fl.new_fluid_settings.restype = ctypes.c_void_p
fl.new_fluid_synth.restype = ctypes.c_void_p; fl.new_fluid_synth.argtypes = [ctypes.c_void_p]
fl.new_fluid_player.restype = ctypes.c_void_p; fl.new_fluid_player.argtypes = [ctypes.c_void_p]
fl.new_fluid_file_renderer.restype = ctypes.c_void_p; fl.new_fluid_file_renderer.argtypes = [ctypes.c_void_p]
fl.fluid_settings_setstr.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
fl.fluid_settings_setnum.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_double]
fl.fluid_synth_sfload.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
fl.fluid_player_add.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
fl.fluid_player_set_loop.argtypes = [ctypes.c_void_p, ctypes.c_int]
for f in ("fluid_player_play", "fluid_player_get_status", "delete_fluid_player", "delete_fluid_synth", "delete_fluid_settings"): getattr(fl, f).argtypes = [ctypes.c_void_p]
fl.fluid_file_renderer_process_block.argtypes = [ctypes.c_void_p]; fl.delete_fluid_file_renderer.argtypes = [ctypes.c_void_p]
src, dst = sys.argv[1], sys.argv[2]; loops = int(sys.argv[3]) if len(sys.argv) > 3 else 1
st = fl.new_fluid_settings()
fl.fluid_settings_setstr(st, b"audio.file.name", dst.encode()); fl.fluid_settings_setstr(st, b"player.timing-source", b"sample")
fl.fluid_settings_setnum(st, b"synth.gain", 0.5)
syn = fl.new_fluid_synth(st); fl.fluid_synth_sfload(syn, b"game/soundfont.sf2", 1)
pl = fl.new_fluid_player(syn); fl.fluid_player_add(pl, src.encode()); fl.fluid_player_set_loop(pl, loops); fl.fluid_player_play(pl)
rd = fl.new_fluid_file_renderer(syn)
while fl.fluid_player_get_status(pl) == 1 and fl.fluid_file_renderer_process_block(rd) == 0: pass
fl.delete_fluid_file_renderer(rd); fl.delete_fluid_player(pl); fl.delete_fluid_synth(syn); fl.delete_fluid_settings(st)
print("renderizado:", dst)
