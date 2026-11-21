# Eventos del Pasaje subterraneo (mapa 124; MGS1, cap. 22), de tools/blocks/pasaje_blocks.py (plano work/planos/pasaje_plano.py):
#   - Abajo, la puerta 7 desde dentro (su hueco): se sale pulsando abajo, al almacen de Raven, delante de su puerta 7 (que se cierra: MGGate).
#   - Arriba a la izquierda, la puerta 7 de la base subterranea: con la tarjeta 7, al pasillo largo (mapa 125, base_events.rb).
#   - Las dos trampillas del pasillo (trampillas.rb), la Racion y la municion del original (municion -> Ultra Ball, racion -> Hiperpocion).
#   - Salvajes que se ven por el mapa en vez de sus camaras con ametralladora (salvajes.rb; encounters.txt, de tools/pbs.rb).
require_relative "almacen_raven_events"
require_relative "torreB_events"          # carpa_events
PASAJE_CARPA = 131
PSP = JSON.parse(File.read("work/blocks/pasaje_points.json"))
PASAJE_TO_RAVEN = door_cols(PSP["exit"].map(&:first), RP["door7"].map(&:first))   # (cada columna de la salida con una de la puerta 7)

def pasaje_events
  ev = {}
  PSP["exit"].each_with_index do |(x, y), i|                         # la salida, por abajo: al almacen, delante de su puerta 7
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {
      script "MGGate.arrive(#{ALMACEN_RAVEN})"; door_exit ALMACEN_RAVEN, PASAJE_TO_RAVEN[x], RP["door7"][0][1] + 1, 2 })])
  end
  x, yb = PSP["door"]                                                 # la puerta 7 de la base (sus dos hojas): con la tarjeta 7, al pie del
  %w[door_b1_l door_b1_r].each_with_index do |g, i|                  #   pasillo largo (mapa 125, base_events.rb), por la misma columna
    use = cmds { if_else("pbMGKeycardLevel >= 7", proc { door_enter 125, 4 + i, 28, 8 },
                         proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 7." }) }
    ev[3 + i] = event(3 + i, "Puerta", x + i, yb, [page(graphic: g, dir: 2, list: use)])
  end
  ev[10] = item_ball(10, *PSP["ration"], ":HYPERPOTION")
  PSP["ammo"].each_with_index { |(ax, ay), i| ev[11 + i] = item_ball(11 + i, ax, ay, ":ULTRABALL", 2) }
  extra = JSON.parse(File.read("work/blocks/pasaje_blocks.json"))["extra"]
  id = 20
  PSP["traps"].each_with_index { |(tx, ty, tw, th), i| trapdoor(ev, id, tx, ty, tw, th, i, extra); id += tw * th }
  ev[30] = event(30, "Carpa medica", *PSP["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter PASAJE_CARPA, 4, 7, 8 })])
  ev
end
def pasaje_carpa_events = carpa_events(PASAJE, *PSP["tent"])
