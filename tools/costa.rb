# La costa de la isla Akun (posjuego, isla de Mewtwo, piso 1 de 5: docs/isla_mewtwo.md), mapa 137, tileset 80, hecha con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/costa_blocks.py). Su nombre, la musica y los salvajes (de costa y volcan), del autor; su
# ficha (nombre, fondo de combate) y sus salvajes, en tools/pbs.rb.
# Por hacer (docs/isla_mewtwo.md): la llegada con "Pedir recogida" (la isla en el mapa de la region), el sendero al bosque (el piso 2, aun sin
# mapa), los soldados de la unidad del Presidente, la cueva marina (pasadizo reservado) y su fondo de combate propio.
# Uso: ruby tools/costa.rb
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

COSTA = 137
COSTA_PTS = JSON.parse(File.read("work/blocks/costa_points.json"))

def costa_events
  ev = {}
  ev[1] = item_ball(1, *COSTA_PTS["ledge_item"], ":MAXREVIVE")             # (al final de la cornisa)
  ev[2] = item_ball(2, *COSTA_PTS["wreck_item"], ":BIGPEARL")              # (junto a los restos del barco)
  ev
end

build_blocks_map(json: "work/blocks/costa_blocks.json", tileset_id: 80, map_id: COSTA, name: "Akun Island Coast", bgm: "Islands",
                 events: costa_events)
