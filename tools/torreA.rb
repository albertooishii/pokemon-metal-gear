# La Torre de comunicaciones A (mapas 101-103, tilesets 46-48), hecha con bloques (python3 tools/blocks/torreA_blocks.py): la planta baja,
# los pisos 1-5 (en un mapa) y el tejado. Uso: ruby tools/torreA.rb (despues, ruby tools/pasillo.rb: su puerta 6 lleva aqui)
require_relative "blocks/blocks_map"; require_relative "torreA_events"
FileUtils.cp("work/blocks/door_b1_ice.png", "game/Graphics/Characters/door_b1_ice.png")   # (tools/door_full.py: la puerta helada)
build_blocks_map(json: "work/blocks/torrea_base_blocks.json", tileset_id: 46, map_id: TORRE_BASE, name: "Comm Tower A", bgm: "Muelle",
                 events: torrea_base_events, switches: { SW_TA_DOOR6 => "Torre A: puerta 6 de la base abierta",
                                                        SW_TA_ALARM => "Torre A: alarma (la camara de la base le ha visto; hasta el tejado)" })
build_blocks_map(json: "work/blocks/torrea_pisos_blocks.json", tileset_id: 47, map_id: TORRE_PISOS, name: "Comm Tower A Stairs", bgm: "Muelle",
                 events: torrea_pisos_events)
build_blocks_map(json: "work/blocks/torrea_tejado_blocks.json", tileset_id: 48, map_id: TORRE_TEJADO, name: "Comm Tower A Roof", bgm: "", bgs: ["Viento helado", 60], panorama: "vacio_noche",
                 events: torrea_tejado_events, switches: { SW_TAT_DOWN => "Torre A: puente y antena destrozados",
                                                           SW_HIND_B => "Torre B: el Hind en la azotea", SW_HIND_DONE => "Torre B: Hind D derribado" })
save_tile_swaps(TORRE_TEJADO, [[SW_TAT_DOWN, TAT["down"]], [SW_HIND_DONE, TAT["burnt"]]])   # lo destrozado por los misiles (MGTiles): el puente y la
                                                                                            #   antena; despues, la azotea de la B tras el Hind
build_blocks_map(json: "work/blocks/fachada_blocks.json", tileset_id: 49, map_id: FACHADA, name: "Comm Tower A Wall", bgm: "", bgs: ["Viento helado", 60], panorama: "vacio_noche",
                 events: fachada_events, switches: { SW_TA_ICE => "Torre A: puerta sin el hielo", SW_TA_RAPPEL => "Torre A: rapel hecho", SW_TAF_HIND => "Torre A: el Hind en la pasarela" })
