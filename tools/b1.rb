# Sotano B1 (mapa 86, tileset 31): pasillo y bloque de celdas, hecho con bloques (python3 tools/blocks/b1_blocks.py y
# las hojas de las puertas, python3 tools/door_full.py), y su conducto (mapa 87, tileset 32: python3 tools/blocks/duct_b1.py).
# Uso: ruby tools/b1.rb (despues de tools/hangar.rb)
require_relative "blocks/blocks_map"; require_relative "tortura_events"; require "fileutils"   # (carga b1_events)
%w[door_b1 door_cell door_block door_side_l].each { |f| FileUtils.cp("work/blocks/#{f}.png", "game/Graphics/Characters/#{f}.png") }
build_blocks_map(json: "work/blocks/b1_blocks.json", tileset_id: 31, map_id: B1, name: "Basement B1", bgm: "Muelle", events: b1_events,
                 switches: { SW_B1_DOOR1 => "B1: puerta nivel 1 abierta", SW_CELL_A => "B1: celda del Jefe abierta", SW_CELL_M => "B1: celda de la mujer abierta",
                             SW_JEFE_ESCENA => "B1: Snake en la celda del Jefe", SW_JEFE_MUERTO => "B1: el Jefe ha muerto", SW_MUJER => "B1: la mujer ha entrado en la celda",
                            SW_SOLDADOS => "B1: entran los pesados", SW_FUGA_FIN => "B1: la mujer se ha ido en el ascensor",
                             SW_WC => "B1: puerta del lavabo abierta",
                             SW_CUERPO_FUERA => "B1: ya no esta el cuerpo del Jefe", SW_JOHNNY_WC => "B1: Johnny en el lavabo" })
build_blocks_map(json: "work/blocks/duct_b1_blocks.json", tileset_id: 32, map_id: B1_DUCT, name: "Basement B1 Duct", bgm: "Muelle", events: duct_b1_events)
