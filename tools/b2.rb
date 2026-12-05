# Sotano B2, la Armeria (mapa 88, tileset 33) y su zona sur (mapa 89, tileset 34), hecho con bloques (python3 tools/blocks/b2_blocks.py; las hojas de las
# puertas: python3 tools/door_full.py). Uso: ruby tools/b2.rb (despues de tools/b1.rb)
require_relative "blocks/blocks_map"; require_relative "b2_events"; require "fileutils"
%w[door_b1 door_block c4_wall c4_wall_tall].each { |f| FileUtils.cp("work/blocks/#{f}.png", "game/Graphics/Characters/#{f}.png") }
FileUtils.cp("work/blocks/c4_charge.png", "game/Graphics/Pictures/c4_charge.png")                      # (la carga que pega Snake: ocelot.rb)
build_blocks_map(json: "work/blocks/b2_blocks.json", tileset_id: 33, map_id: B2, name: "Basement B2 Armory", bgm: "Armeria", events: b2_events,
                 switches: SW_B2_ROOMS.each_with_index.to_h { |sw, i| [sw, "B2: armeria #{i + 1} abierta"] }.merge(SW_B2_DOOR4 => "B2: puerta nivel 2 abierta", SW_OCELOT => "B2: escena de Ocelot hecha", SW_BAKER => "B2: Baker ha muerto",
                                                                                                          189 => "B2: rayos de la armeria 1, apagados (tres guardias)")
                                                                                                    .merge(SW_B2_LASERS.zip(LASER_GUARDS.values).to_h { |sw, n| [sw, "B2: rayos de la armeria 1, entra #{n}"] })
                                                                                                    .merge(SW_B2_LASERS2.zip(LASER_GUARDS2.values).to_h { |sw, n| [sw, "B2: rayos de la armeria 6, entra #{n}"] })
                                                                                                    .merge(192 => "B2: rayos de la armeria 6, apagados (tres guardias)"))
build_blocks_map(json: "work/blocks/b2s_blocks.json", tileset_id: 34, map_id: B2S, name: "Basement B2 South", bgm: "Armeria", events: b2s_events,
                 switches: { SW_B2_SIDE[0] => "B2 sur: armeria de la camara (nivel 4) abierta", SW_B2_SIDE[1] => "B2 sur: armeria de nivel 6 abierta" })
save_tile_swaps(B2S, [[SW_OCELOT, CUT]])                                      # sin cables tras la escena de Ocelot
