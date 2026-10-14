# Eventos del laboratorio de Otacon (mapa 96; MGS1 cap. 9-10). Las casillas salen de work/blocks/lab_points.json (python3 tools/blocks/lab_blocks.py).
# De momento: la salida al pasillo de los muertos del B2 y los objetos (como en MGS1: racion en la salita, municion -> Poke Ball). La escena del
# Ninja y la de Otacon, mas adelante
require_relative "evlib"
require_relative "hangar_events"          # item_ball
require_relative "almacen_events"         # NUKE_B2
require "json"
LAB = 96
LP = JSON.parse(File.read("work/blocks/lab_points.json"))
LAB_B2_DOOR = JSON.parse(File.read("work/blocks/almacen_b2_points.json"))["doors"]["lab"]   # la puerta del laboratorio en el B2 (x, pie)

def lab_events
  ev = {}
  LP["exit"].each_with_index do |(x, y), i|                      # salida como en Pokemon: pulsando abajo desde el felpudo, a la puerta del B2
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit NUKE_B2, LAB_B2_DOOR[0], LAB_B2_DOOR[1] + 1, 2 })])
  end
  ev[10] = item_ball(10, *LP["items"]["ration"], ":SUPERPOTION", 1)              # racion, en la salita de cristal
  LP["items"]["ammo"].each_with_index { |(x, y), k| ev[11 + k] = item_ball(11 + k, x, y, ":POKEBALL", 2) }   # municion
  ev
end
