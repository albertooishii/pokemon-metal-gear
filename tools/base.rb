# El pasillo largo (mapa 125, tileset 69), la planta baja de la base subterranea de mantenimiento de REX (mapa 126, tileset 70) y su nivel
# medio (127, tileset 71) y su nivel de arriba (128, tileset 72), por las escalerillas, hechos con
# bloques (PYTHONPATH=tools/pilfix python3 tools/blocks/base_blocks.py), unidos sin carga como una ruta y su ciudad (PBS/map_connections.txt)
# y con el puente de la base (Data/mg_bridges.rxdata, puentes.rb). Uso: ruby tools/base.rb (despues de ruby tools/pasaje.rb)
require_relative "blocks/blocks_map"; require_relative "base_events"
build_blocks_map(json: "work/blocks/base_pasillo_blocks.json", tileset_id: 69, map_id: BASE_PASILLO, name: "REX Corridor", bgm: "Muelle", events: base_pasillo_events)
build_blocks_map(json: "work/blocks/base_blocks.json", tileset_id: 70, map_id: BASE, name: "REX Base", bgm: "Muelle", events: base_events,
                 switches: { SW_BASE_OTACON => "Base: Otacon, primera llamada", SW_BASE_OTACON2 => "Base: Otacon, segunda llamada",
                             SW_REX_ARRIVED => "Base: plataforma subida al Hangar de REX" })
build_blocks_map(json: "work/blocks/base_medio_blocks.json", tileset_id: 71, map_id: BASE_MEDIO, name: "REX Scaffold", bgm: "Muelle", events: base_medio_events)
build_blocks_map(json: "work/blocks/base_arriba_blocks.json", tileset_id: 72, map_id: BASE_ARRIBA, name: "REX Catwalks", bgm: "Muelle", events: base_arriba_events,
                 switches: { SW_BASE_OTACON3 => "Base: Otacon, la del Railgun", SW_BASE_CAMS_OFF => "Base: camaras de la sala de control, apagadas",
                             SW_CTRL_SHUT => "Base: puerta de la sala de control, cerrada", SW_CTRL_SCENE => "Base: Liquid y Ocelot en la sala de control",
                             SW_PAL_BACK => "Base: llave PAL, recuperada del Raticate", 256 => "Base: código PAL 1 (ambiente)",
                             257 => "Base: código PAL 2 (frío)", 258 => "Base: código PAL 3 (calor)" })
save_tile_swaps(BASE_ARRIBA, [[SW_REX_ARRIVED, BP["arriba"]["rise"]["swaps"]]])   # REX se ha ido: sin el y con las dos L rotas (MGRex.rise_base)
b = BP["base"]
save_bridges(BASE, { upper: b["upper"], arrive: [], top: b["top"], bottom: b["bottom"] })
# la union sin carga: el borde de arriba del pasillo con el de abajo de la base, en la columna de su boca
f = "game/PBS/map_connections.txt"
line = "#{BASE_PASILLO},N,#{BP["connection"]["corridor_x"]},#{BASE},S,#{BP["connection"]["base_x"]}"
txt = File.read(f, encoding: "UTF-8").gsub(/^#-+\r?\n# Pasillo de la base.*\r?\n#{BASE_PASILLO},N,.*\r?\n/, "")
File.binwrite(f, txt.sub(/\r?\n?\z/, "\r\n") + "#-------------------------------\r\n# Pasillo de la base (#{BASE_PASILLO}) - Base de REX (#{BASE})\r\n#{line}\r\n")
puts "union: #{line}"
