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
  # la puerta del gas: dos hojas de cristal verdoso (door_gas.py), sin tarjeta; abierta, se quedan sobre el muro. La casilla de la derecha del hueco,
  # bloqueada con door_block hasta que se abre (el grafico va centrado entre las dos casillas: door_gas lleva el margen)
  gx, gy = AB2["doors"]["gas"]
  use = cmds { se "Door enter"; move(60, OPEN_LEAF); switch SW_B2_GAS_DOOR, true }
  leaf_door(ev, 60, gx, gy, "door_gas", SW_B2_GAS_DOOR, "Puerta", use, block_gap: 2, on_top: true)
  (0..2).each { |k| ev[63 + k] = event(63 + k, "Puerta", gx + 1, gy - k, [page(graphic: "door_block", dir: 2, list: use), page(switch: SW_B2_GAS_DOOR, through: true)]) }
  ev
end
