# La Cueva (mapa 98, tileset 43), hecha con bloques (python3 tools/blocks/cueva_blocks.py). Uso: ruby tools/cueva.rb
require_relative "blocks/blocks_map"; require_relative "cueva_events"
build_blocks_map(json: "work/blocks/cueva_blocks.json", tileset_id: 43, map_id: CUEVA, name: "Cave", bgm: "Cueva de los lobos", events: cueva_events,
                 switches: { SW_CAVE_SCENT => "Cueva: la caja marcada por el cachorro", SW_CAVE_EXIT => "Cueva: Snake llega hasta Meryl, al otro lado",
                             SW_CAVE_IN => "Cueva: escena de la entrada (Meryl se mete por la grieta)", SW_CAVE_DOOR5 => "Cueva: puerta 5 abierta" })   # (sin nombre, Essentials no ve el interruptor en las paginas)
save_gate(CUEVA, CAVE_FRAMES)                                                  # la puerta 5 (MGGate)
