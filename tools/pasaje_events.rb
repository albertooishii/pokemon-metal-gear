# Eventos del Pasaje subterraneo (mapa 124; MGS1, cap. 22), de tools/blocks/pasaje_blocks.py (plano work/planos/pasaje_plano.py):
#   - Abajo, la puerta 7 desde dentro (su hueco): se sale pulsando abajo, al almacen de Raven, delante de su puerta 7 (que se cierra: MGGate).
#   - Arriba a la izquierda, la puerta 7 de la base subterranea: con la tarjeta 7, al pasillo largo (mapa 125, base_events.rb).
#   - Las dos trampillas del pasillo (trampillas.rb), la Racion y la municion del original (municion -> Ultra Ball, racion -> Hiperpocion).
#   - Salvajes que se ven por el mapa en vez de sus camaras con ametralladora (salvajes.rb; encounters.txt, de tools/pbs.rb).
require_relative "almacen_raven_events"
require_relative "torreB_events"          # carpa_events
PASAJE_CARPA = 131
SW_LAB_MEW = 245
SW_PASAJE_LAB_HINT = 263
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
    use = cmds { if_else("pbMGKeycardLevel >= 7 && $game_switches[#{SW_LAB_MEW}]", proc { door_open([3, 4]) },   # (las dos hojas; se entra andando
                         proc { if_else("pbMGKeycardLevel >= 7", proc {                                          #   hacia ella; sellada hasta liberar a Mew)
                           se "MGS doorbuzz"; say "La puerta no responde a la tarjeta: está sellada."
                           whisper "Snake", "Otacon aún no ha podido abrirla... Primero, el laboratorio de la Cueva."
                         }, proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 7." }) }) }
    ev[3 + i] = event(3 + i, "Puerta", x + i, yb, door_pages(g, use, cmds { door_pass([3, 4], [125, 4 + i, 28, 8]) }))
  end
  ev[10] = item_ball(10, *PSP["ration"], ":HYPERPOTION")
  ev[15] = item_ball(15, 26, 16, ":MYSTICWATER")                    # Agua Mistica: al fondo del pasillo de en medio (antes en el Muelle, el tutorial)
  PSP["ammo"].each_with_index { |(ax, ay), i| ev[11 + i] = item_ball(11 + i, ax, ay, ":ULTRABALL", 2) }
  extra = JSON.parse(File.read("work/blocks/pasaje_blocks.json"))["extra"]
  id = 20
  PSP["traps"].each_with_index { |(tx, ty, tw, th), i| trapdoor(ev, id, tx, ty, tw, th, i, extra); id += tw * th }
  # dos soldados de ronda, como en Twin Snakes (el autor): uno por el rellano de abajo y otro cruzando el puente de arriba, de lado a lado
  ev[32] = guard(32, 5, 16, "Sierra 2", 6, [:right] * 21 + look_after(:right) + [:left] * 21 + look_after(:left))
  ev[33] = guard(33, 23, 5, "Tango 2", 4, [:left] * 17 + look_after(:left) + [:right] * 17 + look_after(:right))
  ev[30] = event(30, "Carpa medica", *PSP["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter PASAJE_CARPA, 4, 7, 8 })])
  ev[31] = event(31, "Llamada: laboratorio secreto", 0, 0, [
    page,
    page(trigger: 3, switch: SW_RAVEN_DONE, list: cmds {
      if_else("!$game_switches[#{SW_LAB_MEW}]", proc {
        wait 15
        script 'MGCodec.call(:otacon, "141.12")'
        say "Otacon: Snake, un momento. Al revisar los planos antiguos de ArmsTech he visto una entrada que no figura en los archivos actuales."
        say "Otacon: ¿Recuerdas la puerta de nivel 7 que había en la Cueva, antes de salir al pasillo de Wolf? Detrás hay un laboratorio sellado desde hace décadas."
        say "Otacon: Y no es todo: según los registros, Liquid bajaba allí cada noche... y se llevó algo. Un Pokémon creado como arma. Lo llaman Mewtwo."
        say "Snake: ¿Un Pokémon creado como arma?"
        say "Otacon: Si Liquid lo lleva consigo, ningún Pokémon normal podrá pararlo. Pero allí abajo sigue el original del que lo copiaron: Mew."
        say "Otacon: Además, Liquid ha sellado la puerta de la base. Necesito tiempo para abrirla. Mientras tanto, vuelve a la Cueva con la tarjeta 7."
        say "Snake: Entendido."
        script "MGCodec.close"
      }, proc {})
      switch SW_PASAJE_LAB_HINT, true
    }),
    page(switch: SW_PASAJE_LAB_HINT)
  ])
  ev
end
def pasaje_carpa_events = carpa_events(PASAJE, *PSP["tent"])
