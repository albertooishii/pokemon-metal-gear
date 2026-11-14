# La Torre de comunicaciones B (mapas 105-109, tilesets 50-54), hecha con bloques (python3 tools/blocks/torreB_blocks.py): la planta de la pasarela,
# los pisos 1, 2, 4 y 5 (en un mapa, con la caseta de la azotea; la pasarela es el 3, como en la A), la carpa medica del 5 por dentro
# (python3 tools/blocks/interiors.py) la planta baja (a la que solo llega el ascensor) y el pasillo al campo nevado. Su azotea esta en el mapa del tejado de la A (103: tools/torreA.rb).
# Uso: ruby tools/torreB.rb
require_relative "blocks/blocks_map"; require_relative "torreB_events"; require "fileutils"
%w[door_lift_malla door_lift_malla_in].each { |f| FileUtils.cp("work/blocks/#{f}.png", "game/Graphics/Characters/#{f}.png") }   # (la puerta de reja del
#                                                                                                     ascensor: python3 tools/door_lift.py)
build_blocks_map(json: "work/blocks/torreb_pasarela_blocks.json", tileset_id: 50, map_id: TORRE_B, name: "Comm Tower B", bgm: "Muelle",
                 events: torreb_pasarela_events, switches: { SW_TB_STAIRS => "Torre B: la escalera destrozada del 1, vista",
                                                            SW_TB_OTACON => "Torre B: Otacon se queda a arreglar el ascensor",
                                                            SW_TB_DOOR => "Torre B: la puerta de la sala del Stinger, abierta",
                                                            SW_TB_BOXES => "Torre B: Otacon ha apartado las cajas de la escalera",
                                                            SW_TB_PEEK => "Torre B: Otacon se asoma al hueco (escena)" })
save_tile_swaps(TORRE_B, [[SW_TB_PEEK, TBP["cabin_view"]]])                   # el hueco con la cabina abajo, mientras Otacon se asoma (MGTiles)
build_blocks_map(json: "work/blocks/torreb_pisos_blocks.json", tileset_id: 51, map_id: TORRE_B_PISOS, name: "Comm Tower B Stairs", bgm: "Muelle",
                 events: torreb_pisos_events)
save_tile_swaps(TORRE_B_PISOS, [[SW_TB_BOXES, TBF["cabin_down"]]])          # la cabina, parada abajo en el hueco del piso 1 (MGTiles), desde que
#                                                                              Liquid baja el ascensor (la escena de Otacon)
build_blocks_map(json: "work/blocks/torreb_carpa_blocks.json", tileset_id: 52, map_id: TORRE_B_CARPA, name: "Comm Tower B Medical Tent", bgm: "Muelle",
                 events: torreb_carpa_events)
build_blocks_map(json: "work/blocks/torreb_base_blocks.json", tileset_id: 53, map_id: TORRE_B_BASE, name: "Comm Tower B Base", bgm: "Muelle",
                 events: torreb_base_events, switches: { SW_TB_AMBUSH => "Torre B: los soldados con camuflaje del ascensor, vencidos" })
build_blocks_map(json: "work/blocks/torreb_pasillo_blocks.json", tileset_id: 54, map_id: TORRE_B_PASILLO, name: "Comm Tower B Passage", bgm: "Muelle",
                 events: torreb_pasillo_events)
