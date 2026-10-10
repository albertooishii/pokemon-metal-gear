# Hangar de tanques 1F (mapa 78, tileset 28) con sus almacenes en el mismo mapa, hecho con bloques
# (python3 tools/blocks/hangar_blocks.py, tools/blocks/hangar_rooms.py y tools/blocks/hangar_full.py, que los junta). Tambien escribe Data/mg_bridges.rxdata
# (que casillas son 2F y cuales las escaleras, para puentes.rb). Uso: ruby tools/hangar.rb (despues de tools/ducts.rb)
require_relative "blocks/blocks_map"; require_relative "hangar_events"; require "fileutils"
FileUtils.cp("work/blocks/door_slide.png", "game/Graphics/Characters/door_slide.png")   # (puertas de otras zonas)
%w[door_lift door_lift_in].each { |f| FileUtils.cp("work/blocks/#{f}.png", "game/Graphics/Characters/#{f}.png") }   # (door_lift_in: vista desde la cabina)
FileUtils.cp("work/blocks/chest_ammo.png", "game/Graphics/Characters/chest_ammo.png")
FileUtils.cp("work/blocks/chest_chaff.png", "game/Graphics/Characters/chest_chaff.png")
FileUtils.cp("work/blocks/chest_goggles.png", "game/Graphics/Characters/chest_goggles.png")
FileUtils.cp("work/blocks/chest_empty.png", "game/Graphics/Characters/chest_empty.png")
build_blocks_map(json: "work/blocks/hangar_full_blocks.json", tileset_id: 28, map_id: HANGAR, name: "Tank Hangar", bgm: "Muelle", events: hangar_events)
bridges = { HANGAR => { upper: HP["upper"], arrive: HP["arrive"], top: HP["stairs_top"], bottom: HP["stairs_bottom"] } }   # arrive: llegadas siempre arriba
rx_save("game/Data/mg_bridges.rxdata", bridges)
save_tile_swaps(HANGAR, [[131, HP["notank"]]])                                # sin el tanque (Baker ha muerto)
save_gate(HANGAR, HP["gate"])                                                 # la compuerta del Canon (MGGate)
puts "puentes del Hangar: #{HP['upper'].size} casillas de 2F"
