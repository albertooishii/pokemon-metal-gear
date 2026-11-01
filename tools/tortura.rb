# La sala de tortura (mapa 100, tileset 45), hecha con bloques (python3 tools/blocks/tortura_blocks.py). Uso: ruby tools/tortura.rb
require_relative "blocks/blocks_map"; require_relative "tortura_events"
build_blocks_map(json: "work/blocks/tortura_blocks.json", tileset_id: 45, map_id: TORTURA, name: "Torture Room", bgm: "", events: tortura_events)
