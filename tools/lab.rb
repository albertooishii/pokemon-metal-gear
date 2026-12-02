# Laboratorio de Otacon (mapa 96, tileset 41), hecho con bloques (python3 tools/blocks/lab_blocks.py). Uso: ruby tools/lab.rb
require_relative "blocks/blocks_map"; require_relative "almacen_b2_events"; require_relative "lab_events"
require "fileutils"
FileUtils.cp("work/blocks/silla_lab.png", "game/Graphics/Characters/silla_lab.png")   # (el respaldo de la silla de Otacon: lab_blocks.py)
build_blocks_map(json: "work/blocks/lab_blocks.json", tileset_id: 41, map_id: LAB, name: "Otacon Lab", bgm: "Laboratorio", events: lab_events,
                 switches: { SW_NINJA_DONE => "Laboratorio: Ninja vencido (escena de Otacon)" })
