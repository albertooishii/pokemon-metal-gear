# El almacen de cabezas nucleares 1F (mapa 92, tileset 37), hecho con bloques (python3 tools/blocks/almacen_blocks.py), y su
# camion por dentro (mapa 93, tileset 38: tools/blocks/interiors.py).
# Tambien su 2F (Data/mg_bridges.rxdata, puentes.rb) y la persiana de la entrada, abierta y cerrada en alerta
# (Data/mg_gas.rxdata, almacen.rb). Uso: ruby tools/almacen.rb (despues de tools/canon.rb)
require_relative "blocks/blocks_map"; require_relative "almacen_events"
build_blocks_map(json: "work/blocks/almacen_blocks.json", tileset_id: 37, map_id: ALMACEN, name: "Nuke Storage 1F", bgm: "Muelle",
                 events: almacen_events, switches: { SW_NUKE_CALL => "Almacen 1F: llamada de no usar armas" })
lift = AP["lift"].map { |x| [x, 4] }                                           # (las hojas del ascensor estan arriba: en el 2F)
save_bridges(ALMACEN, { upper: AP["upper"], arrive: AP["upper"] + lift, top: AP["stairs_top"], bottom: AP["stairs_bottom"] })
j = JSON.parse(File.read("work/blocks/almacen_blocks.json"))
save_gas(ALMACEN, { open: AP["shutter"].map { |x, y| [x, y, nil, nil, j["layers"][2][y][x]] },
                    closed: AP["shutter"].map { |x, y| [x, y, nil, nil, j["extra"]["shut_#{x}_#{y}"]] },
                    shutter: AP["shutter"], entrance: [AP["arrive"][1][0], AP["arrive"][1][1]] })
build_blocks_map(json: "work/blocks/truck_nuke_blocks.json", tileset_id: 38, map_id: NUKE_TRUCK, name: "Nuke Storage Truck", bgm: "Muelle",
                 events: nuke_truck_events)                                    # el camion por dentro (tools/blocks/interiors.py)
puts "almacen 1F: #{AP['upper'].size} casillas de 2F"
