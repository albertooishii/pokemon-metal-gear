# El crater de la isla Akun, la cima (posjuego, isla de Mewtwo, piso 5 de 5: docs/isla_mewtwo.md), mapa 141, tileset 84, hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/crater_blocks.py; boceto work/planos/crater_plano.py). Su ficha y sus salvajes (los Ditto, a la
# vista), en tools/pbs.rb. Por abajo, el paso del borde: baja a las laderas altas (tools/laderas.rb, su camino a la cima). El manantial y las
# pozas tibias curan poco a poco donde humean (MGHotSpring); su vapor y el de las fumarolas, fumarolas.rb.
# Mewtwo en su roca: la escena y su combate (mewtwo.rb). Por hacer (docs/isla_mewtwo.md): la grieta al corazon del volcan (grieta: el
# pasadizo del legendario).
# Uso: ruby tools/crater.rb (despues de los bloques del crater y de las laderas: cada uno lleva a la llegada del otro)
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball
require_relative "evlib"

CRATER = 141
CRATER_PTS = JSON.parse(File.read("work/blocks/crater_points.json"))

def crater_events
  ev = {}
  { 1 => ":MAXELIXIR", 2 => ":PPMAX", 3 => ":FULLRESTORE" }.each_with_index do |(id, item), i|   # (junto a la poza del oeste, a la del sureste
    ev[id] = item_ball(id, *CRATER_PTS["items"][i], item)                                         #  y al pie de la roca de Mewtwo)
  end
  ev.merge!(mewtwo_events)
  ev.merge!(unit_crater_events)
  # (el paso baja a las laderas sin carga: unidos abajo, connect_maps)
  ev
end

# La unidad del Presidente contra Mewtwo (el autor): tres soldados al pie de su roca, con el General Hardwick detras, y sus Pokemon de
# tipo Siniestro y Fantasma subidos a su altar, atacandole. Al entrar Snake en el crater se quita la musica y la camara va a la unidad y
# sube al altar: Mewtwo los tumba a todos con su onda expansiva (MGMewtwo.wave; sus entrenadores los recogen desde abajo) y se queda
# agotado. Hardwick sigue en pie, al otro lado del manantial; al acercarse Snake, le ve, Snake va hasta el y le reta (el combate de jefe,
# su equipo de 6). Vencido, la unidad huye por el desfiladero rodeando el agua, vuelve la musica y el equipo se cura; si pierde Snake, al
# volver, Hardwick le espera
SW_CRATER_WAVE, SW_HARDWICK = 275, 276                               # ya ha sido la onda de Mewtwo / Hardwick vencido en el crater
HARDWICK = 36
HARDWICK_AT = [36, 25]                                               # (en medio, tras sus hombres: el autor)
UNIT_SOLDIERS = { 30 => [34, 23], 31 => [36, 23], 32 => [38, 23] }  # (los soldados, abajo, cada uno bajo su Pokemon)
UNIT_MONS = { 33 => [:HOUNDOOM, 34, 15, [-1, 7]], 34 => [:ABSOL, 36, 15, [0, 6]], 35 => [:BANETTE, 38, 15, [1, 7]] }   # (en su altar, contra
#   el: el autor; y adonde los lanza su onda: al pie de la roca, delante de su soldado)
UNIT_ATTACKS = { 33 => [30, :DARKPULSE, "Pulso Umbrío", true], 34 => [31, :NIGHTSLASH, "Tajo Umbrío", false],   # (su soldado, su movimiento
                 35 => [32, :SHADOWBALL, "Bola Sombra", true] }                                               #   y si va de lejos)
MEWTWO_AT = [36, 13]
UNIT_EXIT = [36, 44]                                                 # (adonde huyen: el desfiladero, ya fuera de la vista)
def unit_flee(ids)                                                   # (corriendo, rodeando el manantial y a Snake, y desaparecen)
  ids.each { |i| script "MGDetour.run($game_map.events[#{i}], #{UNIT_EXIT.join(', ')}, 5, avoid: [[$game_player.x, $game_player.y]], dry: true)" }
  wait_moves
  ids.each { |i| script "MGScene.hide(#{i})" }
end
def unit_crater_events
  ev = {}
  UNIT_SOLDIERS.each do |id, (x, y)|                                # (de pie; tras la onda, tirados; vencido Hardwick, ya no estan)
    ev[id] = event(id, "Soldado", x, y, [page(graphic: "trainer_UNIDAD", dir: 8), page(graphic: "unidad_down", dir: 8, switch: SW_CRATER_WAVE, through: true),
                                         page(switch: SW_HARDWICK)])
  end
  UNIT_MONS.each do |id, (sp, x, y)|                                # (sus Pokemon, contra Mewtwo; tras la onda, de vuelta a su Poke Ball)
    ev[id] = event(id, sp.to_s.capitalize, x, y, [page(graphic: "Followers/#{sp}", dir: 8, step_anime: true), page(switch: SW_CRATER_WAVE)])
  end
  ev[HARDWICK] = event(HARDWICK, "Hardwick", *HARDWICK_AT, [page(graphic: "trainer_JEFEUNIDAD", dir: 8), page(switch: SW_HARDWICK)])
  # 1: al entrar en el crater, la onda
  wave = cmds {
    script "$game_player.straighten; pbBGMFade(1.0); $game_map.events[10].turn_down"   # (Mewtwo, de frente a los que le atacan: el autor)
    script "MGCam.look(36, 21.5, 1.8)"                                 # (los soldados, con Hardwick detras)
    wait 10
    say "Hardwick: ¡Mantened la presión! ¡Siniestro contra él, como dice el manual!"
    script "MGCam.look(36, 17.5, 1.0)"                                 # (sus Pokemon, en el altar, contra Mewtwo)
    UNIT_MONS.each do |id, (sp, _, _)|                                 # (uno tras otro, a la orden de su soldado: un paso hacia el, su
      sid, mv, name, ranged = UNIT_ATTACKS[id]                         #   movimiento, y la Barrera de Mewtwo lo para; y vuelve a su sitio)
      script "MGPop.say($game_map.events[#{sid}], '¡#{sp.to_s.capitalize}, #{name}!')"
      script "GameData::Species.play_cry(:#{sp})"
      move id, [:up]
      script "MGMoveAnim.play(:#{mv}, #{id}, #{MEWTWO_AT.join(', ')}#{', path: true' if ranged})"
      script "MGMewtwo.shield(10)"                                     # (su escudo lo para)
      move id, [:dir_fix_on, :down, :dir_fix_off]
    end
    say "Soldado de la unidad: ¡General, no le hacen nada! ¡Es como golpear un muro!"
    script "GameData::Species.play_cry(:MEWTWO)"
    say "Mewtwo: Basta."
    UNIT_MONS.each { |id, (*, (dx, dy))| move_nowait id, [:through_on, :dir_fix_on, [:script, "self.jump_speed = 5"], [:jump, dx, dy]] }   # (la onda los lanza por los
    script "MGMewtwo.wave(10)"                                         #   aires, de espaldas, hasta el pie de la roca, y tumba a los soldados)
    UNIT_SOLDIERS.each_key { |id| script "MGScene.down(#{id}, 'unidad_down')" }
    wait_moves
    wait 16
    UNIT_MONS.each_key { |id| script "pbSEPlay('Battle recall'); MGScene.vanish(#{id}, 0.3)"; wait 6 }   # (y sus entrenadores, desde el
    #                                                                     suelo, los devuelven a su Poke Ball)
    script "$game_map.events[10].instance_variable_set(:@step_anime, false)"   # (Mewtwo, agotado: deja de flotar; de frente, el autor)
    switch SW_CRATER_WAVE, true
    wait 30
    script "MGCam.look(36, 21.5, 1.0)"
    say "Hardwick: ...Ja. Lo ha dado todo. Ahora es nuestro."
    script "MGCam.back(1.4)"
    self_switch "A", true
  }
  ev[37] = zone_call(37, "La unidad contra Mewtwo", "!$game_switches[#{SW_CRATER_WAVE}] && $game_player.y <= 44", wave)   # (pasado el desfiladero, antes del agua)
  # 2: al acercarse Snake a Hardwick, el reto (y otra vez si Snake perdio)
  near = "($game_player.x - #{HARDWICK_AT[0]}).abs + ($game_player.y - #{HARDWICK_AT[1]}).abs <= 7"
  again = "$game_self_switches[[#{CRATER}, 38, 'C']]"
  challenge = cmds {
    script "$game_player.straighten; pbBGMFade(1.0); $game_map.events[10].turn_down"
    script "$game_map.events[#{HARDWICK}].turn_toward_player; MGScene.alert(#{HARDWICK})"
    wait 20
    if_else(again, proc { say "Hardwick: ¿Otra vez usted, Snake? El clon sigue siendo nuestro." },
            proc { say "Hardwick: Vaya, vaya. El famoso Solid Snake. Llega tarde a la fiesta." })
    script "MGScene.come($game_player, #{HARDWICK}, gap: 2)"
    say "Snake: Déjalo en paz, Hardwick. Ya has visto de lo que es capaz."
    say "Hardwick: Lo que he visto es el arma más poderosa del mundo, agotada y a mis pies. Costó más que toda esta isla."
    say "Hardwick: Un arma que piensa, que obedece y que no pide pensión. El sueño de cualquier ejército."
    say "Snake: No es un arma. Es un ser vivo que no pidió nacer."
    say "Hardwick: ¡Ja! Igual que usted, Snake. Y mírese: haciendo justo aquello para lo que le crearon."
    say "Hardwick: Si lo quiere, tendrá que pasar por encima de mi cadáver. ¡A mis órdenes!"
    self_switch "C", true
    if_else('TrainerBattle.start(:JEFEUNIDAD, "Hardwick")', proc {
      say "Hardwick: Imposible... Una unidad entera... vencida por un solo hombre."
      say "Hardwick: ¡Retirada! ¡Todos abajo, ya!"
      script "#{UNIT_SOLDIERS.keys.inspect}.each { |i| e = $game_map.events[i]; e.instance_variable_set(:@character_name, 'trainer_UNIDAD'); " \
             "e.instance_variable_set(:@step_anime, false); e.turn_down }"
      wait 10
      unit_flee(UNIT_SOLDIERS.keys)
      say "Hardwick: Quédese con el clon, Snake. Pero el Presidente no olvida. Siempre habrá otro como yo."
      unit_flee([HARDWICK])
      switch SW_HARDWICK, true
      script "$game_map.autoplay"
      script "MGVial.boss_heal"
      self_switch "A", true
    }, proc { self_switch "B", false })
  }
  ev[38] = zone_call(38, "Hardwick", "$game_switches[#{SW_CRATER_WAVE}] && !$game_switches[#{SW_HARDWICK}] && #{near}", challenge)
  ev
end

# Mewtwo en su roca (el texto, aprobado por el autor): al pisar su cima la primera vez, la escena con la telepatia y el combate (MGMewtwo,
# mewtwo.rb: un legendario que se puede capturar); si no se le captura, vuelve a su roca y, al hablarle, se repite. Abajo, junto al
# manantial, el corro de Ditto (los clones fallidos que huyeron con el): se quedan en el crater
SW_MEWTWO = 273                                                      # Mewtwo capturado (MGMewtwo::SW_CAUGHT)
def mewtwo_fight(id)                                                 # (el combate y lo de despues: capturado, se va de su roca)
  proc {
    script "MGMewtwo.battle"
    if_else("MGMewtwo.caught?", proc {
      say "Mewtwo: Hacía mucho que nadie me miraba sin miedo."
      say "Mewtwo: Iré contigo, Snake. Pero no como un arma."
      say "Mewtwo: En el laboratorio donde nací quedaron dos piedras que llevan mi nombre. Llévame allí."
    }, proc {
      move id, [:turn_up]                                            # (vuelve a su roca, de espaldas, mirando el manantial)
    })
  }
end
def mewtwo_events
  mx, my = CRATER_PTS["mewtwo"]
  ev = {}
  rematch = cmds {
    move 10, [:turn_down]
    script "Pokemon.play_cry(:MEWTWO)"
    say "Mewtwo: Todavía no he visto lo que busco. Otra vez."
    instance_exec(&mewtwo_fight(10))
  }
  ev[10] = event(10, "Mewtwo", mx, my, [page(graphic: "Followers/MEWTWO", dir: 8, step_anime: true, list: rematch),
                                         page(switch: SW_MEWTWO)])
  scene = cmds {
    move -1, [:turn_up]
    wait 20
    move 10, [:turn_down]
    script "Pokemon.play_cry(:MEWTWO)"
    wait 10
    say "Mewtwo: Te has puesto entre ellos y yo, Snake. ¿Por qué?"
    say "Snake: Porque nadie debería ser el arma de nadie. ...¿Sabes cómo me llamo?"
    say "Mewtwo: Liquid lo decía cada noche, al otro lado del cristal. «Mi hermano», decía. «El que se lo quedó todo.»"
    say "Mewtwo: Ahora él ya no está. Y ya los has visto: los hombres del Presidente vienen a encerrar al arma. Como siempre."
    say "Snake: No he venido a encerrarte."
    say "Mewtwo: Todos dicen eso antes de lanzar una Poké Ball."
    say "Mewtwo: Mira ahí abajo. Los Ditto. Los primeros que salieron de un tanque, los que nadie quiso. Me siguieron hasta este volcán."
    say "Mewtwo: Aquí nadie los obliga a copiar a nadie. Pueden ser lo que quieran ser."
    say "Snake: Tú también."
    say "Snake: Liquid creía que los genes lo deciden todo. Que nacimos para cumplir lo que llevamos dentro."
    say "Snake: Se equivocaba. No somos lo que hicieron de nosotros, sino lo que hacemos con ello."
    say "Mewtwo: Palabras. Liquid también tenía muchas."
    say "Mewtwo: Las aguas de este cráter ya me han devuelto las fuerzas."
    say "Mewtwo: Si de verdad no eres como él... demuéstramelo. Lucha conmigo, Snake. Con todo lo que tienes."
    instance_exec(&mewtwo_fight(10))
    self_switch "A", true
  }
  top = CRATER_PTS["cima_entry"]                                    # (lo alto de la escalera: al pisar la cima)
  ev[11] = zone_call(11, "Mewtwo, la cima", "$game_switches[#{SW_HARDWICK}] && $game_player.x.between?(#{top[0]}, #{top[1]}) && " \
                                           "$game_player.y <= #{top[2]} && !MGMewtwo.caught?", scene)   # (con la unidad ya fuera)
  CRATER_PTS["dittos"].each_with_index do |(x, y), i|               # (el corro de Ditto, junto al manantial: cuando se va la unidad; mientras,
    ev[12 + i] = event(12 + i, "Ditto", x, y, [page, page(graphic: "Followers/DITTO", dir: [2, 4, 6][i % 3], step_anime: true, switch: SW_HARDWICK)])
  end                                                               #  escondidos arriba, detras de Mewtwo)
  [[34, 11], [36, 10], [38, 11]].each_with_index do |(x, y), i|
    ev[15 + i] = event(15 + i, "Ditto", x, y, [page(graphic: "Followers/DITTO", dir: 2, step_anime: true), page(switch: SW_HARDWICK)])
  end
  ev
end

# el vapor del manantial, de las pozas y de las fumarolas (fumarolas.rb): en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]})
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[CRATER] = CRATER_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

build_blocks_map(json: "work/blocks/crater_blocks.json", tileset_id: 84, map_id: CRATER, name: "Akun Island Crater", bgm: "Islands",
                 bgs: ["Viento helado", 35], events: crater_events, switches: { SW_MEWTWO => "Mewtwo capturado", SW_CRATER_WAVE => "Cráter: la onda de Mewtwo contra la unidad",
                             SW_HARDWICK => "Cráter: Hardwick vencido" })
# unido sin carga a las laderas (el autor): el borde de abajo del crater, en su paso, con el de arriba de las laderas, en su camino; la nieve
# sigue de un mapa al otro (crater_blocks.py: la fase de sus texturas)
connect_maps("Crater de la isla Akun (#{CRATER}) - Laderas (140)", CRATER, "S", CRATER_PTS["south"][0][0], 140, "N",
             JSON.parse(File.read("work/blocks/laderas_points.json"))["north"][0][0])
