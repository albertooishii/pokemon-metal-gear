#!/bin/bash
# Empaqueta el juego para repartirlo (JoiPlay o PC con Windows: Game.exe y sus dos DLL): dist/PokemonMetalGear_JoiPlay.zip con la carpeta del juego, la licencia
# (LICENSE.txt, CC BY-NC-SA 4.0) y los creditos (CREDITOS.md); con --partes, ademas, troceado en partes de 28 MB (PMG_JoiPlay.z01...).
# Uso: tools/empaquetar.sh [--partes]
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/PokemonMetalGear_JoiPlay.zip
(cd game && zip -qr9 ../dist/PokemonMetalGear_JoiPlay.zip Game.exe x64-msvcrt-ruby310.dll zlib1.dll Game.ini Game.rxproj mkxp.json soundfont.sf2 \
  Data Graphics Audio Fonts Plugins scripts stdlib -x "*.log")
zip -q9 dist/PokemonMetalGear_JoiPlay.zip LICENSE.txt CREDITOS.md
if [ "$1" = "--partes" ]; then
  rm -f dist/PMG_JoiPlay.z*
  zip -q -s 28m dist/PokemonMetalGear_JoiPlay.zip --out dist/PMG_JoiPlay.zip
fi
ls -la dist/
