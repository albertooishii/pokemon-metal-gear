# El almacen frigorifico de Vulcan Raven (mapa 122; MGS1, tras el montacargas), hecho con bloques (PYTHONPATH=tools/pilfix python3
# tools/blocks/almacen_raven_blocks.py), y los fotogramas de su puerta 7 (MGGate). Uso: ruby tools/almacen_raven.rb (despues de
# ruby tools/montacargas.rb). Su musica, la del montacargas
require_relative "blocks/blocks_map"; require_relative "almacen_raven_events"
build_blocks_map(json: "work/blocks/almacen_raven_blocks.json", tileset_id: 66, map_id: ALMACEN_RAVEN, name: "Cold Storage", bgm: "Muelle",
                 events: almacen_raven_events)
save_gate(ALMACEN_RAVEN, gate_frames("work/blocks/almacen_raven_blocks.json", RP["gate_cells"]))   # la puerta 7 (MGGate)
