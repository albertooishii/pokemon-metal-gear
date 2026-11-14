#!/usr/bin/env python3
"""Fondo de combate de la azotea de la Torre B (el Hind D), a pantalla completa como los demas: de noche, con nevada, la barandilla y el
cielo abierto donde vuela el Hind; a lo lejos, la Torre A sin su antena (ya la ha derribado), con su soporte retorcido humeando. Hecho con
Gemini (work/fondo_azotea/h2.png, la variante 2 aprobada). Sin plataformas (vacias): el Hind vuela.
Uso: python3 tools/battle/fondo_azotea.py   -> game/Graphics/Battlebacks/azotea_bg, _base0, _base1 y _message (la del helipuerto)"""
import shutil, sys
sys.path.insert(0, "tools/battle"); sys.path.insert(0, "tools/gemini"); sys.path.insert(0, "tools")
from PIL import Image
from backdrop_gemini import art
BB = "game/Graphics/Battlebacks"

art(Image.open("work/fondo_azotea/h2.png"), 256, 192).convert("RGB").save(f"{BB}/azotea_bg.png")
for k, size in ((0, (512, 64)), (1, (256, 128))):                                # sin plataformas: el Hind esta en el aire, y tus Pokemon ya
    Image.new("RGBA", size, (0, 0, 0, 0)).save(f"{BB}/azotea_base{k}.png")      #   pisan la azotea del fondo
shutil.copy(f"{BB}/heliport_message.png", f"{BB}/azotea_message.png"); print("azotea listo")
