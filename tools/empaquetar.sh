#!/bin/bash
# Empaqueta el juego para repartirlo (JoiPlay, Windows: Game.exe y sus dos DLL, o Linux: mkxp-z.x86_64): dist/PokemonMetalGear.zip con la carpeta del juego, la licencia
# (LICENSE.txt, CC BY-NC-SA 4.0) y los creditos (CREDITOS.md); con --partes, ademas, troceado en partes de 28 MB (PMG.z01...).
# Uso: tools/empaquetar.sh [--partes]
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/PokemonMetalGear.zip
(cd game && zip -qr9 ../dist/PokemonMetalGear.zip x64-msvcrt-ruby310.dll zlib1.dll LICENSE.mkxp-z.txt Game.ini Game.rxproj mkxp.json gamepad.json soundfont.sf2 \
  Data Graphics Audio Fonts Plugins scripts stdlib -x "*.log")
zip -q9 dist/PokemonMetalGear.zip LICENSE.txt CREDITOS.md
# los ejecutables, con el nombre del juego (aqui se quedan como estan: compilar.sh y las pruebas los llaman asi)
T=$(mktemp -d); cp -p game/Game.exe "$T/PokemonMetalGear.exe"; cp -p game/mkxp-z.x86_64 "$T/PokemonMetalGear.x86_64"
(cd "$T" && zip -q9 "$OLDPWD/dist/PokemonMetalGear.zip" PokemonMetalGear.exe PokemonMetalGear.x86_64); rm -rf "$T"
if [ "$1" = "--partes" ]; then
  rm -f dist/PMG.z*
  zip -q -s 28m dist/PokemonMetalGear.zip --out dist/PMG.zip
fi
ls -la dist/
