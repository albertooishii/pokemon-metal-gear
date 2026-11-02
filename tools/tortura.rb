# La sala de tortura (mapa 100, tileset 45), hecha con bloques (python3 tools/blocks/tortura_blocks.py y tools/door_side.py). Uso: ruby tools/tortura.rb
require_relative "blocks/blocks_map"; require_relative "tortura_events"
FileUtils.cp("work/blocks/door_side.png", "game/Graphics/Characters/door_side.png")   # (python3 tools/door_side.py)
build_blocks_map(json: "work/blocks/tortura_blocks.json", tileset_id: 45, map_id: TORTURA, name: "Torture Room", bgm: "", events: tortura_events,
                 switches: { MGTORTURE_SUBMIT => "Tortura: Snake se rindio (Meryl muere)", SW_TORTURE_DONE => "Tortura: acabada (Snake, a la celda)" })
