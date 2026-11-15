# Eventos del montacargas (MGS1, cap. 21 "El espiritu del cuervo"; boceto aprobado: work/planos/montacargas_plano.py), de
# tools/blocks/montacargas_blocks.py. Lo de los ascensores (la barandilla, el viaje, la llegada) lo hace montacargas.rb (MGCargo):
#   - Piso 1 (117): se entra por la puerta corredera del alto horno (abajo). La primera vez el ascensor 1 no esta (Otacon: "No ha llegado
#     aun... tendras que esperar") y sube por el pozo al rato. Con A en su panel baja y, nada mas empezar, entran de un salto cuatro
#     soldados pesados (uno por la izquierda, otro por la derecha y dos por abajo: el autor).
#   - La bajada (118): la emboscada, dos combates dobles seguidos; en la del ascensor 2, los cuervos (Murkrow...) y la llamada de Miller.
#   - Piso 2 (119): llega el ascensor 1; el pasillo; la sala en U del ascensor 2, con Voltorb y Electrode enterrados (la Claymore del
#     original) y un objeto camuflado.
#   - Piso 3 (120): escarchado; la carpa medica del descanso de antes de Raven (dentro, el mapa 121: la de la Torre B) y la puerta 6 al
#     almacen de Raven (cerrada por ahora: su mapa aun no existe).
# Los dos montacargas van en los dos sentidos (mas adelante, con la llave PAL, se vuelve a subir).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, buried_voltorb, buried_item
require_relative "torreB_events"          # carpa_events
MONTA1, MONTA_BAJADA, MONTA2, MONTA3, MONTA_CARPA = 117, 118, 119, 120, 121
MP = JSON.parse(File.read("work/blocks/montacargas_points.json"))
SW_MONTA_AMBUSH = 233                     # los cuatro soldados del montacargas, vencidos
SW_MONTA_CROWS = 234                      # la bajada del ascensor 2, hecha (los cuervos y la llamada de Miller)

# el panel de un ascensor (sus dos casillas de abajo: se le da a A desde delante)
def cargo_panel(ev, id, x, y, list = nil, pages: nil)
  [x, x + 1].each_with_index { |cx, i| ev[id + i] = event(id + i, "Panel del montacargas", cx, y + 1, pages ? dup(pages) : [page(list: list)]) }
end

def monta1_events
  ev = {}
  MP["p1"]["exit"].each_with_index do |(x, y), i|                  # salida: la puerta corredera del alto horno (abierta: se cierra tras el)
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { script "MGGate.arrive(115)"; door_exit 115, 24 + x, 5, 2 })])
  end
  ev[10] = event(10, "Llegada", 0, 0, [page(trigger: 3, list: cmds {   # la primera vez: no ha llegado (MGS1, los textos del juego: cd1_radio.txt)
    wait 20
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: Si bajas en ese montacargas, acabarás llegando a la base subterránea de Metal Gear."
    say "Otacon: Está conectado para subir y bajar automáticamente entre el alto horno y la base subterránea de mantenimiento."
    say "Otacon: No ha llegado aún... tendrás que esperar."
    script "MGCodec.close; MGCargo.summon"                         # (sube por el pozo al rato: mientras, Snake se mueve)
    self_switch "A", true
  }), page(self_sw: "A")])
  ev[11] = item_ball(11, 2, 5, ":ULTRABALL", 2)                     # (MGS1: municion mientras se espera, a la izquierda)
  foes = { 20 => [[2, 4], [2, 10], [4, 0]], 21 => [[22, 4], [22, 10], [-4, 0]],   # los cuatro soldados: de donde entran, adonde corren y
           22 => [[11, 17], [8, 16], [0, -3]], 23 => [[13, 17], [16, 16], [0, -3]] }   #   el salto (por los lados, desde arriba; por abajo, por la
  foes.each_key { |id| ev[id] = event(id, "Soldado", 0, 0, [page(through: true)]) }   #   puerta del horno)
  ride = cmds { script "MGCargo.depart(1)" }
  ambush = cmds {                                                   # la primera vez: arranca y, nada mas empezar, entran de un salto
    script "MGCargo.depart(1, now: false)"
    script "$PokemonGlobal.mg_entrance = [#{MONTA1}, $game_player.x, $game_player.y, 8]"   # (si cae, aqui otra vez)
    foes.each { |id, ((x, y), *)| script "MGScene.show(#{id}, 'trainer_GENOMESOLDIER_pesado', #{x}, #{y}, #{y > 10 ? 8 : 2})" }
    foes.each { |id, (from, to, _)| move_nowait id, [:through_on, [:speed, 5]] + (from[1] < to[1] ? [:down] * (to[1] - from[1]) : [:up] * (from[1] - to[1])) +
                                                     (from[0] < to[0] ? [:right] * (to[0] - from[0]) : [:left] * (from[0] - to[0])) }
    wait_moves
    script "MGScene.alert(#{foes.keys.join(', ')})"; wait 16
    foes.each { |id, (_, _, (dx, dy))| move_nowait id, [[:jump, dx, dy], dx > 0 ? :turn_right : dx < 0 ? :turn_left : :turn_up] }
    wait_moves
    wait 10
    script "MGCargo.go"                                             # (y la bajada: alli, los combates)
  }
  cargo_panel(ev, 30, *MP["p1"]["console"], pages: [page(list: ambush), page(switch: SW_MONTA_AMBUSH, list: ride)])
  ev
end

def bajada_events
  ev = {}
  foes = [[1, 3, 10, 6], [2, 15, 10, 4], [3, 5, 13, 8], [4, 13, 13, 8]]   # los soldados, como cayeron en la plataforma (la del piso 1, 3 a la izquierda)
  foes.each { |id, *| ev[id] = event(id, "Soldado", 0, 0, [page(through: true)]) }
  nudge = { 1 => 12, 2 => -12, 3 => -12, 4 => 12 }
  battle = ->(a, b, na, nb, shout) {                                # un combate doble de pesados (si queda un Pokemon, 1 contra 2); perdido: GAME
    proc {                                                          #   OVER y otra vez desde el panel del piso 1
      script "MGTalkHop.hop(#{a})"; say "Soldado: #{shout}"
      script "MGTags.foes = [#{a}, #{b}].map { |i| $game_map.events[i] }; setBattleRule('1v2') if !pbCanDoubleBattle?"
      if_else("TrainerBattle.start(:GENOMESOLDIER, #{na.inspect}, :GENOMESOLDIER, #{nb.inspect})", proc {
        script [a, b].map { |i| "MGScene.down(#{i}, 'genome_down_pesado', #{nudge[i]})" }.join("; ")
        wait 30; script "MGScene.vanish([#{a}, #{b}], 0.8)"
      }, proc { script "MGGenome.battle = nil; MGTalkHop.reset; MGCargo.cancel"; exit_event })
    }
  }
  ev[10] = zone_call(10, "Emboscada", "MGCargo.lift == 1 && MGCargo.down? && !$game_switches[#{SW_MONTA_AMBUSH}]", cmds {
    foes.each { |id, x, y, d| script "MGScene.show(#{id}, 'trainer_GENOMESOLDIER_pesado', #{x}, #{y}, #{d})" }
    script "MGGenome.battle = 'pesado'"
    instance_exec(&battle.(1, 2, "Eco 2", "Foxtrot 2", "¡Ahí está! ¡No dejéis que llegue abajo!"))
    instance_exec(&battle.(3, 4, "Golf 2", "Hotel 2", "¡Aún quedamos nosotros!"))
    script "MGGenome.battle = nil; $game_switches[#{SW_MONTA_AMBUSH}] = true"
    self_switch "A", true
  })
  ev[11] = zone_call(11, "Llamada de Miller", "MGCargo.lift == 2 && MGCargo.down? && !$game_switches[#{SW_MONTA_CROWS}] && MGCargo.elapsed > 6", cmds {
    script 'MGCodec.call(:miller, "141.80")'                        # (MGS1, cap. 21: en la segunda bajada; los textos del juego: cd1_radio.txt)
    say "Miller: Tengo algo que decirle acerca de Naomi Hunter."
    say "Snake: ¿Qué pasa con ella?"
    say "Miller: ¿Es segura esta conversación?"
    say "Snake: Tranquilo. El monitor está apagado."
    say "Snake: ¿Qué pasa?"
    say "Miller: Yo estaba en el FBI también."
    say "Snake: No lo sabía. ¿Qué pretende decirme?"
    say "Miller: La historia de la Dra. Hunter sobre su pasado... que su abuelo era un secretario auxiliar de Hoover en el FBI..."
    say "Miller: Y lo de que luego se dedicó a investigar a la Mafia en Nueva York..."
    say "Snake: ¿Sí, qué pasa con eso?"
    say "Miller: Era todo una mentira."
    say "Snake: ¿Qué está diciendo?"
    say "Miller: Es algo que me preocupa. ¿Por qué debe de estar mintiendo? ¡Quizás sea una espía!"
    say "Snake: Es ridículo."
    say "Miller: Venga. Incluso un estudiante de primaria se daría cuenta. El jefe del FBI en aquella época, Edgar Hoover... era un conocido racista."
    say "Miller: ¿Y no dijo Naomi que su padre era japonés? En aquel entonces no había un solo investigador asiático."
    say "Miller: Además, en los años 50 las operaciones secretas contra la Mafia todavía no habían empezado. Lo hicieron en 1960... en Chicago, no en Nueva York."
    say "Miller: Mejor que tenga cuidado. El jefe y el presidente han muerto misteriosamente, ese Ninja... ocurren demasiadas cosas extrañas."
    say "Snake: ¿Está diciendo que Naomi puede estar detrás?"
    say "Miller: No lo sé. O está detrás o trabaja para los terroristas."
    say "Snake: ...¿Será posible?"
    say "Miller: Si descubro algo, le llamaré. Mientras tanto... ¡Tenga cuidado!"
    script "MGCodec.close; $game_switches[#{SW_MONTA_CROWS}] = true"
    self_switch "A", true
  })
  ev
end

def monta2_events
  ev = {}
  cargo_panel(ev, 1, *MP["p2"]["console1"], cmds { script "MGCargo.depart(1)" })   # el ascensor 1 (sube al piso 1)
  cargo_panel(ev, 3, *MP["p2"]["console2"], cmds { script "MGCargo.depart(2)" })   # el ascensor 2 (baja al piso 3)
  ev[10] = item_ball(10, 19, 4, ":ULTRABALL", 2)                   # (MGS1: municion en el pasillo, otra arriba a la derecha y una racion abajo)
  ev[11] = item_ball(11, 43, 4, ":ULTRABALL", 2)
  ev[12] = item_ball(12, 44, 17, ":HYPERPOTION")
  ev[20] = buried_voltorb(20, 23, 8)                                # la Claymore del original: Voltorb y Electrode enterrados camino del
  ev[21] = buried_voltorb(21, 22, 12, "Electrode")                  #   ascensor 2, con un objeto camuflado entre medias
  ev[22] = buried_voltorb(22, 24, 14)
  ev[23] = buried_voltorb(23, 28, 16)
  ev[24] = buried_item(24, 23, 10, ":FULLRESTORE")
  ev
end

def monta3_events
  ev = {}
  cargo_panel(ev, 1, *MP["p3"]["console"], cmds { script "MGCargo.depart(2)" })   # el ascensor 2 (sube al piso 2)
  closed = cmds { se "MGS doorbuzz"; say "La puerta está cerrada." }   # (el almacen de Raven, aun por hacer)
  (dl, dy), (dr, _) = MP["p3"]["door"]
  ev[10] = event(10, "Puerta", dl, dy, [page(graphic: "door_b1_l", list: closed)])
  ev[11] = event(11, "Puerta", dr, dy, [page(graphic: "door_b1_r", list: closed)])
  ev[12] = event(12, "Puerta", dr + 1, dy, [page(list: closed)])   # (su lector)
  ev[13] = event(13, "Carpa medica", *MP["p3"]["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter MONTA_CARPA, 4, 7, 8 })])   # el descanso
  ev                                                                #   de antes de Raven (dentro: catre, PC y un Vial extra; mapa 121)
end
def monta_carpa_events = carpa_events(MONTA3, *MP["p3"]["tent"])
