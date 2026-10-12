# Eventos del almacen de cabezas nucleares B2, el laboratorio (mapa 95; MGS1 cap. 8, docs/sotanos_almacen.md). Las casillas salen de
# work/blocks/almacen_b2_points.json (python3 tools/blocks/almacen_b2_blocks.py). De momento solo el escenario: el ascensor, el de
# siempre (hangar_events.rb: lift_events; cabina en ascensor.rb, CABINS => x0, y0 = 27, 5).
require_relative "evlib"
require_relative "hangar_events"          # lift_events()
require_relative "almacen_events"         # NUKE_B2
require "json"
SW_B2_POWER_OFF = 144                                            # la llave de alto voltaje destruida: el suelo electrificado ya no tiene corriente (electrico.rb)
AB2 = JSON.parse(File.read("work/blocks/almacen_b2_points.json"))

def almacen_b2_events
  ev = {}
  lift_events(ev, [1, 2, 3, 4], 27, 5, [AB2["lift"][1][0] + 1, 9])           # cabina detras del muro del fondo de la camara estanca
  ev
end
