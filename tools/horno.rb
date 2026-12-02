# El alto horno (mapa 115, tileset 60) y el pasillo de escaleras de su entrada (mapa 116, tileset 61), hechos con bloques
# (python3 tools/blocks/horno_blocks.py), con su 2F (Data/mg_bridges.rxdata, puentes.rb). Uso: ruby tools/horno.rb (despues de
# tools/campo.rb; y despues, otra vez ruby tools/campo.rb no hace falta: su puerta 6 ya lleva aqui). Su musica, la del Muelle (el autor), y su sonido de fondo, el del horno (tools/calor_horno.py)
require_relative "blocks/blocks_map"; require_relative "horno_events"
build_blocks_map(json: "work/blocks/horno_blocks.json", tileset_id: 60, map_id: HORNO, name: "Blast Furnace", bgm: "Alto horno", bgs: ["Horno", 45], events: horno_events,
                 switches: { SW_HORNO_DOOR => "Alto horno: puerta del vapor abierta" })
save_bridges(HORNO, { upper: HOP["upper"], arrive: HOP["arrive"], top: HOP["top"], bottom: HOP["bottom"], decks: HOP["decks"] })
save_gate(HORNO, gate_frames("work/blocks/horno_blocks.json", HOP["gate_cells"]))   # la puerta del montacargas (MGGate)
build_blocks_map(json: "work/blocks/horno_pasillo_blocks.json", tileset_id: 61, map_id: HORNO_PASILLO, name: "Blast Furnace Stairs", bgm: "Alto horno",
                 events: horno_pasillo_events)
