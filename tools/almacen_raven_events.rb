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
  # la pelea. La llegada (la primera vez; su D: visto): Raven sobre el monton de delante de la puerta, su Mamoswine abajo, los Pokemon cuervo
  # graznando; su charla (con nuestras palabras: el tanque del Canon, aqui lucha con su fuerza y la de Mamoswine, los cuervos esperan al que
  # caiga), salta al suelo y se van por el pasillo: el minijuego (MGRaven). Tras un GAME OVER, sin la charla. Con los seis golpes (su B), el
  # combate; ganado, su muerte: herido, el Jefe DARPA era Decoy Octopus, nada es lo que parece, la tarjeta de nivel 7, los Pokemon cuervo se
  # lo llevan; queda la MT89 Ida y vuelta. Y la cura del equipo (MGS1)
  arrival = proc {
    script "MGRaven.stage_arrival"; wait 10
    script "Pokemon.play_cry(:MURKROW, 0, 70, 95)"; wait 18; script "Pokemon.play_cry(:HONCHKROW, 0, 60, 90)"; wait 24
    say "Raven: Te esperaba, Snake. Los Pokémon cuervo me dijeron que vendrías."
    say "Snake: Raven... Creí que te habías quedado en el Cañón con tu tanque."
    say "Raven: Aquel tanque era un juguete. Aquí, entre el hielo, lucharé como mis antepasados: con mi propia fuerza... y con la de Mamoswine."
    say "Snake: ¿Y esos cuervos?"
    say "Raven: Ellos solo miran. Esperan para llevarse al que caiga hoy. Veremos a cuál de los dos eligen."
    say "Raven: ¡Basta de palabras! ¡Que empiece la caza!"
    script "MGRaven.leap"
  }
  death = proc {
    script "MGRaven.stage_death"; wait 30
    say "Raven: Ha sido una buena lucha, Snake... Tu espíritu es más fuerte que el mío."
    say "Raven: Antes de irme, escucha. El Jefe DARPA que viste en la celda... no era él. Era Decoy Octopus, de FOX-HOUND. Un maestro del disfraz."
    say "Snake: ¿Decoy Octopus? Entonces, el Jefe ya estaba muerto..."
    say "Raven: En esta isla nada es lo que parece. Ni siquiera Liquid conoce toda la verdad."
    say "Raven: Toma. Con esta tarjeta se abre la puerta de ahí detrás."
    script "pbReceiveItem(:KEYCARD7)"
    say "Raven: Ya están aquí. Los Pokémon cuervo vienen a por mí... Desde arriba, Snake, te estaré mirando."
    script "MGRaven.crows_take"; wait 20
    say "En el suelo, donde estaba Raven, ha quedado algo."
    script "pbReceiveItem(:TM89)"
    switch SW_RAVEN_DONE, true; script "MGVial.boss_heal"; self_switch "C", true
  }
  start = proc { script "MGRaven.start"; self_switch "A", true }
  ev[RAVEN_SCENE] = event(RAVEN_SCENE, "Pelea", 0, 0, [
    page(trigger: 3, list: cmds { instance_exec(&arrival); self_switch "D", true; instance_exec(&start) }),
    page(trigger: 3, self_sw: "D", list: cmds { instance_exec(&start) }),
    page(self_sw: "A"),
    page(trigger: 3, self_sw: "B", list: cmds {
      if_else('TrainerBattle.start(:RAVEN, "Raven")', proc { instance_exec(&death) }, proc { self_switch "A", false; self_switch "B", false })
    }),
    page(self_sw: "C"),
    page(switch: SW_RAVEN_DONE)])
  ev
end
