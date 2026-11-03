# El Pasillo subterraneo (mapa 99, tileset 44), hecho con bloques (python3 tools/blocks/pasillo_blocks.py), y su pasarela 2F
# (Data/mg_bridges.rxdata, puentes.rb). Uso: ruby tools/pasillo.rb (despues de tools/cueva.rb)
require_relative "blocks/blocks_map"; require_relative "pasillo_events"
build_blocks_map(json: "work/blocks/pasillo_blocks.json", tileset_id: 44, map_id: PASILLO, name: "Underground Passage", bgm: "", bgs: ["Viento helado", 60],   # (sin musica: el viento, mas fuerte)
                 events: pasillo_events, switches: { SW_PASS_DOOR6 => "Pasillo: puerta 6 abierta", SW_PASS_CROSS => "Pasillo: Meryl cruza el campo de minas",
                                                     SW_PASS_SHOT => "Pasillo: Meryl herida (Wolf vigila)", SW_PASS_SCOPE => "Pasillo: Telescopio conseguido",
                                                     SW_PASS_STARTED => "Pasillo: duelo con Wolf empezado",
                                                     SW_PASS_DUEL => "Pasillo: duelo con Wolf ganado", SW_PASS_CAPTURED => "Pasillo: Snake capturado (emboscada)" })
save_tile_swaps(PASILLO, [[SW_PASS_SHOT, PP["blood"]], [SW_PASS_DUEL, PP["wolf_blood"]]])   # la sangre de Meryl, herida, y la de Wolf (MGTiles)
save_bridges(PASILLO, { upper: PP["upper"], arrive: PP["upper"], top: PP["stairs_top"], bottom: PP["stairs_bottom"] })
