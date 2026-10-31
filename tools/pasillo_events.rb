# Eventos del Pasillo subterraneo (mapa 99; MGS1, cap. 13). Plano: work/planos/pasillo_plano.py; bloques: tools/blocks/pasillo_blocks.py.
# De momento solo el escenario: la salida a la Cueva por la puerta 5 (su compuerta, abierta, se cierra tras Snake: MGGate) y la puerta 6
# de la Torre de comunicaciones A, de tarjeta de nivel 6, cerrada. La escena de Meryl en el campo de minas, el duelo con Wolf y los
# objetos, mas adelante (docs/diseno_pendiente.md).
require_relative "evlib"
require_relative "hangar_events"          # card_door
require_relative "cueva_events"           # CUEVA, CVP, PASILLO, PP, CAVE_TO_PASS
SW_PASS_DOOR6 = 182                       # la puerta 6 (Torre de comunicaciones A), abierta

def pasillo_events
  ev = {}
  to_cave = CAVE_TO_PASS.invert
  PP["exit"].each_with_index do |(x, y), i|                      # a la Cueva: pulsando abajo desde el felpudo, por la misma columna
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {
      script "MGGate.arrive(#{CUEVA})"; door_exit CUEVA, to_cave[x], CVP["north"][0][1] + 1, 2
    })])
  end
  dx, dy = PP["door6"]
  card_door(ev, 3, dx, dy, 6, SW_PASS_DOOR6, 4)                  # la puerta 6 (y su lector)
  ev
end
