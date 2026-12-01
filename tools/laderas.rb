# Las laderas altas de la isla Akun (posjuego, isla de Mewtwo, piso 4 de 5: docs/isla_mewtwo.md), mapa 140, tileset 83, hechas con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/laderas_blocks.py; boceto work/planos/laderas_plano.py, rehechas en grande: el autor). Musica,
# salvajes (hielo y montana) y fondo de combate (el del campo nevado), del autor; su ficha y sus salvajes, en tools/pbs.rb. Por la boca del
# risco de abajo a la izquierda, a los tuneles de lava (tools/tuneles.rb). El lago helado, con su puzle: su objeto, en el hielo (lake_item).
# La Roca Hielo (Flags = IceRock), en su santuario; el vapor de la poza tibia y de las fumarolas, fumarolas.rb.
# Arriba, el camino a la cima: al crater (tools/crater.rb). Los soldados de la unidad del Presidente y su jefe, Hardwick,
# delante del camino a la cima (tools/unidad_events.rb). Por hacer (docs/isla_mewtwo.md): la gruta de hielo (el pasadizo, grotto).
# Uso: ruby tools/laderas.rb (despues de los bloques del crater; despues, ruby tools/tuneles.rb y ruby tools/crater.rb, que llevan aqui)
require_relative "unidad_events"
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball
require_relative "torreB_events"                                    # carpa_events (la carpa medica por dentro)
require_relative "carpas_unidad_events"                             # la de mando y el barracon por dentro

LADERAS = 140
LADERAS_CARPA = 143                                                  # la carpa medica del campamento de la unidad, por dentro (la de la derecha)
LADERAS_MANDO, LADERAS_BARRACON = 144, 145                           # la de mando (la del medio) y el barracon (la de la izquierda)
LADERAS_PTS = JSON.parse(File.read("work/blocks/laderas_points.json"))

def laderas_events
  ev = {}
  ev[1] = item_ball(1, *LADERAS_PTS["items"][0], ":NEVERMELTICE")          # (entre los cristales de hielo, delante de la gruta)
  ev[2] = item_ball(2, *LADERAS_PTS["lake_item"], ":ICESTONE")              # (en medio del lago helado: su puzle)
  north = JSON.parse(File.read("work/blocks/tuneles_points.json"))["north"]
  LADERAS_PTS["tunnel"].each_with_index do |(x, y), i|                     # (la boca del risco: baja a los tuneles, delante de su boca de luz)
    ev[3 + i] = event(3 + i, "A los tuneles", x, y, [page(trigger: 1, list: cmds { transfer 139, north[i][0], north[i][1] + 1, 2 })])
  end
  ev[5] = item_ball(5, *LADERAS_PTS["items"][1], ":MYSTICWATER")           # (pasado el puente, junto al arroyo tibio)
  ev[6] = item_ball(6, *LADERAS_PTS["items"][2], ":MAXREVIVE")             # (en la explanada del jefe)
  ev[7] = item_ball(7, *LADERAS_PTS["islet_item"], ":RARECANDY")            # (en el islote de la poza tibia: solo se llega surfeando)
  # (el camino sube al crater sin carga: unidos en tools/crater.rb)
  ev.merge!(unit_soldiers(140))   # (los soldados de la unidad del Presidente: tools/unidad_events.rb)
  mx, my = LADERAS_PTS["tents"][2]                                         # (la carpa medica del campamento, la de la derecha: el autor; se entra
  ev[60] = event(60, "Carpa medica", mx, my, [page(dir: 8, trigger: 1, list: cmds { door_enter LADERAS_CARPA, 4, 7, 8 })])   #  chocando con su puerta)
  [[61, 0, "Barracon", LADERAS_BARRACON], [62, 1, "Carpa de mando", LADERAS_MANDO]].each do |id, k, name, to|   # (y en las otras dos, igual)
    tx, ty = LADERAS_PTS["tents"][k]
    ev[id] = event(id, name, tx, ty, [page(dir: 8, trigger: 1, list: cmds { door_enter to, 4, 7, 8 })])
  end
  bx, by = LADERAS_PTS["north"][1][0], LADERAS_PTS["boss"][1] - 2                 # (su jefe, Hardwick: al pie de la escalera a la cima, en medio)
  ev.merge!(unit_boss(140, [bx, by], [LADERAS_PTS["boss"][0] - 9, LADERAS_PTS["boss"][0] + 10, 11]))
  ev
end

# el vapor de la poza tibia y de las fumarolas (fumarolas.rb): en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]}, con los de otros mapas)
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[LADERAS] = LADERAS_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

build_blocks_map(json: "work/blocks/laderas_blocks.json", tileset_id: 83, map_id: LADERAS, name: "Akun Island Slopes", bgm: "Islands",
                 bgs: ["Viento helado", 45], events: laderas_events)
# la carpa medica por dentro (como la de la costa: la de la Torre B, con catre, PC y su Chansey; sin el Vial extra)
build_blocks_map(json: "work/blocks/torreb_carpa_blocks.json", tileset_id: 52, map_id: LADERAS_CARPA, name: "Akun Slopes Medical Tent", bgm: "Muelle",
                 events: carpa_events(LADERAS, *LADERAS_PTS["tents"][2], vial: false))
# la de mando y el barracon por dentro (tools/carpas_unidad_events.rb)
build_blocks_map(json: "work/blocks/carpa_mando_blocks.json", tileset_id: 85, map_id: LADERAS_MANDO, name: "Akun Slopes Command Tent", bgm: "Muelle",
                 events: mando_events(LADERAS, *LADERAS_PTS["tents"][1]))
build_blocks_map(json: "work/blocks/carpa_barracon_blocks.json", tileset_id: 86, map_id: LADERAS_BARRACON, name: "Akun Slopes Barracks", bgm: "Muelle",
                 events: barracon_events(LADERAS, *LADERAS_PTS["tents"][0]))
