# La Cueva (mapa 98, tileset 43), hecha con bloques (python3 tools/blocks/cueva_blocks.py). Uso: ruby tools/cueva.rb
require_relative "blocks/blocks_map"; require_relative "cueva_events"
build_blocks_map(json: "work/blocks/cueva_blocks.json", tileset_id: 43, map_id: CUEVA, name: "Cave", bgm: "Muelle", events: cueva_events)
