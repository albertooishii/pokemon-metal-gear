# El hangar de REX (mapa 130, tileset 74; MGS1, cap. 24-25), hecho con bloques (PYTHONPATH=tools/pilfix python3 tools/blocks/hangar_rex_blocks.py;
# boceto work/planos/hangar_rex_plano.py). Se llega subiendo con REX en su plataforma desde la base (la escena, aparte). Sus objetos (los del
# original, en Poke Ball), la salida a la ruta de escape (cerrada hasta despues de Liquid: SW_HANGAR_EXIT) y su fantasma (fantasmas.rb).
# REX no va en las baldosas: lo pondra su evento cuando este su diseno. Uso: ruby tools/hangar_rex.rb
require_relative "blocks/blocks_map"; require_relative "base_events"
SW_HANGAR_EXIT = 259                                                 # la salida del hangar, abierta (tras Liquid)
SW_REX_DONE, SW_LIQUID_DONE = 261, 262
SW_LIQUID_SEEN, SW_SUBMIT = 220, 198
SW_LAB_MEW = 245 unless defined?(SW_LAB_MEW)
HRP = JSON.parse(File.read("work/blocks/hangar_rex_points.json"))

def hangar_rex_events
  it = HRP["items"]; ev = {}
  ev[1] = item_ball(1, *it["ration"], ":HYPERPOTION")
  ev[2] = item_ball(2, *it["ammo1"], ":ULTRABALL", 2)
  ev[3] = item_ball(3, *it["stun"], ":STUNGRENADE", 2)
  ev[4] = item_ball(4, *it["ammo2"], ":ULTRABALL", 2)
  ev[5] = item_ball(5, *it["ammo3"], ":ULTRABALL", 2)
  ev[6] = item_ball(6, *it["chaff"], ":CHAFFGRENADE", 2)
  # la salida (la corredera de las salidas laterales, tools/door_side.py): cerrada hasta despues de Liquid; la otra casilla del hueco, igual
  shut = cmds { se "MGS doorbuzz"; whisper "Snake", "Cerrada..." }
  dx, dy = HRP["door"]
  ev[10] = event(10, "Puerta", dx, dy, [page(graphic: "door_side", dir: 2, list: shut), page(graphic: "door_side", dir: 8, switch: SW_HANGAR_EXIT, through: true)])
  ev[11] = event(11, "Puerta", dx, dy - 1, [page(graphic: "door_block", dir: 2, list: shut), page(switch: SW_HANGAR_EXIT)])
  HRP["exit"].each_with_index do |(ex, ey), i|
    ev[16 + i] = event(16 + i, "Salida al túnel", ex, ey, [page, page(trigger: 1, switch: SW_HANGAR_EXIT, list: cmds { door_exit 132, 1, 7 + i, 6 })])
  end
  # REX en la plataforma octogonal (y su version destrozada tras el combate)
  ev[12] = event(12, "Metal Gear REX", 16, 15, [
    page(graphic: "$rex_hangar", dir: 2),
    page(graphic: "$rex_destrozado", dir: 2, switch: SW_REX_DONE)
  ])
  # Gray Fox en el saliente izquierdo, Liquid encima de REX destrozado, y Mew (si SW_LAB_MEW)
  lx, ly = HRP["ledge"]
  ev[13] = event(13, "Gray Fox update", lx, ly, [page(through: true), page(switch: SW_REX_DONE)])   # (en la escena: MGRex.fox_*; "update": salta aunque este fuera de la pantalla)
  ev[14] = event(14, "Liquid", 16, 15, [page(through: true), page(graphic: "liquid_sin", dir: 2, switch: SW_REX_DONE, on_top: true), page(switch: SW_LIQUID_DONE)])
  ev[15] = event(15, "Mew", 17, 17, [page(through: true, step_anime: true)])
  # Meryl, tirada en el suelo del hangar (MGS1: Liquid la tiene ahi). Tras la llamada del Ministro, Snake va a por ella (MGS1, cap. 26, el
  # guion en castellano, resumido): si no se rindio en la tortura, despierta y se van (la salida, abierta; Otacon llama en el aparcamiento:
  # tools/escape.rb); si se rindio, ha muerto (el final con Otacon)
  mx, my = 20, 26                                                     # (siempre ahi, pero abajo, fuera de la camara de las escenas: con Snake
                                                                       #   en la llegada se ve hasta la fila 24; se la ve cuando Liquid la señala)
  bomb = 26                                                          # la bomba con temporizador de al lado (MGS1, cap. 25: solo si Meryl
  #                                                                    vive; Liquid la activa y Snake la desactiva al llegar, sin limite de tiempo)
  meryl_alive = proc {
    se "Anim/PRSFX- Lock On"; wait 8                                       # (Snake desactiva el temporizador y la desata)
    say "Snake desactiva el temporizador de la bomba."
    script "$game_self_switches[[#{HANGAR_REX}, #{bomb}, 'B']] = true; $game_map.need_refresh = true"; wait 10
    script "MGScene.show(25, 'meryl_situp', #{mx}, #{my}, 2)"; wait 20
    say "Snake: ¿Meryl?"
    say "Meryl: Snake... ¿eres tú? ¡Estás vivo! Menos mal..."
    say "Snake: Meryl... ¿estás bien? Ha debido de ser horrible."
    say "Meryl: He aguantado la tortura... y cosas peores. Yo también estaba luchando, como tú."
    say "Snake: Eres una mujer fuerte."
    say "Meryl: Luchar contra ellos me hacía sentirte cerca. Pero tuve miedo... Lo que me mantuvo viva fue una sola cosa: quería volver a verte."
    say "Snake: Meryl..."
    script "$game_screen.start_shake(4, 12, 40); MGRumble.pulse(900, 0.7)"; wait 20   # (empieza a temblar todo)
    say "Snake: Ya ha empezado... ¡Salgamos de aquí!"
    script "MGScene.hide(25)"                                       # (va con el: en el aparcamiento, escape.rb)
    switch SW_HANGAR_EXIT, true; self_switch "A", true
  }
  meryl_dead = proc {
    say "Snake: Meryl... ¿Meryl?"
    say "Snake: ..."
    whisper "Snake", "Lo siento, Meryl..."
    script "$game_screen.start_shake(4, 12, 40); MGRumble.pulse(900, 0.7)"; wait 20
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡Snake! El túnel de carga sale al aparcamiento: la compuerta de la derecha del hangar. ¡Te espero allí!"
    script "MGCodec.close"
    switch SW_HANGAR_EXIT, true; self_switch "B", true
  }
  ev[bomb] = event(bomb, "Bomba", mx + 1, my, [page, page(graphic: "bomba_suelo", dir: 2, self_sw: "A"),
                                                 page(graphic: "bomba_suelo", dir: 2, self_sw: "B", list: cmds { say "El temporizador está desactivado." })])
  ev[25] = event(25, "Meryl", mx, my, [
    page(graphic: "meryl_desmayada", dir: 2, list: cmds { whisper "Snake", "Meryl..." }),
    page(graphic: "meryl_desmayada", dir: 2, switch: SW_LIQUID_DONE, list: cmds {
      if_else("!$game_switches[#{SW_SUBMIT}]", meryl_alive, meryl_dead)
    }),
    page(self_sw: "A"), page(graphic: "meryl_desmayada", dir: 2, self_sw: "B")])
  # Escena 1 (MGS1, cap. 24, el guion en castellano, resumido): llega subiendo con REX; Gray Fox salta del saliente y pelea solo contra REX
  # (MGRex.fox_leap, vulcan, laser, stomp: rex.rb), con la camara recorriendo REX de los pies a la cabeza, hasta que REX lo aplasta. Despues,
  # Snake saca a sus tres Pokemon, como contra el Hind (torreA_events.rb), en fila delante de REX, y empieza el combate. Al ganar, REX
  # estalla (MGRex.blow_up) y queda destrozado
  mons = [[14, 16], [16, 16], [18, 16]]
  mons.each_index { |i| ev[22 + i] = event(22 + i, "Pokemon", 0, 0, [page(through: true)]) }
  out = mons.each_with_index.map { |(x, y), i| "(pk = $player.able_party[#{i}]) && (MGScene.send_out(#{22 + i}, MGScene.follower(pk), #{x}, #{y}, 8); pk.play_cry; pbWait(0.4))" }
  back = mons.each_index.map { |i| "MGScene.recall(#{22 + i}) if $game_map.events[#{22 + i}].character_name != ''" }
  ev[20] = event(20, "Escena: REX", 0, 0, [
    page(trigger: 3, switch: SW_REX_ARRIVED, list: cmds {
      script "$game_player.turn_up; MGRex.rise"; wait 15              # (llega subiendo con REX: MGRex.rise)
      say "Liquid: ¡Bienvenido al hangar principal, hermano! Contempla el arma definitiva: Metal Gear REX."
      say "Snake: No dejaré que la lances, Liquid."
      say "Liquid: ¡Pues muere aplastado!"
      script "MGScene.show(13, 'ninja', #{lx}, #{ly}, 6); MGCam.look(#{lx + 5}, #{ly + 2}, 0.6)"; wait 10   # (en el saliente)
      script "MGRex.fox_leap(15, 17); MGCam.back(0.5); MGRex.stomp"   # (salta delante de Snake y aguanta el pisoton)
      say "Ninja: ¡Rápido, apártate!"
      say "Snake: ¡Gray Fox!"
      say "Ninja: Un nombre del pasado... Mejor que Garganta Profunda."
      say "Snake: Así que eras tú..."
      say "Ninja: Tienes mala cara, Snake. Los años no te han tratado bien."
      say "Liquid: ¡Te mandaré al infierno!"
      script "MGRex.fox_leap(22, 3, top: true); MGCam.look(19, 4, 0.5); MGRex.fox_slash(%i[d2 h d])"   # (MGS1: escapa de un salto y ataca el radar:
      script "MGRex.fox_leap(15, 17); MGCam.back(0.5); MGRex.vulcan(15, 15, 5); $game_player.turn_left"   #   su radomo; y vuelve junto a Snake, lejos de REX)
      say "Snake: Fox... ¿por qué? ¿Qué quieres de mí?"
      say "Ninja: Mi sitio es la muerte. Solo tú puedes dármela."
      say "Snake: Apártate de esto. Piensa en Naomi: solo vive para vengarte. Eres el único que puede pararla."
      say "Ninja: No puedo... Fui yo quien mató a sus padres. Era joven, y no fui capaz de matarla también a ella."
      say "Ninja: Me la llevé y la crié como a una hija, para acallar la culpa. Todavía cree que soy su hermano."
      say "Ninja: Cada vez que la miraba, veía los ojos de sus padres clavados en mí. Cuéntale la verdad, Snake: que fui yo."
      script "MGRex.vulcan(12, 20, 10)"
      say "Ninja: Casi no nos queda tiempo. Este es el último regalo de Garganta Profunda... ¡Lo voy a inmovilizar!"
      say "Snake: ¡Fox!"
      script "MGRex.fox_leap(10, 16); MGRex.vulcan(15, 17, 6)"        # (REX le dispara y el esquiva: el Vulcan y el laser, donde estaba)
      #                                                                 (a por REX, cortando por donde mas se ven las marcas (MGRex.scar), lejos
      #                                                                 de los bordes: la pata izquierda, el pecho, la cabeza, el radomo y la otra pata)
      script "MGRex.fox_leap(12, 8, top: true); MGCam.look(14, 8, 0.6); MGRex.vulcan(10, 16, 5); MGRex.fox_slash"
      script "MGRex.fox_leap(16, 5, top: true); MGCam.look(16, 4, 0.6); MGRex.fox_slash(%i[h d2])"
      script "MGRex.fox_leap(16, 2, top: true); MGRex.laser(16, 5); MGRex.fox_slash(%i[d h])"
      script "MGRex.fox_leap(20, 8, top: true); MGCam.look(17, 9, 0.6); MGRex.laser(16, 3); MGRex.fox_slash(%i[d2 h]); MGRex.vulcan(20, 10, 6)"
      script "MGRex.fox_leap(10, 15, top: true); MGCam.look(12, 13, 0.6)"   # (REX lo derriba: cae delante de la garra de su pata izquierda)
      say "Liquid: En Oriente Medio no cazamos zorros: cazamos chacales. ¡Y con perros de verdad!"
      say "Snake: ¡¡Fox!!"
      say "Ninja: ¡Un zorro acorralado... es más peligroso que un chacal!"
      script "MGRex.fox_slash"
      say "Liquid: Admirable. Te mereces el nombre de FOX... ¡pero estás acabado!"
      say "Ninja: ¡Snake! ¡Ahora! ¡Atácale!"
      say "Liquid: ¡Vamos, hazlo! ¡Le aplastarás a él también!"
      say "Snake: ..."
      say "Ninja: Ahora... a tu lado... por fin podré morir. Desde Zanzíbar no he estado ni vivo ni muerto: una sombra eterna en un mundo de luces. Pero pronto todo acabará."
      say "Ninja: Snake... no somos juguetes del gobierno ni de nadie. Luchar era lo único que sabía hacer... pero al menos luché por aquello en lo que creía."
      say "Ninja: Snake... adiós."
      say "Snake: ¡¡Foooox!!"
      script "MGRex.crush"; wait 20                                    # (REX levanta la pata y lo aplasta)
      say "Liquid: ¡Idiota! Buscaba la muerte y la ha encontrado. ¿Lo ves? No sabes proteger a nadie... ¡ni siquiera a ti mismo!"
      say "Liquid: ¡Ahora te toca a ti!"
      script "MGCam.back(0.6); $game_player.turn_up"; wait 10
      out.each { |o| script o }                                       # (saca a sus tres Pokemon)
      if_else("MGRex.battle", proc {
        back.each { |b| script b }                                    # (vuelven a sus Poke Ball)
        script "MGRex.blow_up"                                        # (estalla y queda destrozado)
        switch SW_REX_DONE, true; wait 24
        script "MGVial.boss_heal"; wait 15
      }, proc { wait 10 })
    }),
    page(switch: SW_REX_DONE)
  ])
  # Escena 2: Liquid sin gabardina sobre REX destrozado (Les Enfants Terribles), su combate y, despues (MGS1, cap. 25, el guion en castellano,
  # resumido), la llamada del Coronel: el Pentagono va a bombardear la isla; le cortan, entra Mei Ling y habla el Ministro de Defensa: el
  # Coronel, relevado y arrestado. Despues, Meryl (ev 25)
  after_liquid = proc {
    switch SW_LIQUID_DONE, true
    script "MGScene.hide(15); pbSEPlay('Cries/MEW') if $game_switches[#{SW_LAB_MEW}]"
    script "MGVial.boss_heal"; wait 20
    say "Snake: Se acabó, Liquid..."
    script 'MGCodec.call(:campbell, "140.85")'
    say "Snake: ¡Coronel! Liquid dice que el Pentágono viene a por nosotros. ¿Qué está pasando?"
    say "Campbell: El Ministro de Defensa ha tomado el mando. Quiere bombardear la isla: los B-2 ya han despegado con bombas nucleares."
    say "Snake: ¡Pero si Metal Gear ya está destruido!"
    say "Campbell: Sabe lo de Naomi y quiere borrar todas las pruebas... y a todos los testigos. A mí me obligaron a colaborar a cambio de la vida de Meryl. Lo siento, Snake."
    say "Campbell: Aún sigo al mando, al menos sobre el papel. Voy a ordenar que cancelen el ataque. Salga de ahí."
    say "Snake: Eso le costará caro, Coronel."
    say "Campbell: Es lo menos que puedo hacer por usted."
    script "MGCodec.jam"                                            # (se corta: forcejeos)
    say "Campbell: ¡Eh! ¿Qué están haciendo?"
    script "MGCodec.face(:meiling); MGCodec.jam(false)"
    say "Mei Ling: ¡Snake! ¡El Coronel...!"
    script "MGCodec.face(:noise)"
    say "Voz: Roy Campbell ha sido relevado del mando. Le habla el Ministro de Defensa, Jim Houseman."
    say "Snake: ¡Póngame con el Coronel!"
    say "Voz: Está arrestado por alta traición: filtraba secretos de Estado. Un hombre ridículo, que se creía al mando de esta operación."
    say "Snake: ¿Lo ha ordenado el Presidente?"
    say "Voz: El Presidente está muy ocupado: aquí mando yo. Diremos que los terroristas hicieron estallar una cabeza nuclear. No quedará ni una prueba."
    say "Snake: ¡Morirán todos! Los científicos, los Soldados Genoma..."
    say "Voz: Si me entrega el disco con los datos de Metal Gear, quizá me lo piense."
    say "Snake: No lo tengo."
    say "Voz: No importa. Ustedes son la vergüenza de los años 70, el secreto sucio de este país. Las bombas no tardarán en caer. Hasta nunca."
    script "MGCodec.close"
    whisper "Snake", "Meryl..."
  }
  ev[21] = event(21, "Escena: Liquid", 0, 0, [
    page,
    page(trigger: 3, switch: SW_REX_DONE, list: cmds {
      switch SW_LIQUID_SEEN, true
      wait 15
      say "Liquid: ¿Acostándote siempre tarde, eh, Snake? No moriré mientras tú sigas con vida."
      say "Snake: Tu gran revolución ha fracasado, Liquid. ¿Qué es lo que pretendías realmente?"
      say "Liquid: Un mundo que honre como antaño a los guerreros como nosotros. Fue el último deseo de Big Boss."
      say "Liquid: Fuimos creados en los años 70 con sus células: el proyecto «Les Enfants Terribles»."
      say "Liquid: ¡Me usaron de conejillo de indias para darte a ti los genes dominantes! ¡Yo me quedé con los recesivos!"
      say "Liquid: Los Soldados Genoma también son hermanos nuestros... y todos estamos al borde de la extinción."
      say "Snake: ¿Por eso quieres el ADN de Big Boss?"
      say "Liquid: Todo ser vivo nace para transmitir sus genes. Pero primero acabaré contigo... ¡y romperé la maldición de mi linaje!"
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        script "MGCam.look(#{mx}, #{my} - 2, 1.0)"; wait 6                 # (la camara baja a ella: MGS1, «¡Mira detrás de ti!»)
        say "Liquid: Mira ahí abajo... Tu querida Meryl aún vivía hace unas horas. Y no dejaba de llamarte..."
        script "$game_self_switches[[#{HANGAR_REX}, #{bomb}, 'A']] = true; $game_map.need_refresh = true; pbSEPlay('Anim/PRSFX- Lock On')"; wait 10
        say "Liquid: ¿Ves eso, a su lado? Un módulo nuclear: estallará en el momento de mi muerte. Si me ganas, quizá aún puedas salvarla."
        script "MGCam.back(1.0)"; wait 6
      }, proc {
        say "Liquid: Ni siquiera aguantaste en la sala de torturas y dejaste morir a tu chica... ¡Patético!"
      })
      say "Liquid: Y casi no nos queda tiempo: ahora que Metal Gear ha caído, el Pentágono viene a borrarlo todo. Pregúntale a tu Coronel... después."
      say "Liquid: ¡Ven aquí, hermano! ¡Sin pasado ni futuro, demostremos quién merece vivir!"
      if_else("$game_switches[#{SW_LAB_MEW}]", proc {
        script "pbSEPlay('Cries/MEW'); MGScene.show(15, 'Followers/MEW', 17, 17, 8)"; wait 20
        whisper "Snake", "¿Mew...?"
        say "¡Mew ha acudido a luchar a tu lado contra el Mewtwo de Liquid!"
        if_else("MGRex.liquid_battle(mew: true) == 1", after_liquid, proc { script "MGScene.hide(15)"; wait 10 })
      }, proc {
        if_else("MGRex.liquid_battle(mew: false) == 1", after_liquid, proc { wait 10 })
      })
    }),
    page(switch: SW_LIQUID_DONE)
  ])
  ev
end

build_blocks_map(json: "work/blocks/hangar_rex_blocks.json", tileset_id: 74, map_id: HANGAR_REX, name: "REX Hangar", bgm: "Muelle",
                 events: hangar_rex_events, switches: {
                   SW_HANGAR_EXIT => "Hangar de REX: salida abierta",
                   SW_REX_DONE => "Hangar de REX: REX derrotado",
                   SW_LIQUID_DONE => "Hangar de REX: Liquid derrotado"
                 })
