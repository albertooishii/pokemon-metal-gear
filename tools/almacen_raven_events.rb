# Eventos del almacen frigorifico de Vulcan Raven (mapa 122; MGS1, cap. 21), de tools/blocks/almacen_raven_blocks.py:
#   - Abajo, la puerta 6 desde dentro (su hueco): se sale pulsando abajo, al piso 3 del montacargas (su corredera, abierta, se cierra tras el).
#   - Arriba, la puerta 7 (la corredera helada, MGGate): de nivel 7, la tarjeta que da Raven al morir; cerrada hasta que exista lo de detras.
#   - Los objetos del original (municion -> Ultra Ball, raciones -> Hiperpocion). Los C4, la llegada de Raven, su minijuego y su combate,
#     por hacer (boceto: work/planos/almacen_raven_plano.py).
require_relative "montacargas_events"
RP = JSON.parse(File.read("work/blocks/almacen_raven_points.json"))
RAVEN_EV, RAVEN_SCENE, RAVEN_STAND, RAVEN_MATE = 30, 31, 32, 33   # (los de raven.rb: MGRaven)
SW_RAVEN_DONE = 236                                       # Raven, vencido
RAVEN_TO_MONTA = door_cols(RP["door6"].map(&:first), MP["p3"]["door"].map(&:first))   # (cada columna de la puerta 6 con la del piso 3)

def almacen_raven_events
  ev = {}
  RP["door6"].each_with_index do |(x, y), i|                     # la puerta 6: al piso 3, por la misma columna, delante de su corredera
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {
      script "MGGate.arrive(#{MONTA3})"; door_exit MONTA3, RAVEN_TO_MONTA[x], MP["p3"]["door"][0][1] + 1, 2 })])
  end
  closed = cmds { se "MGS doorbuzz"; say "La compuerta está cerrada. Hace falta una tarjeta de nivel 7." }
  (RP["door7"] + [RP["reader7"]]).each_with_index do |(x, y), i|   # la puerta 7 y su lector
    ev[20 + i] = event(20 + i, "Puerta", x, y, [page(list: closed)])
  end
  [[10, 9, 5, ":ULTRABALL", 2], [11, 3, 13, ":ULTRABALL", 2], [12, 44, 13, ":ULTRABALL", 2],   # (MGS1: municion y raciones, donde
   [13, 3, 29, ":ULTRABALL", 2], [14, 44, 29, ":ULTRABALL", 2],                               #   estan alli)
   [15, 44, 5, ":HYPERPOTION", 1], [16, 39, 21, ":HYPERPOTION", 1]].each { |id, x, y, item, n| ev[id] = item_ball(id, x, y, item, n) }
  # Raven (MGRaven, raven.rb: el minijuego) y quien hace de Snake mientras se maneja al Pokemon electrico (MGPokeRun)
  ev[RAVEN_EV] = event(RAVEN_EV, "Raven", 24, 5, [page(graphic: "raven", dir: 2), page(switch: SW_RAVEN_DONE)])
  ev[RAVEN_STAND] = event(RAVEN_STAND, "Snake", 0, 0, [page(through: true)])
  ev[RAVEN_MATE] = event(RAVEN_MATE, "Mamoswine", 25, 5, [page(graphic: "Followers/MAMOSWINE", dir: 2, through: true), page(switch: SW_RAVEN_DONE)])   # (su ametralladora)
  # la pelea: al llegar, el minijuego (su llegada de MGS1, por hacer); con los seis golpes (su B), el combate; ganado, curado (MGS1)
  ev[RAVEN_SCENE] = event(RAVEN_SCENE, "Pelea", 0, 0, [
    page(trigger: 3, list: cmds { script "MGRaven.start"; self_switch "A", true }),
    page(self_sw: "A"),
    page(trigger: 3, self_sw: "B", list: cmds {
      if_else('TrainerBattle.start(:RAVEN, "Raven")', proc {
        switch SW_RAVEN_DONE, true; script "MGVial.boss_heal"; self_switch "C", true
      }, proc { self_switch "A", false; self_switch "B", false })
    }),
    page(self_sw: "C"),
    page(switch: SW_RAVEN_DONE)])
  ev
end
