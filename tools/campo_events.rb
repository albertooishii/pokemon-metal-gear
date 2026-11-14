# Eventos del campo nevado (mapa 110; MGS1, cap. 20). Las casillas salen de work/blocks/campo_points.json (python3 tools/blocks/campo_blocks.py):
#   - Se llega del pasillo de la Torre B (su puerta de nivel 6) por la puerta de la torre, abajo, a su felpudo; se vuelve pulsando abajo
#     desde el.
#   - Las puertas de los edificios del norte (el alto horno y la entrada a la base, de nivel 6; el almacen, de nivel 7) y de las casetas,
#     cerradas por ahora (sus mapas aun no existen).
#   - Los objetos de MGS1 de fuera de las casetas (municion -> Super Ball, racion -> Hiperpocion, Diazepam -> Antiparalizador) y la MT14
#     Ventisca, enterrada en la nieve (docs/objetos.md).
#   - Sniper Wolf (MGS1, cap. 20): la escena de entrada (el paracaidas y la llamada al Coronel; el disparo, Snake gateando tras una loma; la
#     llamada de Otacon y Wolf, que se mete en el codec), la caza (wolf_campo.rb: encontrarla tres veces) y, acorralada, el combate.
require_relative "torreB_events"          # TORRE_B_PASILLO, TBPS, CAMPO, CPF, level, item_ball, buried_item
SW_HUNT, SW_WOLF_DONE = 229, 230                                   # la caza de Wolf (tras la escena de entrada); vencida y su muerte vista
WOLF_EV, HUNT_EV = 40, 41                                          # (wolf_campo.rb: MGWolfHunt)

def campo_events
  ev = {}
  sx, sy = TBPS["snow"]                                            # la salida: delante de la puerta del pasillo, mirando abajo
  CPF["exit"].each_with_index { |(x, y), i| ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit TORRE_B_PASILLO, sx, sy + 1, 2 })]) }
  (CPF["doors"].values + CPF["huts"].values).each_with_index do |(x, y, lv), i|   # (con la tarjeta: aun no hace falta; sin ella, el zumbido)
    ev[5 + i] = event(5 + i, "Puerta", x, y, [page(graphic: "door_b1", dir: 2, list: level(lv, proc { say "Todavía no hace falta entrar." }))])
  end
  ev[20] = item_ball(20, 26, 36, ":GREATBALL", 2)                 # (MGS1: municion, abajo a la izquierda, junto al pino)
  ev[21] = item_ball(21, 57, 36, ":GREATBALL", 2)                 # (MGS1: municion y una racion, abajo a la derecha)
  ev[22] = item_ball(22, 56, 36, ":HYPERPOTION")
  ev[23] = item_ball(23, 12, 21, ":PARALYZEHEAL")                 # (MGS1: Diazepam, entre las casetas de la izquierda)
  ev[24] = buried_item(24, 45, 31, ":TM14")                       # la MT14 Ventisca, enterrada en la nieve (gafas termicas, detector)
  ev[25] = item_ball(25, *CPF["wolf"][2], ":TM13", 1, switch: SW_WOLF_DONE)   # (su premio, la MT13 Rayo Hielo: en la nieve donde cae)
  campo_wolf(ev)
  ev
end

# Wolf (un evento, en su escondite; lo mueve MGWolfHunt) y la Caza: la escena de entrada (la primera vez), el empiezo de la caza (al
# entrar con ella a medias: MGWolfHunt.reset), lo que pasa al encontrarla (huye o, acorralada, el combate) y, vencida, su muerte (E)
def campo_wolf(ev)
  wx, wy = CPF["wolf"][0]
  ev[WOLF_EV] = event(WOLF_EV, "Wolf", wx, wy, [page, page(graphic: "sniper_wolf", dir: 2, switch: SW_HUNT), page(switch: SW_WOLF_DONE)])
  ex, ey = CPF["entry"]; px, py = CPF["parachute"]
  entry = cmds {
    wait 20
    move -1, [:up, :up, :up]                                       # (sale de la puerta y mira alrededor: tras la valla, algo blanco)
    wait 12; script "$game_player.turn_right"; wait 10
    script "MGCam.look(#{px + 1}, #{py - 1}, 1.2)"; wait 40          # (el paracaidas, colgando de un pino de fuera)
    script "MGCam.back(0.8)"; wait 10
    script 'MGCodec.open(:campbell, "140.85")'                       # (Snake llama al Coronel)
    say "Snake: Coronel, escúcheme. He encontrado un paracaídas cerca de los restos del Hind."
    say "Campbell: ¿Un paracaídas? ¿No pensará que Liquid sobrevivió...?"
    say "Snake: Imposible. En cuanto salió despedido del asiento del piloto, debió quedar cortado más rápido que una cebolla en un anuncio."
    say "Naomi: ...¿Y entonces, qué hace ahí ese paracaídas?"
    say "Snake: No tengo ni idea."
    say "Campbell: ¿Una trampa?"
    say "Snake: O eso o un mensaje... para mí."
    say "Campbell: ...Diciendo \"No he muerto\", supongo..."
    say "Snake: Quizás... pero creo que es más como \"Te voy a linchar\"."
    say "Naomi: ..."
    say "Campbell: Bueno, de todas formas, no baje la guardia."
    say "Snake: Tranquilo."
    script "MGCodec.close"
    wait 10; script "$game_player.turn_up"
    move -1, Array.new(ey - 3 - 25, :up)                           # (cruza el campo hacia la base...)
    wait 10
    script "MGWolf.aim($game_player, 1.4)"                         # (...y, en la tormenta, el punto rojo de una mira: el disparo)
    script "MGMoveAnim.play(:SNIPESHOT, #{WOLF_EV}, $game_player.x, $game_player.y); pbMGHurtParty(1.0 / 6)"
    script "$game_player.mg_set_crouch(true)"; se "Battle damage super"; wait 20
    move -1, [[:speed, 2], :up, :up, :up, [:speed, 3]]              # (gateando, tras la loma)
    wait 20
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡¡Snake!! ¿¡Estás bien!?"
    say "Snake: ¡Otacon! ¿Había otros prototipos de camuflaje?"
    say "Otacon: No. Sólo había cinco."
    say "Snake: Entonces... esto no es camuflaje óptico..."
    say "Otacon: ¿De qué me estás hablando?"
    say "Snake: Alguien me está apuntando... incluso en medio de la tormenta..."
    say "Otacon: ¡Es ella!"
    say "Snake: ¿Wolf? ¿Sniper Wolf?"
    say "Otacon: ¡Sí, es ella!... ¡Sin ninguna duda!"
    say "Snake: Otacon... hablas como si fueras feliz."
    say "Otacon: No, no lo soy."
    say "Snake: ¿Entonces qué pasa?"
    say "Otacon: Snake... ¡por favor, no la mates!"
    say "Snake: ¿¡Estás loco o qué!?"
    say "Otacon: Por favor. ¡Es una buena persona! Te darías cuenta si hablases con ella..."
    say "Snake: Escúchame, chico. Es una asesina despiadada."
    say "Wolf: Puedo verte perfectamente desde aquí. Te lo dije... nunca abandono la caza. Ahora eres mío."   # (su señal se mete en el codec)
    say "Otacon: ¡Wolf! ¡No, no puedes!"
    say "Wolf: ¡No te metas entre un lobo y su presa!"
    say "Snake: Eres muy buena si logras darme con esta tormenta."
    say "Wolf: ¿Lo ves? Las mujeres suelen ser mejores soldados."
    say "Otacon: ¡Wolf! ¡No lo hagas!"
    say "Wolf: Snake, estoy cerca. ¿Puedes verme cerca de ti?"
    say "Snake: Es un error que un francotirador diga dónde está."
    say "Wolf: ¿Bromeas? En fin, te enviaré una carta de amor, querido. ¿Sabes qué tipo de carta será? Una bala de mi rifle directamente a tu corazón."
    say "Otacon: ¡Por favor, Wolf! ¡Snake, no!"
    say "Wolf: ¡No te metas en esto!"
    say "Snake: Ahora te pagaré por lo de Meryl..."
    say "Wolf: Los hombres sois débiles. Nunca acabáis lo que empezáis..."
    script "MGCodec.close"
    switch SW_HUNT, true                                           # (la caza: la pagina siguiente)
  }
  found = cmds {                                                   # encontrada: huye o, acorralada, el combate (perdido: GAME OVER y otra vez)
    if_else("MGWolfHunt.cornered?", proc {
      script "MGWolfHunt.face_off"; wait 20
      script 'setBattleRule("midbattleScript", { "AfterSendOut_foe" => "Puedo verte perfectamente desde aquí.", "AfterLastSendOut_foe" => "Te lo dije... nunca abandono la caza." })'
      if_else('TrainerBattle.start(:SNIPERWOLF, "Wolf")', proc { script "MGWolfHunt.finish"; self_switch "E", true }, proc { self_switch "A", false })
    }, proc { script "MGWolfHunt.flee" })
  }
  ev[HUNT_EV] = event(HUNT_EV, "Caza", 0, 0, [
    page(trigger: 3, list: entry),
    page(trigger: 3, switch: SW_HUNT, list: cmds { script "MGWolfHunt.start"; self_switch "A", true }),
    page(switch: SW_HUNT, self_sw: "A", list: found),
    page(trigger: 3, switch: SW_HUNT, self_sw: "E", list: cmds {   # vencida: su muerte (por hacer: Wolf tirada en la nieve, a la espera
      script "MGVial.boss_heal"; switch SW_WOLF_DONE, true          #   de su dibujo)
    }),
    page(switch: SW_WOLF_DONE)])
end
