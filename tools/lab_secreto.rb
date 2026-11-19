# El laboratorio secreto (mapa 123, tileset 67; zona nuestra, tras la puerta de nivel 7 de la Cueva), hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/lab_secreto_blocks.py). Uso: ruby tools/lab_secreto.rb
require_relative "blocks/blocks_map"; require_relative "lab_secreto_events"; require "fileutils"
# los investigadores de la vision de Mew, del kit Essentials-BW (los de bata: BW066 y BW067)
{ "BW066" => "cientifico_bw", "BW067" => "cientifica_bw" }.each { |f, n| FileUtils.cp("referencias/essentials_bw/#{f}.png", "game/Graphics/Characters/#{n}.png") }
build_blocks_map(json: "work/blocks/lab_secreto_blocks.json", tileset_id: 67, map_id: LAB_SECRETO, name: "Secret Lab", bgm: "Muelle", events: lab_secreto_events,
                 switches: { SW_LAB_DITTO => "Lab: el Ditto te sigue", SW_LAB_SCAN => "Lab: puerta blindada abierta", SW_LAB_VISION => "Lab: vision de Mew",
                             SW_LAB_MEW => "Lab: Mew, liberado", SW_LAB_MEGA => "Lab: sala de las megapiedras abierta",
                             SW_LAB_FOREST => "Lab: la vision, en el bosque", SW_LAB_BACK => "Lab: de vuelta de la vision",
                             SW_LAB_AIRLOCK => "Lab: la esclusa, abierta", SW_LAB_FREE => "Lab: los Ditto, escapados",
                             SW_LAB_MEWSEEN => "Lab: Mew, visto (se transforma)" })
save_tile_swaps(LAB_SECRETO, [[SW_LAB_FREE, INV_BROKEN], [SW_LAB_MEW, MEW_EMPTY]])   # (al montar el mapa, MGTiles: los tanques de la sala de investigacion,
#                                                                       rotos, y el de Mew, vacio una vez liberado)
