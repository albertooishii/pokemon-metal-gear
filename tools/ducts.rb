# Conductos de ventilacion del Helipuerto al Hangar (mapas 82 y 83, tilesets 26 y 27), hechos con bloques
# (python3 tools/blocks/ducts.py). Uso: ruby tools/ducts.rb
require_relative "blocks/blocks_map"; require_relative "duct_events"
build_blocks_map(json: "work/blocks/duct_up_blocks.json", tileset_id: 26, map_id: 82, name: "Heliport Duct Up", bgm: "Muelle",
                 events: duct_up_events, switches: { SW_MILLER => "MG: llamada de Miller" })
build_blocks_map(json: "work/blocks/duct_low_blocks.json", tileset_id: 27, map_id: 83, name: "Heliport Duct Low", bgm: "Muelle",
                 events: duct_low_events)
