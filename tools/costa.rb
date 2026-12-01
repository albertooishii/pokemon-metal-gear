# La costa de la isla Akun (posjuego, isla de Mewtwo, piso 1 de 5: docs/isla_mewtwo.md), mapa 137, tileset 80, hecha con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/costa_blocks.py). Su nombre, la musica y los salvajes (de costa y volcan), del autor; su
# ficha (nombre, fondo de combate) y sus salvajes, en tools/pbs.rb.
# Por arriba, el sendero al bosque (tools/bosque.rb). Se llega con "Pedir recogida" (MGFulton.explain, pausa.rb: a COSTA_PTS["arrive"]; tools/pbs.rb,
# FLY). Por hacer (docs/isla_mewtwo.md): los soldados de la unidad del Presidente, la cueva marina (pasadizo reservado) y su fondo de combate.
# Uso: ruby tools/costa.rb
require_relative "unidad_events"
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball
require_relative "torreB_events"                                    # carpa_events (la carpa medica por dentro)

COSTA = 137
COSTA_PTS = JSON.parse(File.read("work/blocks/costa_points.json"))

def costa_events
  ev = {}
  ev[1] = item_ball(1, *COSTA_PTS["ledge_item"], ":MAXREVIVE")             # (al final de la cornisa)
  ev[2] = item_ball(2, *COSTA_PTS["wreck_item"], ":BIGPEARL")              # (junto a los restos del barco)
  forest = JSON.parse(File.read("work/blocks/bosque_points.json"))["exit_costa"]
  cs, bs = map_size("work/blocks/costa_blocks.json"), map_size("work/blocks/bosque_blocks.json")
  COSTA_PTS["exit"].each_with_index do |(x, y), i|                          # (el sendero: sube al bosque, al pie de su bajada; los dos, lejos
    fx, fy = edge_safe(*forest[i], bs)                                      #  del borde: edge_safe, evlib.rb)
    ev[3 + i] = event(3 + i, "Al bosque", *edge_safe(x, y, cs), [page(trigger: 1, list: cmds { transfer 138, fx, fy - 1, 8 })])
  end
  ev.merge!(unit_soldiers(137, COSTA_PTS["soldiers"], COSTA_PTS["arrive"]))   # (los soldados de la unidad del Presidente: tools/unidad_events.rb)
  # el vater portatil de Johnny (el autor): su caseta de cana con el sentado dentro (tools/caseta_johnny.py), y su tienda de placas
  # y la de dinero del posjuego (MGTags.shop, tienda.rb); se le habla desde delante de las dos casillas (la de la derecha, sin dibujo, abre lo mismo)
  jx, jy = COSTA_PTS["johnny_wc"]
  ev[20] = event(20, "Johnny offset(16,2)", jx, jy, [page(graphic: "caseta_johnny", dir: 2, dir_fix: true, list: cmds { script "MGTags.shop" })])
  ev[21] = event(21, "Johnny", jx + 1, jy, [page(graphic: "door_block", dir: 2, list: cmds { script "MGTags.shop" })])
  ev[22] = event(22, "Carpa medica", *COSTA_PTS["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter COSTA_CARPA, 4, 7, 8 })])   # (la carpa
  ev                                                                                                                                   #   medica de la unidad)
end

# la carpa medica por dentro (el autor: como las demas, la de la Torre B, con catre, PC y Chansey; sin el Vial extra, que es de los descansos de la historia)
COSTA_CARPA = 142
build_blocks_map(json: "work/blocks/torreb_carpa_blocks.json", tileset_id: 52, map_id: COSTA_CARPA, name: "Akun Medical Tent", bgm: "Muelle",
                 events: carpa_events(COSTA, *COSTA_PTS["tent"], vial: false))
build_blocks_map(json: "work/blocks/costa_blocks.json", tileset_id: 80, map_id: COSTA, name: "Akun Island Coast", bgm: "Islands",
                 events: costa_events)
