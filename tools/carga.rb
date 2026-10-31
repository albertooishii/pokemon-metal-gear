# La puerta de carga (mapa 90, tileset 35), hecha con bloques (python3 tools/blocks/carga_blocks.py). Uso: ruby tools/carga.rb
# (despues de tools/hangar.rb)
require_relative "blocks/blocks_map"; require_relative "carga_events"
build_blocks_map(json: "work/blocks/carga_blocks.json", tileset_id: 35, map_id: CARGA, name: "Cargo Door", bgm: "Muelle", events: carga_events,
                 switches: { SW_CARGA => "Hangar: Meryl abrio la puerta de carga", SW_CARGA_GATE => "Carga: compuerta del Canon abierta",
                             SW_CARGA_BEAMS_OFF => "Carga: rayos infrarrojos apagados (ya pasados)" })
save_gate(CARGA, GATE_FRAMES)                                                  # la compuerta del Canon (MGGate)
