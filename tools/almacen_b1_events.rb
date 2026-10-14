# Eventos del almacen de cabezas nucleares B1, las oficinas (mapa 94; MGS1 cap. 8, docs/sotanos_almacen.md). Las casillas salen de
# work/blocks/almacen_b1_points.json (python3 tools/blocks/almacen_b1_blocks.py): el ascensor (cabina en ascensor.rb, CABINS => x0, y0 = 18, 9),
# las puertas (aseos de acero sin llave, cristal con tarjeta en las salas y la 5, al Comandante), los dos soldados, los objetos, el
# Electrizador (donde el Nikita) y el punto de descanso (docs/descansos.md).
require_relative "evlib"
require_relative "hangar_events"          # lift_events, leaf_door, card_door, item_ball
require_relative "dock_events"            # guard, look_after
require_relative "almacen_events"         # NUKE_B1
require "json"
SW_B1O_GLASS = 159                                               # 159-163: las cinco puertas de cristal de las salas, abiertas
SW_B1O_MEN, SW_B1O_WOMEN = 164, 165                              # las puertas de los aseos, abiertas
SW_B1O_MERYL = 166                                               # la vuelta al B1 tras el Ninja (Meryl disfrazada; lo activara esa escena, pendiente)
AB1 = JSON.parse(File.read("work/blocks/almacen_b1_points.json"))

def almacen_b1_events
  ev = {}
  lift_events(ev, [1, 2, 3, 4], 18, 9, [AB1["lift"][1][0] + 1, AB1["lift"][1][1]])   # cabina detras del muro de madera del pasillo elegante
  # las puertas de cristal de las salas (como las del B2: card_door, con su lector a la derecha; vista desde el minipasillo, la hoja abierta
  # se queda sobre el muro; desde dentro, se mete en el)
  AB1["glass"].each_with_index do |(x, yb, lv, inside), i|
    card_door(ev, 10 + 4 * i, x, yb, lv, SW_B1O_GLASS + i, 13 + 4 * i, graphic: inside ? "door_glass_in_#{lv}" : "door_glass_#{lv}", gap: 1, on_top: !inside)
  end
  # los aseos: puertas de acero de una hoja, sin llave (se cierran solas al pasar); el de senoras, cerrado del todo hasta la vuelta con Meryl
  [[30, "men", SW_B1O_MEN, nil], [31, "women", SW_B1O_WOMEN, SW_B1O_MERYL]].each do |id, k, sw, needs|
    x, yb = AB1["doors"][k]
    leaf_door(ev, id, x, yb, "door_b1", sw, "Puerta", cmds { se "Door enter"; move(id, OPEN_LEAF); switch sw, true }, block_gap: false, needs: needs)
  end
  # la puerta de nivel 5, al fondo de su pasillo: a la sala del Comandante (otro mapa, mas adelante); de momento, cerrada
  x5, y5, lv5 = AB1["doors"]["door5"]
  locked = cmds { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{lv5}." }
  [x5, x5 + 1, x5 + 2].each_with_index { |x, k| ev[32 + k] = event(32 + k, "Puerta", x, y5, [page(list: locked)]) }   # (las dos hojas y el lector)
  # los soldados (combate Pokemon, como en la 1F; de interior: variantes.rb): uno de ronda alrededor de las mesas de las oficinas (MGS1: el
  # unico de la planta) y, a la vuelta con Meryl, otro en el aseo de caballeros, meando: quieto delante del urinario del medio, de espaldas a la sala
  ev[40] = guard(40, 11, 23, "Oscar", 2, [:down] * 18 + look_after(:down) + [:right] * 15 + look_after(:right) + [:up] * 18 + look_after(:up) +
                                         [:left] * 15 + look_after(:left))
  ev[41] = guard(41, 3, 9, "Xray", 4, nil, switch: SW_B1O_MERYL)
  # objetos (en Pokemon: municion -> Poke Balls, racion -> Superpocion, medicina -> Cura Total, Diazepam -> Antiparalizador, aturdidora, la
  # suya)
  [[50, 6, 22, ":SUPERPOTION", 1],                                               # nivel 4
   [51, 7, 32, ":FULLHEAL", 1],                                                  # nivel 6
   [52, 6, 46, ":POKEBALL", 3], [53, 7, 44, ":PARALYZEHEAL", 1],               # nivel 5 de la izquierda (el descanso)
   [54, 34, 27, ":POKEBALL", 2],                                                 # nivel 3
   [55, 30, 38, ":POKEBALL", 2], [56, 33, 40, ":SUPERPOTION", 1],             # nivel 5 de la derecha
   [57, 34, 21, ":STUNGRENADE", 1],                                              # junto a la libreria de encima de la sala de nivel 3 (MGS1)
   [58, 25, 35, ":POKEBALL", 2]                                                  # en las oficinas, junto a las mesas
  ].each { |id, x, y, it, q| ev[id] = item_ball(id, x, y, it, q) }
  # el Electrizador, en un maletin (donde la caja del Nikita, en la sala de nivel 3): con el, cualquier Pokemon aguanta el suelo electrificado
  # del B2 (electrico.rb)
  ev[62] = chest(62, 8, 22, NUKE_B1, ":CARDBOARDBOXB"); ev[63] = chest_side(63, 7, 22, NUKE_B1, 62)   # la Caja de carton B, en la de nivel 4 (MGS1)
  ev[60] = chest(60, 31, 26, NUKE_B1, ":ELECTIRIZER"); ev[61] = chest_side(61, 30, 26, NUKE_B1, 60)
  # punto de descanso (docs/descansos.md), en la sala de nivel 5 de la izquierda, antes del Comandante: el PC de los Centros, el catre y un
  # Vial extra en una Poke Ball (+1 carga: MGVial.extra)
  px, py = AB1["pc"]; cx, cy = AB1["cot"]
  ev[70] = event(70, "PC", px, py, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })])
  [[71, cy], [72, cy + 1]].each { |id, y| ev[id] = event(id, "Catre", cx, y, [page(list: cmds { script "MGVial.rest" })]) }
  ev[73] = event(73, "Item", 4, 46, [page(graphic: "Object ball", list: cmds { script "MGVial.extra"; self_switch "A", true }), page(self_sw: "A")])
  ev
end
