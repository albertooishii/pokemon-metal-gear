# El campo nevado (mapa 110, tileset 55), hecho con bloques (python3 tools/blocks/campo_blocks.py): fuera, de noche, con la nieve y el viento
# helado (map_metadata). Uso: ruby tools/campo.rb (despues de tools/torreB.rb)
require_relative "blocks/blocks_map"; require_relative "campo_events"
build_blocks_map(json: "work/blocks/campo_blocks.json", tileset_id: 55, map_id: CAMPO, name: "Snowfield", bgm: "", bgs: ["Viento helado", 60], events: campo_events,
                 switches: { SW_HUNT => "Campo nevado: la caza de Wolf (escena de entrada vista)", SW_WOLF_DONE => "Campo nevado: Wolf vencida y su muerte vista",
                             TRUCK_CARGO_C => "Camion: subido en el campo nevado (sin carga)" })
CASETAS.each_with_index do |(k, (map, *)), i|                     # las casetas por dentro (python3 tools/blocks/casetas_blocks.py)
  build_blocks_map(json: "work/blocks/caseta_#{k}_blocks.json", tileset_id: { "e" => 77, "f" => 78 }[k] || 56 + i, map_id: map, name: "Snowfield Hut #{k.upcase}", bgm: "",   # (la E y la F, el 77 y el 78: el 60 es del alto horno)
                   bgs: ["Viento helado", 25], events: caseta_events(k))
end
