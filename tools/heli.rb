# Helipuerto (mapa 77, tileset 22) e interiores: camion (mapa 79, tileset 23), almacen (mapa 80, tileset 24) y carpa medica (mapa 81, tileset 25), hechos con
# bloques (python3 tools/blocks/heli_blocks.py y tools/blocks/interiors.py). Uso: ruby tools/heli.rb (despues de tools/dock.rb)
require_relative "blocks/blocks_map"; require_relative "heli_events"; require_relative "truck_events"
build_blocks_map(json: "work/blocks/heli_blocks.json", tileset_id: 22, map_id: 77, name: "Shadow Moses Heliport", bgm: "Muelle", events: heli_events, bgs: ["Viento helado", 30],
                 switches: { SW_HELI_INTRO => "MG: escena del helipuerto", SW_HELI_RADAR => "MG: India en el radar", SW_HELI_GUARDS => "MG: guardias tras la llamada", SW_LIFT_TITLE => "MG: titulo del ascensor visto",
                            112 => "MG: primera camara vista" })
build_blocks_map(json: "work/blocks/truck_blocks.json", tileset_id: 23, map_id: 79, name: "Heliport Truck", bgm: "Muelle", events: truck_events,
                 switches: { TRUCK_CARGO => "Camion: con la carga del almacen (subido alli)" })
build_blocks_map(json: "work/blocks/store_blocks.json", tileset_id: 24, map_id: 80, name: "Heliport Store", bgm: "Muelle", events: store_events,
                 switches: { 109 => "MG: Nastasha presentada" })
build_blocks_map(json: "work/blocks/tent_blocks.json", tileset_id: 25, map_id: 81, name: "Heliport Medical Tent", bgm: "Muelle", events: tent_events)
