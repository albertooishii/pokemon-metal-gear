#!/usr/bin/env python3
"""El globo con corazon de los Pokemon que te siguen (Following Pokemon EX, como en Pokemon Anil): su hoja (Follower_Emote2) a
Graphics/Animations y su animacion ("Heart bubble") a Data/Animations.rxdata con el numero MGScene::HEART_ANIMATION_ID
(tools/emote_corazon_anim.rb, dentro del juego con MG_TEST; copia antes en work/backup_data). Uso: python3 tools/emote_corazon.py"""
import os, shutil, subprocess
SRC = "referencias/anil/Pokemon Anil v4.14/"
shutil.copy(SRC + "Graphics/Animations/Follower_Emote2.png", "game/Graphics/Animations/Follower_Emote2.png")
os.makedirs("work/backup_data", exist_ok=True)
shutil.copy("game/Data/Animations.rxdata", "work/backup_data/Animations_antes_corazon.rxdata")
subprocess.run("cd game && MG_TEST=../tools/emote_corazon_anim.rb timeout 60 ./mkxp-z.x86_64 >/dev/null 2>&1; cat mg_test.log; echo", shell=True)
