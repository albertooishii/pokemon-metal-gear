# El Canon (mapa 91, tileset 36), hecho con bloques (python3 tools/blocks/canon_blocks.py). Uso: ruby tools/canon.rb
# (despues de tools/carga.rb)
require_relative "blocks/blocks_map"; require_relative "canon_events"
build_blocks_map(json: "work/blocks/canon_blocks.json", tileset_id: 36, map_id: CANON, name: "Shadow Moses Canyon", bgm: "Muelle", events: canon_events,
                 switches: { SW_RAVEN => "Canon: tanque de Raven vencido", SW_CANON_CAMS => "Canon: camaras encendidas (al volver)",
                            SW_RADIO => "Canon: charla por radio de Raven", SW_GUNNER_GONE => "Canon: el artillero ya no esta", SW_WH_DOOR => "Canon: puerta del almacen abierta" })
save_gate(CANON, WH_FRAMES)                                                    # la puerta del almacen (MGGate)
