# El Pasaje subterraneo (mapa 124, tileset 68; MGS1, tras el almacen de Raven), hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/pasaje_blocks.py). Uso: ruby tools/pasaje.rb (despues de ruby tools/almacen_raven.rb)
require_relative "blocks/blocks_map"; require_relative "pasaje_events"
build_blocks_map(json: "work/blocks/pasaje_blocks.json", tileset_id: 68, map_id: PASAJE, name: "Sewer Passage", bgm: "Almacen sur", events: pasaje_events,
                 switches: { SW_PASAJE_LAB_HINT => "Pasaje: pista de Otacon sobre la puerta 7 de la Cueva" })
build_blocks_map(json: "work/blocks/torreb_carpa_blocks.json", tileset_id: 52, map_id: PASAJE_CARPA, name: "Sewer Medical Tent", bgm: "Muelle", events: pasaje_carpa_events)
