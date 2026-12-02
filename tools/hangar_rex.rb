# El hangar de REX (mapa 130, tileset 74; MGS1, cap. 24-25), hecho con bloques (PYTHONPATH=tools/pilfix python3 tools/blocks/hangar_rex_blocks.py;
# boceto work/planos/hangar_rex_plano.py). Se llega subiendo con REX en su plataforma desde la base (la escena, aparte). Sus objetos (los del
# original, en Poke Ball), la salida a la ruta de escape (cerrada hasta despues de Liquid: SW_HANGAR_EXIT) y su fantasma (fantasmas.rb).
# REX no va en las baldosas: lo pondra su evento cuando este su diseno. Uso: ruby tools/hangar_rex.rb
require_relative "blocks/blocks_map"; require_relative "base_events"
SW_HANGAR_EXIT = 259                                                 # la salida del hangar, abierta (tras Liquid)
SW_REX_DONE, SW_LIQUID_DONE = 261, 262
SW_LIQUID_SEEN, SW_SUBMIT = 220, 198
SW_MERYL_WAIT = 272                                                  # Meryl, abajo, al bajar de REX
SW_MERYL_AWAY = 277                                                  # Meryl ha ido a por su ropa, tras la compuerta (cerrada hasta que vuelve)
HRP = JSON.parse(File.read("work/blocks/hangar_rex_points.json"))

def hangar_rex_events
  ev = {}                                                            # (sin los objetos del original: el autor)
  # la salida (la corredera de las salidas laterales, tools/door_side.py): cerrada hasta despues de Liquid; la otra casilla del hueco, igual
  shut = cmds { se "MGS doorbuzz"; if_else("$game_switches[#{SW_MERYL_AWAY}]", proc { whisper "Snake", "Cerrada... Meryl ha ido a por su ropa. Primero, mi traje." },
                                                proc { whisper "Snake", "Cerrada..." }) }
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
  # Gray Fox en el saliente izquierdo, Liquid encima de REX destrozado, y Mew (el que libero Snake en el laboratorio)
  lx, ly = HRP["ledge"]
  ev[13] = event(13, "Gray Fox update", lx, ly, [page(through: true), page(switch: SW_REX_DONE)])   # (en la escena: MGRex.fox_*; "update": salta aunque este fuera de la pantalla)
  # Liquid (sin gabardina) sale de la cabina de REX destrozado. Sobre su cabeza (lo de arriba, que se pisa: por encima de su dibujo),
  # Liquid a la izquierda con Mewtwo delante, frente a Mew, Snake a la derecha (el autor) y, detras, Meryl atada con la bomba (MGS1, cap. 25)
  hx, hy = 16, 4                                                       # (la cabina, de donde sale Liquid)
  lq, sn, mt, mr = [14, 4], [18, 4], [15, 4], [16, 1]                  # Liquid, Snake, Mewtwo y Meryl, en la cabeza de REX: en su franja
  #                                                                    horizontal, la misma por la que se le pasa por encima en la base (el autor)
  ev[14] = event(14, "Liquid", hx, hy, [page(through: true), page(graphic: "liquid_sin", dir: 2, switch: SW_REX_DONE, on_top: true, through: true), page(switch: SW_LIQUID_DONE)])
  ev[15] = event(15, "Mew", sn[0] - 1, sn[1], [page(through: true, step_anime: true, on_top: true)])
  ev[27] = event(27, "Snake tendido", *sn, [page(through: true, on_top: true)])
  ev[28] = event(28, "Mewtwo", *mt, [page(through: true, on_top: true)])
  mx, my = mr
  bomb = 26                                                          # la bomba con temporizador (MGS1, cap. 25: Liquid la activa y Snake la
  #                                                                    desactiva al llegar a Meryl, sin limite de tiempo)
  suit = 30                                                          # su traje, abajo (Liquid se lo quito: en el maletin de su equipo)
  sx, sy = 22, 21
  land = [18, 18]                                                    # donde caen al bajar de REX (en la columna de la derecha de Mew: no le atraviesan)
  # bajan de REX (MGS1, cap. 26, el guion en castellano, resumido): Snake salta y Meryl, detras, a sus brazos; empieza a temblar todo. Snake
  # tiene frio: ahi esta su traje, y Meryl se va directa a por su ropa por la compuerta, que se cierra tras ella; el jugador va a por su traje
  # (el maletin de su equipo, abierto desde abajo: ev[suit]) y, al ponerselo, ella vuelve abrigada, se va delante y la compuerta queda
  # abierta para la huida (el autor)
  down = proc do |with_meryl|
    move -1, [:through_on, :right, :through_off, :turn_down]         # (un paso a la derecha: salta por la columna de al lado de Mew, sin atravesarle)
    script "MGRex.leap($game_player, #{land[0]}, #{land[1]}, top: true, speed: 4); $game_player.instance_variable_set(:@always_on_top, false); $game_player.through = false"
    script "$game_player.turn_down; e = $game_map.events[25]; e.y_offset = 0; MGRex.leap(e, #{land[0]}, #{land[1]}, top: true, speed: 4); MGRex.carry(e, true)" if with_meryl   # (salta a sus
    #                                                                   brazos: tumbada, con la cabeza a la izquierda; MGS1)
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 40); MGCam.back(0.8)"
    script "pbSEPlay('Explosion', 80, 70); $game_screen.start_shake(5, 14, 50); MGRumble.pulse(1500, 0.7)"; wait 30   # (las bombas, fuera)
    say "Snake: Ya ha empezado..."
    if with_meryl
      say "Meryl: Peso mucho, ¿eh?"
      say "Snake: Me parece que no va a haber escena romántica."
      say "Meryl: Eso parece... Lástima."
      script "e = $game_map.events[25]; MGRex.carry(e, false); MGRex.leap(e, #{land[0] - 2}, #{land[1]}, speed: 4); e.turn_right; $game_player.turn_left"   # (se baja de sus
      #                                                                 brazos: de pie, a su izquierda, con una casilla de hueco, como arriba: el autor)
      say "Snake: ¡Larguémonos de aquí!"
      script "MGScene.hide(25)"; switch SW_MERYL_WAIT, true          # (ev 31, de pie a su izquierda)
      say "Meryl: Snake, hace muchísimo frío. Necesitas algo de ropa."   # (MGS1, cd2_demo)
      script "$game_player.turn_down"; wait 6                         # (mira hacia el maletin, abajo)
      say "Snake: ¡Ahí está mi traje especial!"
      script "$game_map.events[31].turn_toward_player"
      say "Meryl: Yo también me estoy congelando. ¡Ahora vuelvo!"
      script "MGScene.path_to(31, 29, 25, speed: 5)"                  # (corre hasta la compuerta de los jeeps rodeando a Snake y las cajas,
      se "Door enter"; switch SW_HANGAR_EXIT, true                    #   que se abre al llegar ella...
      move 31, [:through_on, :right, :right, [:opacity, 0]]
      switch SW_HANGAR_EXIT, false; se "Door exit"                    #   ...y se cierra tras ella: no se la puede seguir)
      switch SW_MERYL_WAIT, false; switch SW_MERYL_AWAY, true
    else
      whisper "Snake", "Qué frío... Necesito mi traje."
    end
  end
  wear = proc {                                                      # el traje: abierto desde abajo, se lo pone; Meryl va a abrigarse y vuelve
    se "Door enter"; move(suit, [:turn_left, [:wait, 3], :turn_right, [:wait, 3], :turn_up])   # (se abre, como el de la sala de tortura)
    wait 10; se "MGS item equip"; wait 15
    script "MGGear.give_back(bomb: false)"; wait 10                 # (su traje y su equipo: sus Pokemon y su mochila, MGGear)
    script "MGKeyItem.show('Graphics/UI/Bag/bag_1', 0.75) { pbMessage(_INTL('¡Has recuperado todo tu equipo: tu ropa y tu mochila!')) }"   # (como en la
    self_switch "A", true                                            #   sala de tortura: la animacion de objeto clave, con la mochila)
    if_else("$game_switches[#{SW_MERYL_AWAY}]", proc {
      wait 30
      se "Door enter"; switch SW_HANGAR_EXIT, true                    # (vuelve por la compuerta, con su chaleco naranja acolchado; desde la
      script "e = $game_map.events[31]; e.moveto(31, 25); e.opacity = 0; MGScene.pose(e, 'meryl_chaleco')"   #   casilla de detras de la hoja)
      move 31, [:through_on, [:opacity, 255], :left, :left, :through_off, :turn_left]   # (se queda en la puerta: el autor)
      script "$game_player.turn_right"
      say "Meryl: Estás muy bueno, Snake."                                     # (MGS1, cd2_demo)
      say "Meryl: ¡Vamos! ¡Sígueme!"                                 # (MGS1: y salen los dos por la compuerta; en el aparcamiento, la
      move 31, [:through_on, :right, :right, [:opacity, 0]]          #   escena de los jeeps sigue sola, tools/escape.rb)
      switch SW_MERYL_AWAY, false
    }, proc { wait 1 })
    switch SW_HANGAR_EXIT, true                                      # (la compuerta, abierta: Snake sale por ella cuando quiera)
  }
  meryl_alive = proc {
    move -1, [:up] * (sn[1] - my - 1) + [:left, :turn_up]            # (Snake llega hasta ella, junto a la bomba: el autor; sube antes de ir a
    #                                                                   la izquierda, por detras de Mew, que esta a su lado: no lo atraviesa)
    wait 10; se "MGS item used"; wait 24                              # (desactiva el temporizador: se oye, sin narrarlo)
    script "$game_player.turn_left"
    say "Snake: ¿Meryl?"                                             # (sigue desmayada: despierta al oirle y se incorpora; el autor)
    script "MGScene.show(25, 'meryl_situp', #{mx}, #{my}, 2); MGScene.pose($game_map.events[25], 'meryl_situp')"; wait 20
    say "Meryl: Snake... ¿eres tú? ¡Estás vivo! Menos mal..."
    say "Snake: Meryl... ¿estás bien? Ha debido de ser horrible."
    script "MGScene.show(25, 'meryl', #{mx - 1}, #{my}, 6); MGScene.pose($game_map.events[25], 'meryl'); $game_map.events[25].y_offset = 0"; wait 6   # (se pone de pie, de cara a el,
    move -1, [:up, :turn_left]                                       #   una a la izquierda; Snake sube a su altura: cara a cara, con un hueco: el autor)
    say "Meryl: He aguantado la tortura... y cosas peores. Yo también estaba luchando, como tú."
    say "Snake: Eres una mujer fuerte."
    say "Meryl: Luchar contra ellos me hacía sentirte cerca. Pero tuve miedo... Lo que me mantuvo viva fue una sola cosa: quería volver a verte."
    say "Snake: Meryl..."
    say "Snake: Salgamos de aquí."
    self_switch "A", true
    instance_exec(true, &down)
  }
  meryl_dead = proc {
    move -1, [:up] * (sn[1] - my) + [:left, :turn_left]              # (tambien rodeando a Mew)
    say "Snake: Meryl... ¿Meryl?"
    say "Snake: ..."
    whisper "Snake", "Lo siento, Meryl..."
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡Snake! El túnel de carga sale al aparcamiento: la compuerta de la derecha del hangar. ¡Te espero allí!"
    script "MGCodec.close"
    self_switch "B", true
    instance_exec(false, &down)
  }
  ev[bomb] = event(bomb, "Bomba offset(0,-20)", mx + 1, my, [page, page(graphic: "bomba_suelo", dir: 2, switch: SW_REX_DONE, on_top: true, through: true),   # (ahi
                                                 page(self_sw: "C")])   #   desde el principio; C: sin ella, si Meryl ha muerto)
  ev[25] = event(25, "Meryl offset(0,-20)", mx, my, [page(through: true),   # (dibujada mas arriba: no se monta sobre Snake y Liquid)
    page(graphic: "meryl_desmayada", dir: 2, switch: SW_REX_DONE, on_top: true, through: true, step_anime: true),
    page(self_sw: "A"), page(graphic: "meryl_desmayada", dir: 2, self_sw: "B", on_top: true, through: true, step_anime: true)])
  ev[suit] = event(suit, "Traje", sx, sy, [page, page(graphic: "chest_snake", dir: 2, switch: SW_REX_DONE, list: cmds { if_script("$game_player.y > #{sy}") { instance_exec(&wear) } }),
                                          page(graphic: "chest_snake_empty", dir: 8, dir_fix: true, self_sw: "A", list: cmds { say "Está vacío." })])
  ev[32] = event(32, "Traje", sx - 1, sy, [page, page(graphic: "door_block", dir: 2, switch: SW_REX_DONE, list: cmds { script "$game_map.events[#{suit}].start" })])   # (ocupa
  #                                                                   dos casillas, como el de la sala de tortura: la de la izquierda no se pisa y abre el mismo)
  ev[31] = event(31, "Meryl", land[0] - 2, land[1], [page, page(graphic: "meryl", dir: 6, switch: SW_MERYL_WAIT),   # (abajo, al bajar de REX)
                                                     page(switch: SW_MERYL_AWAY, through: true)])   # (ha ido a por su ropa: tras la compuerta)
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
      script "MGRex.leg_up"                                             # (REX levanta la pata sobre el y la va bajando mientras habla: la
      say "Ninja: ¡Snake! ¡Ahora! ¡Atácale!"                            #   aguanta, como en MGS1)
      say "Liquid: ¡Vamos, hazlo! ¡Le aplastarás a él también!"
      say "Snake: ..."
      script "MGRex.leg_press(26)"
      say "Ninja: Ahora... a tu lado... por fin podré morir. Desde Zanzíbar no he estado ni vivo ni muerto: una sombra eterna en un mundo de luces. Pero pronto todo acabará."
      script "MGRex.leg_press(17)"
      say "Ninja: Snake... no somos juguetes del gobierno ni de nadie. Luchar era lo único que sabía hacer... pero al menos luché por aquello en lo que creía."
      script "MGRex.leg_press(8)"
      say "Ninja: Snake... adiós."
      say "Snake: ¡¡Foooox!!"
      script "MGRex.crush"; wait 20                                    # (y la baja de golpe: lo aplasta)
      say "Liquid: ¡Idiota! Buscaba la muerte y la ha encontrado. ¿Lo ves? No sabes proteger a nadie... ¡ni siquiera a ti mismo!"
      say "Liquid: ¡Ahora te toca a ti!"
      script "MGCam.back(0.6); $game_player.turn_up"; wait 10
      out.each { |o| script o }                                       # (saca a sus tres Pokemon)
      if_else("MGRex.battle", proc {
        back.each { |b| script b }                                    # (vuelven a sus Poke Ball)
        script "MGRex.blow_up"                                        # (estalla y queda destrozado, con la camara en el)
        script "$player.heal_party"                                    # (tras el jefe, el equipo curado, sin aviso: la escena sigue sin cortes
        switch SW_REX_DONE, true                                        #   y la ultima explosion lanza a Snake contra la pared; el aviso, al
        #                                                                 recuperar el equipo tras Liquid)
      }, proc { wait 10 })
    }),
    page(switch: SW_REX_DONE)
  ])
  # Escena 2 (MGS1, cap. 25, el guion en castellano, resumido, con lo nuestro de Mew, los Ditto y Mewtwo): la ultima explosion lanza a Snake
  # contra la pared y lo deja sin sentido; a oscuras, Liquid baja de REX y va despacio hacia el. Despierta en la cabeza de REX, sin camiseta
  # con Liquid delante (Les Enfants Terribles: saca a Mewtwo al hablar de los octillizos), «¡Mira detras de ti!» (Meryl, con la
  # bomba), la llamada del Coronel (los B-2; le relevan) y el combate. Vencido, Liquid cae de REX; Snake va a por Meryl y bajan
  after_liquid = proc {
    script "MGRex.mewtwo_flee"                                       # (vencido, Mewtwo se va volando hacia arriba hasta perderse)
    script "MGRex.liquid_hit(14)"                                    # (un ultimo golpe de Mew le echa al borde, tambaleandose...)
    say "Liquid: ¡Snaaaaake!"
    script "MGRex.liquid_fall(14, #{lq[0] - 4}, #{lq[1] + 6})"; wait 20   # (...y cae de espaldas al vacio, por la izquierda)
    script "MGRex.mew_back"; wait 10                                 # (Mew vuelve a su Poke Ball; si lo mandaste a la caja, se va teletransportandose)
    switch SW_LIQUID_DONE, true                                       # (sin MGVial.boss_heal: Liquid sobre REX no cura, el autor)
    whisper "Snake", "Meryl..."
    move -1, [:through_on, :turn_up]                                 # (a por ella, a la parte de atras de la cabeza de REX)
    if_else("!$game_switches[#{SW_SUBMIT}]", meryl_alive, meryl_dead)
  }
  call = proc {
    script 'MGCodec.call(:campbell, "140.85")'
    say "Snake: ¡Coronel! ¿Qué está pasando?"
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
  }
  dark, dim = "Tone.new(-30, -55, -85, 40)", "Tone.new(-12, -30, -55, 25)"   # (a oscuras, con la luz anaranjada de lo que arde: MGS1; en la
  #                                                                            cabeza de REX, algo menos: el autor)
  ev[21] = event(21, "Escena: Liquid", 0, 0, [
    page,
    page(trigger: 3, switch: SW_REX_DONE, list: cmds {
      switch SW_LIQUID_SEEN, true
      script "($game_self_switches[[#{HANGAR_REX}, #{bomb}, 'C']] = true; $game_map.need_refresh = true) if $game_switches[#{SW_SUBMIT}]"   # (sin Meryl viva, sin bomba)
      # 1. la ultima explosion: Snake sale despedido de espaldas contra la pared de la derecha y queda tendido; todo se oscurece
      script "MGRex.final_blast"                                       # (estalla el pie de REX junto a el y sale despedido de espaldas, a toda
      #                                                                 velocidad, hasta la pared de la derecha)
      script "$game_screen.start_shake(5, 14, 10); pbSEPlay('Battle damage normal'); MGRex.lie(true, 6)"   #   velocidad, hasta la pared)
      script "$game_screen.start_tone_change(#{dark}, 40)"; wait 50
      # 2. Liquid sale de la cabina, salta al suelo y va despacio hacia el
      script "MGCam.look(22, 15, 1.2)"; wait 20
      script "MGRex.leap($game_map.events[14], #{hx}, 17, speed: 4)"; wait 16   # (salta de lo alto de REX y va despacio hacia el)
      move 14, [[:speed, 2]] + [:right] * 12                         # (recto hasta el, sin girar: el autor)
      wait 20
      say "Liquid: Todavía no, hermano... Aún tenemos algo pendiente."
      script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 30)"; wait 50
      # 3. despierta en la cabeza de REX: sin camiseta, Liquid delante; Meryl, detras
      script "MGGear.take(party: false)"                               # (Liquid le ha quitado el traje y la mochila, MGGear; sus Pokemon no: el autor)
      script "pl = $game_player; MGRex.lie(false, 6); pl.moveto(#{sn[0]}, #{sn[1]}); pl.turn_left; pl.transparent = true; pl.instance_variable_set(:@always_on_top, true)"
      script "l = $game_map.events[14]; l.moveto(#{lq[0]}, #{lq[1]}); l.turn_right; l.instance_variable_set(:@always_on_top, true)"
      script "MGScene.show(27, 'snake_tumbado', #{sn[0]}, #{sn[1]}, 2); MGCam.look(16, 7, 0.01)"   # (mas abajo: Meryl, detras, aun no se ve: el autor)
      script "$game_screen.start_tone_change(#{dim}, 40)"; wait 50
      say "Liquid: ¿Acostándote siempre tarde, eh, Snake?"
      say "Snake: Liquid... ¿Sigues con vida?"
      script "MGScene.hide(27); $game_player.transparent = false"; wait 10   # (se incorpora)
      say "Liquid: No moriré mientras tú sigas vivo."
      say "Snake: Pues tu gran revolución ha fracasado."
      say "Liquid: Que hayas destruido Metal Gear no significa que vaya a dejar de luchar."
      say "Snake: ¿Qué es lo que quieres de verdad?"
      say "Liquid: Un mundo que vuelva a honrar a los guerreros como nosotros. Fue el último deseo de Big Boss. En la Guerra Fría nos necesitaban... hoy nos desprecian."
      say "Snake: No quiero ese mundo."
      say "Liquid: ¡Mientes! Te he visto acabar con mis hombres: lo disfrutabas. Llevas dentro a un asesino... Nos crearon así."
      say "Snake: ¿Nos crearon?"
      say "Liquid: Les Enfants Terribles. Un proyecto de los años 70 para crear al soldado perfecto con las células del mejor del mundo..."
      say "Snake: Big Boss."
      say "Liquid: Dividieron en ocho un embrión de nuestro padre y abortaron a seis para que los otros dos crecieran fuertes. Tú y yo éramos octillizos."
      say "Snake: Octillizos..."
      say "Liquid: Fuimos cómplices de asesinato antes de nacer. Pero no fuimos los primeros: antes de copiar a un hombre, copiaron a un Pokémon."
      script "MGScene.send_out(28, 'Followers/MEWTWO_3', #{mt[0]}, #{mt[1]}, 6); Pokemon.play_cry(:MEWTWO)"; wait 20   # (saca a Mewtwo acorazado)
      script 'MGFlash.open("flash_lore_bosque", light: true)'             # (los recuerdos: nuestros mapas, tools/recuerdos_lore.py)
      say "Liquid: Mew. El Pokémon del que vienen todos los demás. Lo atraparon en 1968, en un bosque de lagos del norte de Canadá."
      script 'MGFlash.open("flash_lore_ditto")'
      say "Liquid: Intentaron clonarlo y solo salieron masas rosas que copian lo que tienen delante: Ditto."
      say "Liquid: En 1972 cerraron aquella línea... y empezaron con nosotros. Mew fue el ensayo; nosotros, el arma."
      script 'MGFlash.open("flash_lore_mewtwo")'
      say "Liquid: Hace unos meses, ArmsTech volvió al laboratorio. Ya no querían copiarlo: querían mejorarlo. Y nació él. Mewtwo."
      script "MGFlash.close"
      say "Liquid: La copia que nadie quería... como yo. ¡A mí me usaron de Morpeko de laboratorio para darte a ti los genes dominantes! ¡Yo me quedé con los recesivos!"
      say "Liquid: Y los Soldados Genoma también llevan sus genes: son nuestros hermanos. En la Guerra del Golfo les inyectaron genes a escondidas; el «Síndrome del Golfo» fue la tapadera."
      say "Snake: ¿Y salió bien?"
      say "Liquid: ¡Fue un fracaso! Estamos al borde de la extinción. Por eso necesitamos el ADN de Big Boss."
      say "Snake: ¿Quieres salvar a tu familia? Qué conmovedor."
      say "Liquid: Todo ser vivo nace para transmitir sus genes. Haré lo que dicen los míos... y después romperé la maldición de mi linaje. Pero primero te mataré. ¡Mira detrás de ti!"
      script "$game_player.turn_up; MGCam.look(16, 3, 0.8)"; wait 16   # (se gira y la camara sube hasta verla, detras de el, en la parte de atras
      #                                                                 de la cabeza de REX; y ahi se queda el resto de la conversacion: el autor)
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Snake: ¿¡Meryl!? ¿Está viva?"
        say "Liquid: No lo sé. Lo estaba hace unas horas... y no dejaba de llamarte."
        say "Snake: ¡Deja a Meryl!"
      }, proc {
        say "Snake: ¿¡Meryl!?"
        say "Liquid: Ni siquiera aguantaste en la sala de torturas y la dejaste morir... ¡Patético!"
      })
      script "$game_player.turn_left"; wait 10
      say "Liquid: Casi no nos queda tiempo: ahora que Metal Gear ha caído, el Pentágono viene a borrarlo todo. ¿Por qué no se lo preguntas a tu Coronel?"
      instance_exec(&call)                                            # (MGS1: la llamada, antes de la pelea)
      say "Liquid: No podemos huir. Acabemos con esto antes de que caigan las bombas."
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {                  # (la bomba: la activa a distancia, sin sonido; lo dice el: el autor)
        say "Liquid: Ella será un bonito sacrificio. ¿Ves eso, a su lado? Un módulo nuclear: estallará en el momento de mi muerte. Si me ganas, quizá aún puedas salvarla."
      }, proc { wait 1 })
      say "Liquid: ¡Ven aquí, hermano! ¡Sin pasado ni futuro, demostremos quién merece vivir!"
      script "MGScene.show(15, 'Followers/MEW', #{sn[0] - 1}, #{sn[1]}, 4); MGScene.front(15, true); e = $game_map.events[15]; e.opacity = 0; MGLab.teleport(e, false); pbSEPlay('Cries/MEW')"; wait 20   # (frente a Mewtwo: aparece teletransportandose, como en el laboratorio; por delante de Snake, que tambien va siempre encima en la cabeza de REX y pasa por detras de el)   # (Snake no tiene a sus Pokemon:
      whisper "Snake", "¿Mew...?"                                      #   llega Mew, el que libero en el laboratorio)
      say "¡Mew ha acudido a luchar a tu lado contra el Mewtwo de Liquid!"
      script "MGRex.join_mew"                                          # (se une a el antes del combate: al equipo o a la caja, MGParty)
      if_else("MGRex.liquid_battle", after_liquid, proc { script "MGScene.hide(15)"; wait 10 })   # (6 contra 6: tu equipo contra el de Liquid)
    }),
    page(switch: SW_LIQUID_DONE)
  ])
  ev
end

build_blocks_map(json: "work/blocks/hangar_rex_blocks.json", tileset_id: 74, map_id: HANGAR_REX, name: "REX Hangar", bgm: "Guarida de REX",
                 events: hangar_rex_events, switches: {
                   SW_HANGAR_EXIT => "Hangar de REX: salida abierta",
                   SW_REX_DONE => "Hangar de REX: REX derrotado",
                   SW_LIQUID_DONE => "Hangar de REX: Liquid derrotado",
                   SW_MERYL_WAIT => "Hangar de REX: Meryl abajo",
                   SW_MERYL_AWAY => "Hangar de REX: Meryl a por su ropa"
                 })
