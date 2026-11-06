#!/usr/bin/env python3
"""Fondo de combate de la Torre A, a pantalla completa como los demas (planta baja y pisos). Hecho con Gemini por pasos, a partir del de hangar: work/fondo_torre/e1.png
es el resultado (muro alto, para que la plataforma del rival pise el suelo, y la escalera entera). Plataformas: una placa de rejilla (work/fondo_torre/base1.png).
Uso: python3 tools/battle/fondo_torre.py   -> game/Graphics/Battlebacks/torre_bg, _base0, _base1 y _message (la del hangar)"""
import shutil, sys
sys.path.insert(0, "tools/battle"); sys.path.insert(0, "tools/gemini"); sys.path.insert(0, "tools")
from PIL import Image
from backdrop_gemini import art, base
OUT, BB = "work/fondo_torre", "game/Graphics/Battlebacks"
art(Image.open(f"{OUT}/e1.png"), 256, 192).convert("RGB").save(f"{BB}/torre_bg.png")
b1 = Image.new("RGBA", (256, 128), (0, 0, 0, 0)); o = base(f"{OUT}/base1.png", 212, 48); b1.alpha_composite(o, ((256 - o.width) // 2, 64 - o.height // 2)); b1.save(f"{BB}/torre_base1.png")
b0 = Image.new("RGBA", (512, 64), (0, 0, 0, 0)); o = base(f"{OUT}/base1.png", 392, 56); b0.alpha_composite(o, ((512 - o.width) // 2, 32 - o.height // 2)); b0.save(f"{BB}/torre_base0.png")
shutil.copy(f"{BB}/hangar_message.png", f"{BB}/torre_message.png"); print("torre listo")
