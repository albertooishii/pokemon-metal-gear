# La sala de tortura (mapa 100, tileset 45), hecha con bloques (python3 tools/blocks/tortura_blocks.py y tools/door_side.py). Uso: ruby tools/tortura.rb
require_relative "blocks/blocks_map"; require_relative "tortura_events"
%w[door_side door_b1_l door_b1_r].each { |f| FileUtils.cp("work/blocks/#{f}.png", "game/Graphics/Characters/#{f}.png") }   # (tools/door_side.py, tools/door_full.py)
build_blocks_map(json: "work/blocks/tortura_blocks.json", tileset_id: 45, map_id: TORTURA, name: "Torture Room", bgm: "", events: tortura_events,
                 switches: { MGTORTURE_SUBMIT => "Tortura: Snake se rindio (Meryl muere)", SW_TORTURE_DONE => "Tortura: acabada (Snake, a la celda)",
                             SW_ALA_DOOR => "Ala: puerta doble abierta", SW_BATH_DOOR => "Ala: puerta del aseo abierta", SW_CELL_DOOR => "Ala: celda abierta",
                            SW_CELL_CALL => "Celda: llamada al Coronel hecha (Johnny, de ronda)",
                            SW_TORTURE2 => "Tortura: Snake en la maquina otra vez (la segunda)",
                            SW_TORTURE2_DONE => "Tortura: la segunda, acabada (llamadas de despues)",
                            SW_OTACON_VISIT => "Celda: visita de Otacon hecha", SW_JOHNNY_OUT => "Celda: Johnny en el aseo",
                            SW_KETCHUP => "Celda: la mancha del ketchup", SW_JOHNNY_KO => "Celda: Johnny en el suelo (noqueado o el Ninja)",
                            SW_JOHNNY_SHOP => "Johnny en los aseos (tienda), tras la fuga" })
