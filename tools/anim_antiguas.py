#!/usr/bin/env python3
"""Animaciones de ataque de antes de BES: las de Pokémon Essentials v21.1 de serie (las del proyecto al empezar, commit 6cf64865) en
lugar de las de BES, en combate y en el mapa (MGMoveAnim, escenas.rb). La Explosion de BES pone casi todo en el destello y el fondo de la
pantalla de combate (en el mapa, que no los dibuja, se quedaba en cuatro chispas); la de antes es la bola de fuego (Fire3).
Las cambia en su sitio en Data/PkmnAnimations.rxdata (el mismo indice: move2anim no cambia), dentro del juego (MG_TEST,
tools/anim_antiguas_anim.rb), con copia antes en work/backup_data.
Uso: python3 tools/anim_antiguas.py"""
import os, shutil, subprocess
MOVES = ["EXPLOSION"]
os.makedirs("work/backup_data", exist_ok=True)
shutil.copy("game/Data/PkmnAnimations.rxdata", "work/backup_data/PkmnAnimations_antes_anim_antiguas.rxdata")
with open("work/backup_data/PkmnAnimations_original.rxdata", "wb") as f:
    f.write(subprocess.run(["git", "show", "6cf64865:game/Data/PkmnAnimations.rxdata"], capture_output=True, check=True).stdout)
subprocess.run(f"cd game && MG_ANIMS={','.join(MOVES)} MG_TEST=../tools/anim_antiguas_anim.rb timeout 60 ./mkxp-z.x86_64 >/dev/null 2>&1; cat mg_test.log",
               shell=True)
