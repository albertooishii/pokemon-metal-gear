# Ruta de escape (mapa 132, tileset 75) y salida exterior al amanecer con los dos finales y creditos (mapa 133, tileset 76).
# Fiel a MGS1 (cap. 26-27) y al diseno pendiente (docs/diseno_pendiente.md):
#   - SW_SUBMIT (198) = false -> Final A: escapa con Meryl; Otacon se queda abriendo las compuertas.
#   - SW_SUBMIT (198) = true  -> Final B: escapa con Otacon; junto al trineo, Otacon propone fundar Philanthropy.
#   En los dos, el trineo de los Sawsbuck (nuestro, en lugar de la motonieve de MGS1: trineo.rb) baja a la ladera (136, tools/ladera.rb)
#   y por ella en bucle mientras salen los creditos.
# Uso: ruby tools/escape.rb
require_relative "blocks/blocks_map"
require_relative "hangar_rex"

ESCAPE_TUNEL = 132
ESCAPE_SALIDA = 133
SW_SUBMIT = 198 unless defined?(SW_SUBMIT)
SW_GAME_CLEARED = 264
SW_ESCAPE_DONE = 265
SW_LIQUID_FOXDIE = 266
SW_CRASHED = 270                                                     # (el choque ya ha pasado: los jeeps, volcados; MGEscape::SW_CRASHED)
EP = JSON.parse(File.read("work/blocks/escape_points.json"))

def escape_tunel_events
  t = EP["tunel"]; ev = {}
  jx, jy = t["jeep_parked"]
  ev[3] = event(3, "Acompanante", jx - 1, jy, [
    page(graphic: "meryl_chaleco", dir: 4),
    page(graphic: "otacon", dir: 4, switch: SW_SUBMIT),
    page(switch: SW_ESCAPE_DONE)
  ])
  ev[5] = event(5, "Jeep", jx, jy, [page(graphic: "$jeep", dir: 2), page(switch: SW_ESCAPE_DONE)])
  ev[10] = event(10, "Liquid Jeep", 16, 4, [page(through: true)])
  # los controles (MGS1): dos soldados cortan el paso; Snake y su acompanante se bajan y pelean con ellos, 2 contra 2 (el acompanante, de
  # companero: Meryl, con los suyos ya evolucionados; Otacon, con los lobos de Wolf); luego vuelven al jeep
  [[11, 12], [13, 14]].zip(t["checkpoints"]).each do |(a, b), cy|
    [[a, cy - 5], [b, cy - 3]].each do |id, y|                          # (ya esperan en su control: los de asalto, a la derecha, mirando al carril)
      ev[id] = event(id, "Soldado", 16, y, [page(graphic: "trainer_GENOMESOLDIER_pesado", dir: 4, through: true)])
    end
  end
  partner = "$game_switches[#{SW_SUBMIT}] ? pbRegisterPartner(:OTACON, 'Otacon') : pbRegisterPartner(:MERYLFINAL, 'Silverburgh')"
  checkpoint = proc do |cy, a, b, na, nb|                               # (dentro de cmds, con instance_exec)
    script "pbSEPlay('MGS alert')"
    say "Soldado: ¡Alto! ¡Es el intruso! ¡No saldréis de aquí!"
    if_else("!$game_switches[#{SW_SUBMIT}]", proc { say "Meryl: ¡Bajemos! ¡Acabemos con ellos!" }, proc { say "Otacon: ¡Snake! ¡Los lobos de Wolf me ayudarán!" })
    # saltan del jeep, los dos a la derecha, y van a por los soldados: Snake, al de arriba; su acompanante, al de abajo
    script "MGEscape.get_off($game_map.events[5], [13, #{cy - 5}, [:right] * 2, 6], [13, #{cy - 3}, [:right] * 2, 6])"
    script partner
    script "MGGenome.battle = 'pesado'; TrainerBattle.start(:GENOMESOLDIER, '#{na}', :GENOMESOLDIER, '#{nb}')"   # (en combate, tambien los de asalto)
    script "pbDeregisterPartner; MGGenome.battle = nil"
    script "MGScene.down(#{a}, 'genome_down_pesado'); MGScene.down(#{b}, 'genome_down_pesado')"; wait 20
    script "MGBarrier.open(#{cy})"                                    # (la barrera se abre: el paso, libre)
    script "MGEscape.get_on($game_map.events[5], [:left] * 2, [:left] * 2)"   # (vuelven al jeep y saltan a su asiento)
  end
  ev[6] = event(6, "Escena: aparcamiento", 0, 0, [
    page(trigger: 3, list: cmds {
      script "MGEscape.place($game_map.events[5], #{t["lanes"][0]}, #{jy}, 2)"   # (el jeep, ya en el carril por el que saldra)
      script "MGEscape.walk([$game_player, [:right] * 8], speed: 3, follow: true, trail: true)"   # (llegan, el acompanante detras)
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Meryl: ¡Snake! ¡Por aquí!"
        script 'MGCodec.call(:otacon, "141.12")'
        say "Otacon: ¡Buenas noticias! ¡La has salvado, Snake!"
        say "Snake: También tengo malas noticias... Nos van a bombardear."
        say "Otacon: Yo me quedaré aquí para ir abriendo las compuertas de seguridad de tu ruta de escape."
        say "Snake: ¡Estás loco! Van a lanzar una bomba nuclear penetrante, no aguantará."
        say "Otacon: Ya no me arrepiento del pasado... La vida no es solo fracaso, ¿sabes? Hallé una razón para vivir. Cuida de Meryl."
        say "Snake: Confío en ti... Otacon."
        script "MGCodec.close"
        say "Meryl: Yo conduciré. ¡Súbete a la torreta, Snake!"
      }, proc {
        say "Otacon: ¡Snake! He encontrado uno de los Jeeps con las llaves puestas."
        say "Snake: Otacon... Meryl no lo consiguió."
        say "Otacon: Lo sé... Pero aún podemos salir de aquí juntos. ¡Súbete atrás, yo conduzco!"
      })
      script "MGEscape.get_on($game_map.events[5], [8, #{jy - 3}], [13, #{jy - 2}])"   # (cada uno a su lado del jeep, y saltan a su asiento)
      script "MGEscape.drive(5, #{t["stops"][0]})"                      # al primer control (por la izquierda)
      instance_exec(t["checkpoints"][0], 11, 12, "Lima 2", "Mike 2", &checkpoint)
      script "MGEscape.free_drive(5, #{t["free"][0]}, #{t["free"][1]}, #{t["stops"][1]})"   # al segundo: un tramo en el que conduce el jugador
      instance_exec(t["checkpoints"][1], 13, 14, "Oscar 2", "Papa 2", &checkpoint)
      script "MGEscape.drive(5, #{t["loop_a"][0]})"                     # al tramo de la persecucion
      if_else("MGEscape.chase(5, 10)", proc {                          # la persecucion de Liquid (si se pierde, GAME OVER: CONTINUAR la repite
        script "MGEscape.final_run(5, 10)"                              #   entera; SALIR, a la pantalla de titulo)
        transfer ESCAPE_SALIDA, *EP["salida"]["arrive"], 2, fade: false
      }, proc { wait 1 })
    }),
    page(switch: SW_ESCAPE_DONE)
  ])
  ev
end

SOX = EP["salida"]["ox"]                                               # (lo que se pisa de la salida empieza en la columna SOX: a los lados, rocas)
PLAIN_Y = EP["salida"]["plain_y"]                                      # la primera fila de la llanura, tras el ultimo escalon del sendero
LIQUID_FALL = [SOX + 14, 11]                                                 # donde cae fulminado Liquid, a dos casillas de Snake
def escape_salida_events
  s = EP["salida"]; ev = {}
  # los jeeps del choque (hasta el, MGEscape.crash, no estan: llegan desde el tunel): el de Snake, en mal estado; el de Liquid, volcado
  ev[1] = event(1, "Jeep jugador", *s["jeep_player"], [page(through: true), page(graphic: "$jeep", dir: 2, switch: SW_CRASHED)])   # (el de Snake, sin volcar)
  ev[2] = event(2, "Jeep Liquid", *s["jeep_liquid"], [page(through: true), page(graphic: "$jeep_volcado", dir: 4, switch: SW_CRASHED)])
  # Liquid sin gabardina: sale de debajo de su jeep (en la escena) hasta caer fulminado por FoxDie
  lx, ly = s["liquid"]
  ev[3] = event(3, "Liquid", lx, ly, [page(through: true), page(switch: SW_LIQUID_FOXDIE)])
  # y, fulminado, tendido boca abajo con la cabeza hacia Snake (su sprite de espaldas, girado: escenas.rb, "girado"; sin dibujo nuevo)
  bx, by = LIQUID_FALL
  # (tendido, girado sobre sus pies, ocupa su casilla y la de su izquierda: las dos bloquean y, al examinarlo, Snake, para si)
  look = cmds { whisper "Snake", "Ya no respira... FoxDie, igual que al Jefe DARPA y a Baker." }
  ev[5] = event(5, "Liquid tendido girado(90) offset(14,-12)", bx, by, [page(through: true), page(graphic: "liquid_sin", dir: 8, switch: SW_LIQUID_FOXDIE, list: look)])
  ev[15] = event(15, "Liquid tendido", bx - 1, by, [page(through: true), page(graphic: "door_block", dir: 2, switch: SW_LIQUID_FOXDIE, list: look)])
  # Acompañante en la cornisa y luego abajo junto al trineo
  ax, ay = s["arrive"]
  ev[4] = event(4, "Acompanante", ax + 1, ay, [
    page(graphic: "meryl_chaleco", dir: 6),
    page(graphic: "otacon", dir: 6, switch: SW_SUBMIT),
    page(switch: SW_GAME_CLEARED)
  ])
  # Parte 1: choque -> Liquid muere por FoxDie -> Campbell y Naomi -> bajar andando por el acantilado en zigzag
  ev[10] = event(10, "Escena: choque y FoxDie", 0, 0, [
    page(trigger: 3, list: cmds {
      script "MGEscape.crash(1, 2, $game_map.events[4], [#{SOX + 8}, 11, [:right] * 4, 6], [#{SOX + 8}, 10, [:right] * 4, 2])"   # (el choque; saltan del jeep y van cada uno por su
      #                                                                 fila, sin cruzarse: su acompanante, en la casilla de encima de Snake: el autor)
      wait 20
      # (MGS1, el guion en castellano, resumido): Snake mira a su acompanante; luego, al jeep de Liquid, volcado: no se le ve
      script "$game_player.turn_up"
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Snake: ¡Meryl! ¿Estás bien?"
        say "Meryl: Sí... un poco mareada."
        say "Snake: ¿Qué ha pasado con Liquid?"
        script "$game_player.turn_right; MGCam.look(#{SOX + 16}, 11, 0.6)"; wait 20
        say "Meryl: No puedo verle, Snake."
      }, proc {
        say "Snake: ¡Otacon! ¿Estás bien?"
        say "Otacon: Eso creo... Menudo golpe. ¿Y Liquid?"
        script "$game_player.turn_right; MGCam.look(#{SOX + 16}, 11, 0.6)"; wait 20
      })
      say "Snake: Liquid ha muerto."
      # Liquid aparece tambaleandose de detras de su jeep y se acerca despacio, con el fusil; FoxDie: se desploma y queda tendido boca abajo,
      # con un ultimo espasmo hacia Snake
      script "e = $game_map.events[3]; MGScene.show(3, 'liquid_sin', #{lx + 3}, #{ly - 1}, 2); e.through = true; e.opacity = 0; e.move_speed = 2"
      script "e = $game_map.events[3]; MGLab.tween(0.5) { |k| e.opacity = (255 * k).round }"   # (asoma por detras del jeep)
      move 3, [[:speed, 2], :down] + [:left] * (lx + 3 - LIQUID_FALL[0])   # (tambaleandose: a su paso, lento, hasta caer a dos de Snake)
      script "$game_map.events[3].turn_left"
      say "Liquid: ¡Snake!"
      say "Liquid: ¡Aún no ha acabado!"
      script "pbSEPlay('Battle damage super'); $game_screen.start_shake(2, 10, 12); MGScene.tremble(3, 0.9)"
      say "Liquid: ¿F... Fox...?"
      say "Snake: ...Die."
      script "pbSEPlay('Player fall'); $game_map.events[3].erase"     # (se desploma: tendido, el evento de su cuerpo)
      switch SW_LIQUID_FOXDIE, true
      wait 30
      script "b = $game_map.events[5]; 3.times { b.y_offset = -14; pbWait(0.06); b.y_offset = -12; pbWait(0.12) }"   # (un ultimo espasmo, hacia Snake)
      wait 30
      script "MGCam.back(0.6)"
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Snake: Si ha muerto... eso significa..."
        say "Meryl: No lo digas, Snake."
      }, proc { wait 1 })
      say "Snake: ¿Qué ha pasado con el ataque aéreo? No veo bombarderos Stealth."
      script 'MGCodec.call(:campbell, "140.85")'
      say "Campbell: ¿Snake? ¿Me está escuchando?"
      say "Snake: ¡Coronel! ¿Qué ha ocurrido?"
      say "Campbell: El Ministro de Defensa ha sido arrestado. Conseguí hablar con el Presidente y las órdenes de ataque han sido revocadas. Los F-117 y los B-2 Spirit han regresado a la base."
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Snake: Coronel, no se preocupe. Meryl está bien."
        say "Campbell: ¿De verdad? Gracias... Gracias, Snake."
      }, proc { wait 1 })
      say "Campbell: Tengo algo para usted. Hay un trineo cerca: Mei Ling lo vio en las fotos del satélite. Con él podrán salir de ahí."   # (MGS1: una motonieve)
      say "Campbell: No hay peligro. Oficialmente, los dos murieron al hundirse su jeep en el océano."
      say "Snake: Ok, Roy... Naomi quería hablar conmigo."
      script 'MGCodec.open(:naomi, "140.85"); pbMEPlay("Enclosure")'   # (con Naomi, "Enclosure", como en MGS1 y en su llamada del montacargas: el
      #                                                                  autor; sigue al bajar mientras Snake la recuerda, hasta el fundido a blanco)
      say "Naomi: Snake, soy yo... Ya oí lo de mi hermano."
      say "Snake: Lo siento, pero tenía un último mensaje: quería que te dijese que le olvidases y siguieras viviendo tu propia vida."
      say "Naomi: ¿Frankie dijo eso?... Quizá haya encontrado por fin algo de paz."
      say "Snake: Naomi... FoxDie también mató a Liquid. ¿Cuándo me llegará el fin?"
      say "Naomi: Todos morimos cuando nos llega la hora. De ti depende cómo uses el tiempo que te queda. Vive, Snake."
      script "MGCodec.close"
      whisper "Snake", "Las palabras de Naomi siguen resonando en mi cabeza..."   # (y empieza su recuerdo, al bajar: MGNaomiMemory, escape.rb)
    }),
    page(switch: SW_LIQUID_FOXDIE)
  ])
  # Parte 2: tras bajar andando las escaleras del acantilado hasta el trineo, cierre de Meryl u Otacon (Philanthropy); suben al trineo y
  # baja a la ladera, en bucle, con los creditos encima (MGSled y MGCredits.play con over:)
  sx, sy = s["sled"]                                                   # (la punta de sus varas)
  ev[12] = event(12, "Trineo", sx, sy, [page(graphic: "$trineo", dir: 2), page(switch: SW_GAME_CLEARED)])
  [-1, 1].each_with_index do |dx, i|                                   # (sus dos Sawsbuck de invierno, atados a las varas)
    ev[13 + i] = event(13 + i, "Sawsbuck", sx + dx, sy + 1, [page(graphic: "Followers/SAWSBUCK_3", dir: 2, step_anime: true), page(switch: SW_GAME_CLEARED)])
  end
  ev[11] = zone_call(11, "Escena: trineo y final",
    "$game_switches[#{SW_LIQUID_FOXDIE}] && !$game_switches[#{SW_GAME_CLEARED}] && ($game_player.y >= #{PLAIN_Y} || MGNaomiMemory.done?)",   # (al
    cmds {                                                                     #   acabar el recuerdo de Naomi o, si antes, al pisar la llanura)
      # (MGS1) al acabar las palabras de Naomi, fundido a blanco y, al volver, ya sentados en el trineo; si llegan antes a la llanura, van
      # hasta el, se suben y esperan a que acaben
      if_else("MGNaomiMemory.done? && $game_player.y < #{PLAIN_Y}", proc {
        script "pbMEFade(1.5); MGFade.fade_out(white: true, secs: 1.5, back: 1.0)"
        script "MGSled.mount(#{sx}, #{sy}, [$game_player.character_name, $game_map.events[4].character_name], snap: true); [4, 12, 13, 14].each { |i| MGScene.hide(i) }"
      }, proc {
        # se ve el trineo y van solos hasta el: cada uno por su lado, Snake de pie junto a el y su acompanante debajo (sin atravesarlo)
        script "$game_player.turn_down; MGCam.look(#{sx}, #{sy - 1}, 0.9)"; wait 30
        script "MGCam.back(0.6)"
        script "x = #{sx} + ($game_player.x <= #{sx} ? -2 : 2); MGScene.path_to($game_player, x, #{sy - 3}); x < #{sx} ? $game_player.turn_right : $game_player.turn_left"
        script "e = $game_map.events[4]; e.through = false; x = $game_player.x; MGScene.path_to(4, x, #{sy - 2}); x < #{sx} ? e.turn_right : e.turn_left"
        # suben: cada uno por su lado del trineo, de un salto, a su asiento (salta primero quien va al asiento del otro lado, por encima:
        # MGSled.board); el recuerdo de Naomi, si aun sigue, acaba; y, como en MGS1, fundido a blanco: ya sentados, ante la extension blanca
        script "x = $game_player.x; $game_player.turn_generic(x < #{sx} ? 6 : 4); $game_map.events[4].turn_generic(x < #{sx} ? 6 : 4)"
        script "MGSled.mount(#{sx}, #{sy}, [$game_player.character_name, $game_map.events[4].character_name], from: [$game_player, $game_map.events[4]]); [4, 12, 13, 14].each { |i| MGScene.hide(i) }"
        script "MGSled.board"
        wait 20
        script "pbWait(0.1) until MGNaomiMemory.done?"
        script "pbMEFade(1.5); MGFade.fade_out(white: true, secs: 1.5, back: 1.0)"
      })
      wait 30
      # (MGS1, el epilogo del guion en castellano, resumido): sentados en el trineo, antes de arrancar, la conversacion de cada final (los caribus, nuestros Sawsbuck de invierno: tiran
      # del trineo); las ultimas palabras de Naomi, que Snake recuerda, ya han salido al bajar (MGNaomiMemory, escape.rb)
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Meryl: Mira esa extensión blanca... Ya ha terminado todo, Snake."
        script "MGSled.face_each_other"                                # (se giran, cara a cara)
        say "Meryl: ¡Mira! He encontrado esto."
        say "Meryl le enseña una bandana."
        say "Snake: Guardémosla. Como recuerdo."
        say "Meryl: ¿De qué? ¿De una misión con éxito... o de cuando nos conocimos?"
        say "Snake: Un recuerdo de cómo vivir. Hasta hoy, solo había vivido para mí mismo. Sobrevivir era lo único que me importaba."
        say "Meryl: No solo a ti. Todo el mundo es así."
        say "Snake: Solo me sentía vivo cuando me enfrentaba a la muerte. No lo sé... tal vez está escrito en mis genes."
        say "Meryl: ¿Y ahora qué? ¿Qué dicen ahora tus genes sobre el futuro?"
        say "Snake: Quizás ya es hora de vivir por alguien más... alguien como tú. Quizás esa es la forma real de vivir."
        say "Meryl: Y... ¿adónde, Snake?"
        say "Snake: David. Me llamo David."
        say "Meryl: Vale. ¿Y adónde, Dave?"
        say "Snake: Creo que es hora de buscar un nuevo rumbo. Otro objetivo."
        say "Meryl: ¿Lo hallaremos?"
        say "Snake: Lo hallaremos. Sé que lo haremos."
        script "Pokemon.play_cry(:SAWSBUCK)"; wait 10
        say "Meryl: ¿Y ellos?"
        say "Snake: Sawsbuck. Para los aleutianos son símbolo de vida: con la primavera, su pelaje florece. Pronto llegará."
        say "Meryl: La nuestra..."
        say "Snake: La primavera da nueva vida a las cosas. Es la hora de soñar. Nunca me pareció tan bonita esta tierra... el cielo, los Sawsbuck... y sobre todo, tú."
        say "Meryl: Creo que me gustará esta nueva vida."
        say "Snake: Vamos. Y disfrutemos."
      }, proc {
        say "Otacon: Snake... por fin estamos fuera. Creía que nunca volveríamos a ver amanecer."
        say "Snake: Hasta hoy, solo había vivido para mí mismo. Sobrevivir era lo único que me importaba."
        say "Otacon: No solo a ti. Todo el mundo es así."
        say "Snake: Solo me sentía vivo cuando me enfrentaba a la muerte. Quizás esté escrito en mis genes."
        say "Otacon: ¿Y ahora qué?"
        say "Snake: Disfrutaré de la vida. En serio. ¿Y tú qué harás, Otacon? ¿Seguir investigando?"
        say "Otacon: No. Se acabaron la ciencia y la tecnología. Me dediqué a ellas porque no era bueno con la gente: me asustaba la gente... me asustaba la vida."
        say "Otacon: Pero por fin he aprendido a apreciarla, y ya no tengo miedo. Estoy cansado de ser siempre un espectador. Ahora quiero vivir."
        say "Snake: Nos parecemos más de lo que pensaba..."
        say "Snake: Mientras haya gobiernos fabricando armas nucleares, el mundo seguirá repitiendo los mismos errores."
        say "Otacon: Entonces iremos tras ellos. Fundaremos una organización contra armas como Metal Gear... La llamaremos Philanthropy."
        say "Snake: Philanthropy... Suena bien."
        say "Otacon: ¿Me dejas llevar el trineo?"
        say "Snake: No, gracias. Prefiero hacerlo yo."
        say "Otacon: No importa. ¿Adónde, Snake?"
        say "Snake: Otacon, mi nombre es David."
        say "Otacon: El mío es Hal, Dave."
        say "Snake: ¿Hal y Dave? Tiene su gracia."
      })
      # y arranca hacia abajo
      script "MGSled.face_each_other(false)"                           # (otra vez hacia delante)
      script "Pokemon.play_cry(:SAWSBUCK)"; wait 20
      script "MGSled.go; MGCredits.play(!$game_switches[#{SW_SUBMIT}], over: ->(dt) { MGSled.update(dt) })"
      script "$game_player.transparent = false; $game_player.instance_variable_set(:@always_on_top, false)"
      transfer 77, 13, 20, 2, fade: false
      wait 18
      say "¡Has completado Pokémon Metal Gear! El posjuego está disponible en Shadow Moses."
    })
  ev
end

build_blocks_map(json: "work/blocks/escape_tunel_blocks.json", tileset_id: 75, map_id: ESCAPE_TUNEL, name: "Escape Tunnel", bgm: "Huida",
                 events: escape_tunel_events, switches: {
                   SW_ESCAPE_DONE => "Escape: túnel completado"
                 })
build_blocks_map(json: "work/blocks/escape_salida_blocks.json", tileset_id: 76, map_id: ESCAPE_SALIDA, name: "Escape Exit", bgm: nil,
                 events: escape_salida_events, switches: {
                   SW_LIQUID_FOXDIE => "Escape: Liquid muerto por FoxDie",
                   SW_CRASHED => "Escape: choque hecho (jeeps volcados)",
                   SW_GAME_CLEARED => "Juego completado (posjuego)"
                 })
