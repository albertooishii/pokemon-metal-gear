# Laboratorio de Otacon (mapa 96, tileset 41), hecho con bloques (python3 tools/blocks/lab_blocks.py). Uso: ruby tools/lab.rb
require_relative "blocks/blocks_map"; require_relative "almacen_b2_events"; require_relative "lab_events"
build_blocks_map(json: "work/blocks/lab_blocks.json", tileset_id: 41, map_id: LAB, name: "Otacon Lab", bgm: "Muelle", events: lab_events,
                 switches: { SW_NINJA_DONE => "Laboratorio: Ninja vencido (escena de Otacon)" })
