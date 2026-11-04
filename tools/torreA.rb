# La Torre de comunicaciones A (mapas 101-103, tilesets 46-48), hecha con bloques (python3 tools/blocks/torreA_blocks.py): la planta baja,
# los pisos 1-5 (en un mapa) y el tejado. Uso: ruby tools/torreA.rb (despues, ruby tools/pasillo.rb: su puerta 6 lleva aqui)
require_relative "blocks/blocks_map"; require_relative "torreA_events"
FileUtils.cp("work/blocks/door_side_ice.png", "game/Graphics/Characters/door_side_ice.png")   # (tools/door_side.py --helada A: la puerta helada)
build_blocks_map(json: "work/blocks/torrea_base_blocks.json", tileset_id: 46, map_id: TORRE_BASE, name: "Comm Tower A", bgm: "",
                 events: torrea_base_events, switches: { SW_TA_DOOR6 => "Torre A: puerta 6 de la base abierta",
                                                        SW_TA_ALARM => "Torre A: alarma (la camara de la base le ha visto; hasta el tejado)" })
build_blocks_map(json: "work/blocks/torrea_pisos_blocks.json", tileset_id: 47, map_id: TORRE_PISOS, name: "Comm Tower A Stairs", bgm: "",
                 events: torrea_pisos_events)
build_blocks_map(json: "work/blocks/torrea_tejado_blocks.json", tileset_id: 48, map_id: TORRE_TEJADO, name: "Comm Tower A Roof", bgm: "",
                 events: torrea_tejado_events)
