# El campo nevado (mapa 110, tileset 55), hecho con bloques (python3 tools/blocks/campo_blocks.py): fuera, de noche, con la nieve y el viento
# helado (map_metadata). Uso: ruby tools/campo.rb (despues de tools/torreB.rb)
require_relative "blocks/blocks_map"; require_relative "campo_events"
build_blocks_map(json: "work/blocks/campo_blocks.json", tileset_id: 55, map_id: CAMPO, name: "Snowfield", bgm: "", bgs: ["Viento helado", 60], events: campo_events,
                 switches: { SW_HUNT => "Campo nevado: la caza de Wolf (escena de entrada vista)", SW_WOLF_DONE => "Campo nevado: Wolf vencida y su muerte vista" })
