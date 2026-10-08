#!/usr/bin/env python3
"""Sonidos de interfaz de Blanco/Negro (kit Essentials-BW, referencias/essentials_bw/kit/Audio/SE) en lugar de los
de Essentials v21 (los originales quedan en tools/orig/SE_v21). Los de Metal Gear elegidos por el autor (MGS *)
tienen prioridad y se conectan en el plugin (codec, alerta, objetos...). Uso: python3 tools/bw_audio.py"""
import os, shutil, subprocess
KIT, SE, BAK = "referencias/essentials_bw/kit/Audio/SE", "game/Audio/SE", "tools/orig/SE_v21"
MAP = {                                     # nombre en v21 <- sonido del kit
    "GUI sel cursor": "Select.WAV",
    "GUI sel decision": "Choose.WAV",
    "GUI sel cancel": "BW2Cancel.WAV",
    "GUI menu open": "BW2OpenMenu.WAV",
    "GUI menu close": "BW2CloseMenu.WAV",
    "GUI summary change page": "BW2Summary.mp3",
    "Door enter": "Entering Door.wav",
    "Door exit": "Exit Door.wav",
}
os.makedirs(BAK, exist_ok=True)
for name, src in MAP.items():
    for f in os.listdir(SE):                                    # aparta el original (cualquier extension)
        if os.path.splitext(f)[0] == name:
            if not os.path.exists(os.path.join(BAK, f)): shutil.copy2(os.path.join(SE, f), os.path.join(BAK, f))
            os.remove(os.path.join(SE, f))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(KIT, src), "-c:a", "libvorbis", "-q:a", "6",
                    os.path.join(SE, name + ".ogg")], check=True)
    print(f"{name} <- {src}")
