# Eventos del almacen de cabezas nucleares B2, el laboratorio (mapa 95; MGS1 cap. 8, docs/sotanos_almacen.md). Las casillas salen de
# work/blocks/almacen_b2_points.json (python3 tools/blocks/almacen_b2_blocks.py). De momento solo el escenario: el ascensor, el de
# siempre (hangar_events.rb: lift_events; cabina en ascensor.rb, CABINS => x0, y0 = 27, 5).
require_relative "evlib"
require_relative "hangar_events"          # lift_events()
require_relative "almacen_events"         # NUKE_B2
require "json"
SW_B2_GLASS = 145                                                # 145-151: las siete puertas de cristal abiertas
SW_B2_GAS_DOOR = 153                                             # la puerta del gas (de la camara estanca al pasillo electrificado), abierta
SW_B2_POWER_OFF = 144                                            # la llave de alto voltaje destruida: el suelo electrificado ya no tiene corriente (electrico.rb)
AB2 = JSON.parse(File.read("work/blocks/almacen_b2_points.json"))

def almacen_b2_events
  ev = {}
  lift_events(ev, [1, 2, 3, 4], 27, 5, [AB2["lift"][1][0] + 1, 9])           # cabina detras del muro del fondo de la camara estanca
  # las puertas de cristal de las oficinas (docs/sotanos_almacen.md): con tarjeta, como las del B1 (card_door); la hoja (door_glass.py) se abre
  # y, vista desde el pasillo, se queda sobre el muro; vista desde dentro (inside) se mete en el muro. Un interruptor por puerta
  AB2["glass"].each_with_index do |(x, yb, lv, inside), i|
    card_door(ev, 10 + 4 * i, x, yb, lv, SW_B2_GLASS + i, 13 + 4 * i, graphic: inside ? "door_glass_in_#{lv}" : "door_glass_#{lv}", gap: 1, on_top: !inside)   # (abierta, la hoja queda sobre el muro)
  end
  # objetos (como en MGS1, en Pokemon: lo que se gasta, en Poke Ball): municion -> Poke Balls, granadas y C4 -> Super Ball / Ultra Ball,
  # armadura -> Chaleco Asalto, racion -> Superpocion, aturdidoras y chaff, las suyas. Las gafas de vision nocturna y la mascara de gas, pendientes
  [[70, 20, 29, ":POKEBALL", 3], [71, 22, 29, ":POKEBALL", 3],                                    # municion (nivel 4)
   [72, 20, 35, ":GREATBALL", 2], [73, 22, 35, ":GREATBALL", 2], [74, 18, 36, ":ULTRABALL", 1],   # granadas y C4 (nivel 4)
   [75, 20, 44, ":ASSAULTVEST", 1],                                                              # armadura (nivel 6)
   [76, 40, 26, ":SUPERPOTION", 1], [77, 40, 35, ":STUNGRENADE", 2],                              # racion (nivel 1) y aturdidoras (nivel 4)
   [78, 13, 12, ":SUPERPOTION", 1], [79, 20, 10, ":CHAFFGRENADE", 1],                             # racion y chaff, en la sala del generador
   [80, 44, 21, ":CHAFFGRENADE", 1], [81, 51, 27, ":POKEBALL", 3]                                 # chaff junto a la puerta 4 y municion, en el pasillo de los muertos
  ].each { |id, x, y, it, q| ev[id] = item_ball(id, x, y, it, q) }
  # y en maletines (objetos clave): las gafas de vision nocturna (nivel 4, la primera de la izquierda) y la mascara de gas (nivel 3, la de abajo a la derecha)
  ev[82] = chest(82, 21, 20, NUKE_B2, ":NIGHTVISIONGOGGLES", "chest_goggles"); ev[83] = chest_side(83, 20, 20, NUKE_B2, 82)
  ev[84] = chest(84, 41, 44, NUKE_B2, ":GASMASK"); ev[85] = chest_side(85, 40, 44, NUKE_B2, 84)
  # los soldados muertos del pasillo (el Ninja), tirados en su sangre
  [[90, 37, 21, 1], [91, 46, 21, 2], [92, 53, 23, 4], [93, 48, 26, 3], [94, 51, 29, 1]].each do |id, x, y, v|   # (genome_dead.py: con el traje de gas, tirados (1, 2)
    next if !File.exist?("game/Graphics/Characters/genome_dead_#{v}.png")                                          #   o sentados contra la pared (3, 4); los aprobados)
    ev[id] = event(id, "Soldado muerto", x, y, [page(graphic: "genome_dead_#{v}", dir: 2)])
  end
  # la puerta del gas: dos hojas de cristal verdoso (door_gas.py), sin tarjeta; abierta, se quedan sobre el muro. La casilla de la derecha del hueco,
  # bloqueada con door_block hasta que se abre (el grafico va centrado entre las dos casillas: door_gas lleva el margen)
  gx, gy = AB2["doors"]["gas"]
  use = cmds { se "Door enter"; move(60, OPEN_LEAF); switch SW_B2_GAS_DOOR, true }
  leaf_door(ev, 60, gx, gy, "door_gas", SW_B2_GAS_DOOR, "Puerta", use, block_gap: 2, on_top: true)
  (0..2).each { |k| ev[63 + k] = event(63 + k, "Puerta", gx + 1, gy - k, [page(graphic: "door_block", dir: 2, list: use), page(switch: SW_B2_GAS_DOOR, through: true)]) }
  ev
end
