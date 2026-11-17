#===============================================================================
# Pokemon Metal Gear: el minijuego de Vulcan Raven en el almacen frigorifico (mapa 122; tools/almacen_raven_events.rb), antes del combate.
# Raven recorre los pasillos entre los montones de contenedores con su Mamoswine delante, que le hace de Vulcan (va a donde vio a Snake por
# ultima vez o, si no, de un cruce a otro, casi siempre al que mas le acerca a el: CHASE; en el mas cercano, se queda un rato mirando hacia el). Si le ve (su
# alcance, reach_cells: hacia donde mira, el pasillo entero en el que esta, todo su ancho, cada fila o columna hasta lo primero que no se
# pisa; en el radar, como el cono de los soldados: azul y, si estas dentro, rojizo, con el "!" al entrar), se para, su Mamoswine se le pone delante y le suelta una rafaga de Carambano: 1/6 de los PS
# de todo el equipo (como los disparos de Wolf en
# el campo nevado: sin nadie en pie, GAME OVER y otra vez desde la puerta 6). Cuatro maneras de herirle (su vida: HITS golpes):
#   - un golpe: pegado a el (no a su Mamoswine), boton A (como a Wolf y a Mantis). Quita menos que lo demas (PUNCH).
#   - C4 en las cajas (como con Ocelot: MGCharge, c4.rb): con A ante un monton se pega y con A otra vez estalla; si Raven esta cerca
#     (C4_NEAR), le alcanza. A Snake, si esta al lado, tambien.
#   - el Nikita: un Pokemon electrico o con el Electrizador (MGElectric.runner) se envia con A y se le maneja (MGPokeRun) un rato (FUEL);
#     pegado a Raven, con A le suelta una descarga (los rayos del pasillo electrificado: MGCurrent.discharge; a su Mamoswine, de tierra, no
#     le hace nada). Si Raven le ve, le dispara (como a Snake: 1/6 a todo el equipo) y, si el cae (o ya estaba debilitado: puede ir asi,
#     como con las MO), vuelve. Snake espera donde estaba.
#   - el francotirador: con un Pokemon que lleve el Telescopio o tenga Francotirador (MGWolfDuel.shooter), al principio de un pasillo
#     (en el hueco entre el ultimo monton y la pared, mirando a lo largo: snipe_zone) se saca la mira con A: como en el duelo con Wolf, el
#     Pokemon sale como en las MO y se pone a su lado (aim); la mira (la de Wolf) solo recorre ese pasillo; A dispara y B la quita (y el
#     Pokemon vuelve a su Poke Ball). Raven sigue a lo suyo: si ve a Snake, le dispara.
# Cada golpe, furioso y sin pararse, corre a empujar el contenedor de delante del monton mas cercano: cae girado en el hueco de debajo
# y corta ese tramo de pasillo, y su monton se queda con su hueco (el de MGS1 es de dos alturas; el nuestro, de una). Nunca deja una zona
# sin salida (el autor: que no se quede atascado; como solo caen en los pasillos de lado a lado, en un cruce no hay mas de dos); despues
# huye corriendo a esconderse lejos y, al rato, vuelve a por el (retreating?). Desde el golpe hasta que se esconde, ni dispara ni se le
# puede dar (guarded?: el autor, si no, se le daba una y otra vez desde lejos). De debajo del que cae sale una racion, de las del rapel,
# que cura al momento al pisarla (MGRappel.eat_ration; su casilla, la del pasillo mas cerca, donde se ve: tools/blocks/almacen_raven_blocks.py). Las baldosas del hueco y lo que tapa cada uno: Data/mg_raven.rxdata (tools/almacen_raven.rb); el contenedor girando,
# Graphics/Pictures/raven_contenedor (tools/contenedor_girado.py). Sin vida, el combate (la pagina B de su escena), con sus
# Pokemon a la mitad. Arriba, las barras de MGS1; Duel; las puertas, bloqueadas (MGBossLock).
#===============================================================================
module MGRaven
  MAP, RAVEN_EV, SCENE_EV, STAND_EV, MATE_EV = 122, 30, 31, 32, 33   # (MATE: su Mamoswine, la ametralladora: Carambano)
  HITS = 6                                        # su vida, en golpes de C4, descargas o disparos
  PUNCH = 0.5                                     # lo que quita un golpe de Snake, de cerca (el autor: menos que lo demas)
  SPEED = 2.8                                     # (Snake anda a 3)
  AIM = 0.7..1.1                                  # lo que tarda en disparar desde que le ve
  COOL = 1.6                                      # entre dos rafagas
  HUNT = 8.0                                      # lo que tarda en olvidar donde le vio
  HIT = 1.0 / 6
  C4_NEAR = 2
  FUEL = 15.0                                     # el recorrido del Pokemon electrico
  RELOAD = 1.2                                    # entre dos disparos con la mira
  VAISLES = [7, 17, 27, 37]                       # los pasillos de arriba abajo (4 de ancho) y los de lado a lado (3 de alto), de la
  HAISLES = [4, 12, 20, 28]                       #   pared a la pared (tools/blocks/almacen_raven_blocks.py)
  TOP, BOTTOM, LEFT, RIGHT = 4, 30, 1, 46
  DIRS = { 2 => [0, 1], 4 => [-1, 0], 6 => [1, 0], 8 => [0, -1] }
  module_function

  def now = System.uptime
  def here? = $game_map&.map_id == MAP
  def active? = here? && !!@on
  def scope? = !@scope.nil?                                                # (con la mira)
  def hits = @hits || 0
  def raven = $game_map.events[RAVEN_EV]
  def mate = $game_map.events[MATE_EV]
  def pair = [raven, mate]
  def near_pair?(x, y, d) = pair.any? { |e| [(e.x - x).abs, (e.y - y).abs].max <= d }   # (a esa distancia de Raven o de su Mamoswine)
  def data = (@data ||= (File.exist?("Data/mg_raven.rxdata") ? load_data("Data/mg_raven.rxdata") : { "spots" => [] }))
  def snake_xy = MGPokeRun.active? && (e = MGPokeRun.stand) ? [e.x, e.y] : [$game_player.x, $game_player.y]   # (donde esta Snake)

  # empieza (desde su escena; o otra vez, tras un GAME OVER)
  def start
    reset
    @on = true; @hits = 0
    r = raven; r.move_speed = SPEED; r.through = false
    m = mate; m.move_speed = SPEED; m.through = true                      # (Raven pasa por su lado; a Snake no le deja: Game_Player, abajo)
    @lead = nil
    pbBGMPlay("Duel")
    bars
    MGIntro.instructions(["Vulcan Raven recorre el almacén con su Mamoswine, que te ametralla con Carámbano.",
                          "Hiérele con el botón A:",
                          "- Pegado a él, golpéale.",
                          "- Ante las cajas, pega el C4; otra vez, detónalo.",
                          "- Envía a un Pokémon eléctrico (o con el Electrizador) y, pegado a él, suelta una descarga.",
                          "- Al principio de un pasillo, apunta con un Pokémon que lleve el Telescopio o tenga Francotirador."])
    @next_shot = now + 1.5
  end

  # al montar el mapa (entrar, GAME OVER, cargar partida): todo como estaba; si la pelea no se ha ganado, su escena la vuelve a empezar
  SW_DONE = 236                                   # (Raven, vencido)
  def reset
    if $game_switches && !$game_switches[SW_DONE]                          # (la escena vuelve a empezar la pelea)
      %w[A B].each { |c| $game_self_switches[[MAP, SCENE_EV, c]] = false }
    end
    @on = false; @aim = @burst = @scope = @push = @retreat = @reach = nil; @path = nil; @seen = nil; @shove = false
    MGCharge.clear(@charges ||= [])
    (@fallen || []).each { |f| f[:spr].dispose }; @fallen = []
    (@rations || []).each { |q| q[:spr].dispose }; @rations = []
    @fx&.each { |s, *| s.bitmap&.dispose; s.dispose }; @fx = []
    @trace&.bitmap&.dispose; @trace&.dispose; @trace = nil
    close_scope
    @bars&.hide
    hide_hint
  end
  def hide_hint = (MGHint.show(nil) if @hint; @hint = false; @hint_was = nil)   # (y que el siguiente se vuelva a poner)

  def bars = (@bars ||= MGBars.new).boss(active?, "RAVEN", 1 - (hits / HITS.to_f))   # (barras.rb)

  #-----------------------------------------------------------------------------
  # sus escenas (tools/almacen_raven_events.rb). La llegada (MGS1): al entrar, los Pokemon cuervo rodean a Snake, de cerca (swarm: con el
  # zoom, solo el y ellos) y se van (scatter); entonces se ve a Raven de pie sobre el monton de delante de la puerta 6, con su Mamoswine al
  # lado, y los dos saltan al suelo (leap); su tatuaje brilla y un cuervo se le posa a Snake en el hombro, que no puede moverse, con la
  # vista distorsionada como con Mantis (shoulder, MGWarp de mantis.rb), y le marca la cara (peck) hasta que se va (unshoulder); tras la
  # charla, los dos se van por el pasillo (away) y empieza la pelea. Tras el combate, en negro, Raven herido con Snake delante
  PERCH, MATE_PERCH, LAND, MATE_LAND, AWAY = [23, 24], [25, 24], [23, 28], [25, 28], [[18, 22], [18, 21]]
  CROWS = { 34 => :MURKROW, 35 => :MURKROW, 36 => :CORVISQUIRE, 37 => :MURKROW, 38 => :HONCHKROW, 39 => :MURKROW }   # (los del corro)
  SHOULDER_EV = 40                                                          # (el del hombro)
  RING = [[-2, 0], [-1, -1], [1, -1], [2, 0], [1, 1], [-1, 1]]             # el corro, alrededor de Snake (lo que se ve con el zoom)
  HALLUCINATION = Color.new(40, 50, 90, 80)                                 # (el tinte de la vista distorsionada: el de los cuervos)

  def stage_arrival                                                         # (los dos, encima de la tapa del monton)
    [[raven, PERCH], [mate, MATE_PERCH]].each { |e, xy| e.moveto(*xy); e.turn_down; e.instance_variable_set(:@always_on_top, true) }
  end
  def crow_cry = Pokemon.play_cry(CROWS.values.sample, 0, rand(55..80), rand(88..112))
  def no_signpost = ($scene.spriteset&.getAnimations || []).each { |s| s.dispose if s.is_a?(LocationWindow) }   # (el cartel del mapa, fuera)
  def swarm
    no_signpost                                                                                 # (el autor: los cuervos nada mas entrar;
    p = $game_player; ids = CROWS.keys                                                          #   el cartel del mapa tapaba el zoom)
    ids.each_with_index { |id, i| MGScene.show(id, "Followers/#{CROWS[id]}", p.x + (RING[i][0] * 3), p.y - 8) }
    MGZoom.at(p.x + 0.5, p.y, 3)
    ring = ->(k) { ids.each_with_index.to_h { |id, i| dx, dy = RING[(i + k) % RING.size]; [id, [p.x + dx, p.y + dy]] } }
    pbSEPlay("Anim/PRSFX- Gust", 80); crow_cry
    MGFly.go(ring.(0), 1.0, arc: 0.4)
    1.upto(6) { |k| crow_cry if k.odd?; pbSEPlay("Anim/PRSFX- Wing Attack#{1 + (k % 2)}", 50) if k.even?; MGFly.go(ring.(k), 0.4, arc: 0.3) }
  end
  def scatter
    p = $game_player; crow_cry; pbSEPlay("Anim/PRSFX- Gust", 70)
    MGFly.go(CROWS.keys.each_with_index.to_h { |id, i| [id, [p.x + (RING[i][0] * 4), p.y - 10]] }, 1.0, arc: 0.5)
    CROWS.each_key { |id| MGScene.hide(id) }
    MGZoom.off
  end
  def leap
    r = raven; m = mate
    [[r, LAND], [m, MATE_LAND]].each { |e, (x, y)| e.jump(x - e.x, y - e.y) }
    pbWait(0.05) while r.jumping? || m.jumping?
    [r, m].each { |e| e.instance_variable_set(:@always_on_top, false) }
    $game_screen.start_shake(4, 12, 8); pbSEPlay("Rock Smash", 70, 60); Pokemon.play_cry(:MAMOSWINE, 0, 60)
  end
  def shoulder
    p = $game_player
    pbSEPlay("Saint6", 70, 60); $game_screen.start_flash(Color.new(120, 140, 210, 170), 14)   # (su tatuaje brilla)
    MGWarp.on(HALLUCINATION)
    MGScene.show(SHOULDER_EV, "Followers/MURKROW", p.x + 4, p.y - 7)
    crow_cry; MGFly.go({ SHOULDER_EV => [p.x, p.y] }, 1.1, arc: 0.6)
    $game_map.events[SHOULDER_EV].turn_generic(p.direction)
  end
  def peck                                                                  # (le hace una herida en la mejilla)
    c = $game_map.events[SHOULDER_EV]; c.jump(0, 0)
    pbSEPlay("Anim/PRSFX- Peck", 80); $game_screen.start_flash(Color.new(200, 30, 30, 120), 8)
    pbWait(0.05) while c.jumping?
  end
  def unshoulder
    p = $game_player; crow_cry
    MGFly.go({ SHOULDER_EV => [p.x - 4, p.y - 9] }, 1.0, arc: 0.5); MGScene.hide(SHOULDER_EV)
    MGWarp.off
  end
  def away
    r = raven
    MGDetour.run(mate, *AWAY[1], 4); MGDetour.run(r, *AWAY[0], 4)
    pbWait(0.05) while [r, mate].any?(&:move_route_forcing)
  end
  # sin vida en el minijuego (su escena, la pagina B): en negro, arriba, Raven delante de la puerta 7 (la salida, a su espalda) con su
  # Mamoswine al lado, y Snake delante de el; ahi, sus frases y el combate (el autor)
  END_AT, MATE_END, SNAKE_END = [23, 4], [24, 4], [23, 6]
  def stage_end
    r = raven; m = mate; p = $game_player
    MGFade.fade_out                                                         # (fundido.rb vuelve solo)
    t = System.uptime; pbWait(0.05) while [r, m, p].any? { |e| e.moving? || e.move_route_forcing } && System.uptime - t < 3   # (que acaben su paso)
    r.moveto(*END_AT); r.turn_down; r.move_speed = SPEED
    m.moveto(*MATE_END); m.turn_down; m.transparent = false
    p.mg_set_crouch(false); p.moveto(*SNAKE_END); p.turn_up
    p.center(p.x, p.y)
  end
  # tras el combate (el autor): Raven sentado (Characters/raven_sentado, si esta; si no, el suyo), con su sangre debajo (la mancha roja
  # de la tortura: su evento, de numero mas bajo, se dibuja bajo el) y Snake delante. back: de vuelta del recuerdo (en blanco), con el
  # Murkrow ya en su hombro
  BLOOD_EV, PERCH_EV = 9, 42
  def stage_death(back: false)
    MGFade.fade_out if !back                                                # (fundido.rb vuelve solo)
    r = raven; mate.transparent = true; r.moveto(*END_AT); r.turn_down; r.transparent = false
    MGScene.pose(r, "raven_sentado") if pbResolveBitmap("Graphics/Characters/raven_sentado")
    MGScene.show(BLOOD_EV, "mancha_ketchup", r.x, r.y + 1, 8)              # (la mas grande, a sus pies: en su casilla quedaba sobre la puerta)
    perch(true) if back
    p = $game_player
    spot = [[0, 1], [-1, 0], [1, 0], [0, -1]].map { |dx, dy| [r.x + dx, r.y + dy] }.find { |x, y| $game_map.passable?(x, y, 0) }
    p.moveto(*spot) if spot
    p.turn_generic(r.x > p.x ? 6 : r.x < p.x ? 4 : r.y > p.y ? 2 : 8); r.turn_toward_player
    p.center(p.x, p.y)
  end
  # un Murkrow llega volando, graznando, y se le posa en el hombro: a su derecha en pantalla, mirandole (el autor; como el de Snake en su
  # llegada). now: ya posado
  def perch(now = false)
    r = raven
    return MGScene.show(PERCH_EV, "Followers/MURKROW", r.x, r.y, 4) if now
    MGScene.show(PERCH_EV, "Followers/MURKROW", r.x + 6, r.y - 7, 4)
    crow_cry; MGFly.go({ PERCH_EV => [r.x, r.y] }, 1.4, arc: 0.6); crow_cry
    $game_map.events[PERCH_EV].turn_left
  end
  # mientras se despide (sus ultimas frases), van llegando Pokemon cuervo, de dos en dos, y se le posan encima hasta taparle (k: la tanda)
  COVER = [[-14, -6], [14, -8], [-8, -30], [12, -34], [0, -18], [-18, -24]]   # (donde se le posan, en px)
  def gather(k)
    r = raven; ids = CROWS.keys[k * 2, 2]
    ids.each_with_index do |id, i|
      MGScene.show(id, "Followers/#{CROWS[id]}", r.x + (i == 0 ? -6 : 6), r.y - 7, i == 0 ? 6 : 4)
      e = $game_map.events[id]; e.x_offset, e.y_offset = COVER[(k * 2) + i]
    end
    crow_cry; MGFly.go(ids.to_h { |id| [id, [r.x, r.y]] }, 1.2, arc: 0.5); crow_cry
  end
  # los Pokemon cuervo se lo llevan: graznidos y, en negro, ya no esta (ni los cuervos; queda su sangre)
  def crows_take
    %i[MURKROW HONCHKROW MURKROW MURKROW].each_with_index { |sp, i| Pokemon.play_cry(sp, 0, 70, 90 + (i * 6)); pbWait(0.35) }
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 16); pbWait(0.6)
    MGScene.hide(RAVEN_EV); MGScene.hide(PERCH_EV)
    CROWS.each_key { |id| MGScene.hide(id); e = $game_map.events[id]; e.x_offset = e.y_offset = 0 }
    %i[HONCHKROW MURKROW].each { |sp| Pokemon.play_cry(sp, 0, 55, 85); pbWait(0.4) }
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 16); pbWait(0.6)
  end

  def fallen_cell?(x, y) = (@fallen || []).any? { |f| f[:cells].include?([x, y]) }
  def hole_cell?(x, y) = (@fallen || []).any? { |f| f[:hole].include?([x, y]) }

  #-----------------------------------------------------------------------------
  # cada fotograma
  def update
    return if !here?
    draw_fx
    return if !@on
    bars
    hint
    return if pbMapInterpreterRunning? || $game_temp.message_window_showing || $game_temp.in_menu || @busy
    @busy = true
    begin
      tick
    ensure
      @busy = false
    end
  end

  def tick
    MGCharge.draw(@charges)
    alarm
    scope_input if @scope                                                  # (con la mira, Raven sigue a lo suyo: si ve a Snake, le dispara)
    rations_tick
    return pushing if @push
    runner_tick if MGPokeRun.active?
    raven_tick
  end

  def raven_tick
    r = raven
    follow
    return if r.moving? || r.jumping?                                      # (el saltito del golpe)
    return firing if @burst
    return aiming if @aim
    if now >= @next_shot && !guarded? && (t = target)                     # le ve: se para, le apunta y su Mamoswine se le pone al lado
      xy = t == :runner ? [$game_player.x, $game_player.y] : snake_xy
      @aim = { who: t, at: now + rand(AIM) }; face(r, xy); to_front(xy)
      return
    end
    return shove if @shove == true                                         # (furioso: elige el contenedor y va a por el)
    return push if @shove && ([r.x, r.y] == @shove[:cell] || now - @shove[:t0] > 8)
    walk
    follow                                                                 # (su Mamoswine, en el mismo fotograma que el: si no, se paraba uno
  end                                                                      #   a cada casilla y, al pararse, Essentials le reinicia el paso: tirones)

  # a quien ve: a Snake o al Pokemon enviado (:snake, :runner o nil); si a los dos, al que tiene delante (sin darse la vuelta) y, si no, al
  # mas cercano (el autor: con Snake a su lado, se volvia hacia el Pokemon de detras)
  def target
    r = raven; fx, fy = DIRS[r.direction]
    seen = []
    seen << [:runner, $game_player.x, $game_player.y] if MGPokeRun.active? && sees?($game_player.x, $game_player.y)
    seen << [:snake, *snake_xy] if sees?(*snake_xy)
    seen.min_by { |_, x, y| [((x - r.x) * fx) + ((y - r.y) * fy) > 0 ? 0 : 1, (x - r.x).abs + (y - r.y).abs] }&.first
  end
  # si ve (x, y): en su alcance (y se acuerda de donde)
  def sees?(x, y) = in_reach?(x, y) && (@seen = [[x, y], now]; true)
  def in_reach?(x, y) = reach_cells.include?([x, y])
  # su alcance (el autor: una fila o columna completa, como el cono de los soldados en el radar): hacia donde mira, el pasillo entero en el
  # que esta, todo su ancho (4 columnas los de arriba abajo, 3 filas los de lado a lado; fuera de ellos, su fila o columna), cada una
  # hasta lo primero que no se pisa (un monton, un contenedor caido, la pared). Lo de su lado, no: se le puede pillar por la espalda
  def reach_cells
    r = raven; key = [r.x, r.y, r.direction, @fallen.size]
    return @reach[1] if @reach && @reach[0] == key
    fx, fy = DIRS[r.direction]
    lanes = if fx == 0 then (VAISLES.map { |a| a..(a + 3) }.find { |a| a.cover?(r.x) } || [r.x]).map { |x| [x, r.y] }
            else (HAISLES.map { |a| a..(a + 2) }.find { |a| a.cover?(r.y) } || [r.y]).map { |y| [r.x, y] }
            end
    cells = lanes.flat_map do |x, y|
      out = []
      loop { x += fx; y += fy; break if !$game_map.valid?(x, y) || !$game_map.passable?(x, y, 0); out << [x, y] }
      out
    end
    (@reach = [key, cells])[1]
  end
  # te puede dar (en su alcance, sin huir): su cono, en rojizo (radar.rb); al entrar, su "!" (como los soldados)
  def danger? = active? && !guarded? && (in_reach?(*snake_xy) || (MGPokeRun.active? && in_reach?($game_player.x, $game_player.y)))
  def alarm
    d = danger?
    if d && !@danger && now >= (@alarm_at || 0)
      $scene.spriteset($game_map.map_id)&.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, raven.x, raven.y, true, 3)
      pbSEPlay("MGS alert"); @alarm_at = now + 1.0
    end
    @danger = d
  end
  # de a a b, a lo largo de un pasillo: en su fila o columna o a wide casillas de ella, sin nada que no se pise en medio
  def in_line?((ax, ay), (bx, by), wide)
    dx, dy = bx - ax, by - ay
    n, side = dx.abs >= dy.abs ? [dx.abs, dy.abs] : [dy.abs, dx.abs]       # (a lo largo y hacia un lado)
    return false if n == 0 || side > wide
    (1...n).all? { |k| $game_map.passable?(ax + (dx * k / n.to_f).round, ay + (dy * k / n.to_f).round, 0) }
  end

  def aiming
    r = raven; t = @aim[:who]
    xy = t == :runner ? [$game_player.x, $game_player.y] : snake_xy
    return (@aim = nil; shout) if !sees?(*xy)                              # (se ha escondido a tiempo)
    return if now < @aim[:at]
    @burst = { who: t, xy: xy, t0: now, n: 0 }; @aim = nil
  end

  # la rafaga: el Carambano de su Mamoswine, tres esquirlas de hielo seguidas hasta el blanco; el golpe, con la primera
  def firing
    b = @burst; e = now - b[:t0]
    (mate.turn_toward_player; face(mate, b[:xy])) if b[:n] == 0
    while b[:n] < 3 && e >= b[:n] * 0.09
      pbSEPlay("Anim/Ice2", 85, 110 - (b[:n] * 10)); b[:n] += 1
      tracer(*b[:xy])
      if b[:n] == 1
        $game_screen.start_shake(4, 16, 10); MGRumble.pulse(150, 0.5)
        b[:who] == :runner ? hurt_runner : hurt_snake
        return if !@on
      end
    end
    (@burst = nil; @next_shot = now + COOL) if e >= 0.4
  end

  def hurt_snake
    pbMGHurtParty(HIT, true)
    lost if $player.able_pokemon_count == 0
  end
  def hurt_runner
    return if !MGPokeRun.hurt(HIT)
    $player.able_pokemon_count == 0 ? lost : MGPokeRun.finish
  end

  def lost                                                                 # sin nadie en pie: GAME OVER (al continuar, otra vez la pelea)
    reset
    pbStartOver(true)
  end

  #-----------------------------------------------------------------------------
  # andar: si le ve, quieto (le dispara); si le vio hace poco, al cruce de donde le vio; si no, a otro cruce de pasillos, uno de los de al lado
  def walk
    r = raven; hide = retreating?
    return watch(r) if !@shove.is_a?(Hash) && !hide && sees?(*snake_xy)     # (si le ve, no se le acerca: se queda y le dispara; el autor)
    goal = if @shove.is_a?(Hash) then @shove[:cell]
           elsif hide then @retreat[:goal]                                 # (herido, a esconderse)
           elsif @seen && now - @seen[1] < HUNT then cross_near(@seen[0])  # (si no, al cruce de donde le vio)
           end
    if hide && goal == [r.x, r.y]                                          # (ya escondido: quieto un rato, mirando hacia el)
      (@retreat[:in] = true; @retreat[:until] = now + HIDE; r.move_speed = SPEED) if !@retreat[:in]
      return watch(r)
    end
    goal = nil if goal == [r.x, r.y]
    @seen = nil if !goal && @seen
    if goal && @goal != goal then @goal = goal; @path = nil end
    if !@path || @path.empty?
      @goal ||= goal || next_cross(r)
      return watch(r) if @goal == [r.x, r.y]
      @path = route([r.x, r.y], @goal)
      (@goal = nil; @path = nil; return) if !@path || @path.empty?
    end
    nx, ny = @path.first
    return (@path = nil) if !free?(nx, ny, r)                                # (algo en medio: otro camino)
    @path.shift; step_to(r, [nx, ny])
    @lead = @path.first || [nx + DIRS[r.direction][0], ny + DIRS[r.direction][1]]   # (su Mamoswine, una casilla por delante)
    (@last_cross = @goal; @goal = nil) if @path.empty?
  end

  def cross_near((x, y)) = crosses.min_by { |cx, cy| (cx - x).abs + (cy - y).abs }
  def crosses = (VAISLES.map { |x| x + 1 }.product(HAISLES.map { |y| y + 1 }))
  def next_cross(r)                                                        # (el autor: que venga a por Snake; casi siempre, el de al lado
    here = crosses.min_by { |x, y| (x - r.x).abs + (y - r.y).abs }         #   que mas le acerca a el, y si no, otro: asi se le puede emboscar)
    near = crosses.select { |x, y| [(x - here[0]).abs, (y - here[1]).abs].sort == [0, 8] || [(x - here[0]).abs, (y - here[1]).abs].sort == [0, 10] }
    near.reject! { |c| c == @last_cross } if near.size > 1
    sx, sy = snake_xy
    return near.empty? ? here : near.sample if rand >= CHASE
    best = (near + [here]).min_by { |x, y| (x - sx).abs + (y - sy).abs + rand }
    return (@wait_until = nil; best) if best != here
    return here if now < (@wait_until ||= now + LINGER)                    # (ya en el cruce mas cerca de el: ahi se queda un rato, mirando
    @wait_until = nil                                                      #   hacia el, sin pegarse: el autor; luego, a otro)
    near.empty? ? here : near.sample
  end
  CHASE, LINGER = 0.75, 4.0
  def watch(r)                                                             # (en el cruce, mirando hacia Snake, con su Mamoswine delante)
    @goal = @path = nil
    face(r, snake_xy); fx, fy = DIRS[r.direction]; @lead = [r.x + fx, r.y + fy]
  end

  def free?(x, y, who = nil)
    return false if !$game_map.valid?(x, y) || !$game_map.passable?(x, y, 0)
    $game_map.events.values.none? { |e| e != who && e.x == x && e.y == y && !e.through && e.character_name != "" } &&
      [$game_player.x, $game_player.y] != [x, y]
  end

  # su Mamoswine: delante de el, por donde va a pasar (el autor: la ametralladora va delante); al apuntar, entre el y el blanco (o, si ahi no
  # cabe, a su lado: fuera de la linea del disparo)
  def follow
    m = mate; return if m.moving? || m.move_route_forcing || !@lead || [m.x, m.y] == @lead || @aim || @burst
    return if !free?(*@lead, m)
    return MGDetour.run(m, *@lead, 4) if (m.x - @lead[0]).abs + (m.y - @lead[1]).abs != 1   # (si se ha quedado atras, corriendo)
    m.move_speed = raven.move_speed; step_to(m, @lead)                     # (a su paso: tambien huyendo, RUN)
  end

  # herido (el autor: si no, se le podia dar una y otra vez sin que se moviera): tras tirar su contenedor, huye corriendo a esconderse a un
  # cruce lejos de Snake (sin dispararle por el camino) y, escondido un rato (HIDE), vuelve a por el
  RUN, HIDE, FAR, FLEE_MAX = 3.6, 5.0, 16, 20.0
  def retreating?
    return false if !@retreat || @shove                                    # (primero, el contenedor)
    @retreat = { goal: retreat_goal, until: now + FLEE_MAX } if !@retreat[:goal]
    raven.move_speed = RUN if !@retreat[:in]
    return true if now < @retreat[:until]
    @retreat = nil; raven.move_speed = SPEED
    false
  end
  # desde el golpe hasta que se esconde (con el contenedor y huyendo), ni dispara ni se le puede dar
  def guarded? = !!(@shove || @push || (@retreat && !@retreat[:in]))
  # su escondite: un cruce lejos de Snake y de donde le ha dado (el autor: si no, con la mira de lejos, se quedaba en el mismo sitio), por
  # donde Snake no le vea y, si puede, mas cerca de el que de Snake (hacia el otro lado: si no, al huir pasaba a su lado)
  def retreat_goal
    s = snake_xy; r = [raven.x, raven.y]
    d = ->((x, y), (ox, oy)) { (x - ox).abs + (y - oy).abs }
    hid = crosses.reject { |c| in_line?(s, c, 2) }
    far = hid.select { |c| d.(c, s) >= FAR && d.(c, r) >= FAR }
    far.select { |c| d.(c, s) > d.(c, r) }.sample || far.sample || (hid.empty? ? crosses : hid).max_by { |c| d.(c, s) + d.(c, r) }
  end
  def shout                                                                # (MGS1, al perderle de vista; de vez en cuando)
    return if now < (@shout_at || 0)
    @shout_at = now + 10; MGPop.say(raven, _INTL("¡Déjate ver!"))
  end
  def to_front((tx, ty))
    r = raven; m = mate
    dx, dy = tx <=> r.x, ty <=> r.y
    spots = [[r.x + dx, r.y + dy]] + (dx == 0 ? [[r.x - 1, r.y], [r.x + 1, r.y]] : [[r.x, r.y - 1], [r.x, r.y + 1]])
    spot = spots.find { |c| [m.x, m.y] == c } || spots.find { |c| free?(*c, m) && c != snake_xy && c != [$game_player.x, $game_player.y] }
    MGDetour.run(m, *spot, 4, face: dx > 0 ? 6 : dx < 0 ? 4 : dy > 0 ? 2 : 8) if spot && [m.x, m.y] != spot
    @lead = nil
  end

  # el camino mas corto por donde se anda (en anchura), sin la casilla de salida
  def route(from, to, blocked = [])
    prev = { from => nil }; q = [from]
    until q.empty?
      c = q.shift
      break if c == to
      DIRS.each_value do |dx, dy|
        n = [c[0] + dx, c[1] + dy]
        next if prev.key?(n) || blocked.include?(n) || (n != to && !free?(*n, raven))
        prev[n] = c; q << n
      end
    end
    return nil if !prev.key?(to)
    path = [to]; path.unshift(prev[path.first]) while prev[path.first] && prev[path.first] != from
    path
  end

  def face(o, (tx, ty))
    dx, dy = tx - o.x, ty - o.y
    dx.abs >= dy.abs ? (dx > 0 ? o.turn_right : o.turn_left) : (dy > 0 ? o.turn_down : o.turn_up)
  end
  def step_to(o, (tx, ty))
    if tx > o.x then o.move_right elsif tx < o.x then o.move_left elsif ty > o.y then o.move_down elsif ty < o.y then o.move_up end
  end

  #-----------------------------------------------------------------------------
  # un golpe (dmg: lo que quita, en golpes): furioso, sin pararse, corre a empujar un contenedor y a esconderse (sin vida, el combate)
  def wound(dmg = 1)
    return if guarded?                                                     # (hasta que se esconde, no se le puede dar otra vez)
    @hits += dmg; bars
    pbSEPlay("Battle damage super"); $game_screen.start_shake(6, 12, 10); MGRumble.pulse(250, 0.7)
    r = raven; r.jump(0, 0); r.move_speed = RUN
    @aim = @burst = nil; @path = nil
    return finish if @hits >= HITS
    @shove = true; @retreat = {}; @goal = nil                              # (el contenedor, si queda alguno que pueda tirar; luego, a esconderse)
  end

  def finish                                                               # (sus Pokemon, a la mitad: on_trainer_load, abajo)
    @on = false; @bars&.hide; MGCharge.clear(@charges)
    MGPokeRun.finish if MGPokeRun.active?
    close_scope; hide_hint
    $game_self_switches[[MAP, SCENE_EV, "B"]] = true
    $game_map.need_refresh = true
  end

  #-----------------------------------------------------------------------------
  # elige el contenedor de delante del monton mas cercano que pueda empujar (sin tapar a nadie ni dejar una zona sin salida) y va a su lado,
  # al del pasillo (push_cell: los de las paredes, no)
  def push_cell(sp)
    x, y = data["piles"][sp["pile"]]
    sp["missing"] == 0 ? [x - 1, y + 4] : [x + 6, y + 4]
  end
  def shove
    @shove = nil
    r = raven; used = @fallen.map { |f| f[:pile] }
    snake = snake_xy
    before = reach(snake, [])
    cand = data["spots"].reject { |s| used.include?(s["pile"]) }
                        .sort_by { |s| Math.hypot((s["to"][0] / 16.0) - r.x, (s["to"][1] / 16.0) - r.y) }.first(8)
    s = cand.find do |sp|
      cells = sp["cells"]; pc = push_cell(sp)
      next false if !$game_map.passable?(*pc, 0) || (pc != [r.x, r.y] && !route([r.x, r.y], pc))
      next false if cells.any? { |x, y| !free?(x, y, raven) || [r.x, r.y] == [x, y] || snake == [x, y] }
      next false if fallen_cell?(*sp["ration"]) || @rations.any? { |q| cells.include?(q[:xy]) }   # (su racion, a la vista; ninguna, tapada)
      after = reach(snake, cells, sp["hole"])
      (before - cells).all? { |c| after.include?(c) }                      # (todo lo que se alcanzaba se sigue alcanzando)
    end
    return if !s
    @shove = { spot: s, cell: push_cell(s), t0: now }; @path = nil; @goal = nil
  end

  # ya a su lado: lo empuja (cae girado en el hueco de debajo de su monton)
  def push
    s = @shove[:spot]; @shove = nil; r = raven; @path = nil; @goal = nil
    return if s["cells"].any? { |x, y| !free?(x, y, r) }                  # (alguien se ha metido en medio)
    face(r, [s["from"][0] / 16, s["from"][1] / 16])
    pbSEPlay("Strength push", 90, 80)
    MGTiles.swap(s["tiles"])                                               # (su monton, con el hueco)
    spr = Sprite.new(Spriteset_Map.viewport); spr.bitmap = RPG::Cache.picture("raven_contenedor")
    spr.ox, spr.oy = 112, 152; spr.src_rect.set(0, 0, 224, 224)
    @push = { spot: s, spr: spr, t0: now }
  end

  # lo que se alcanza andando desde from (con esas casillas tapadas y, si las hay, las del hueco ya libres)
  def reach(from, cells, hole = [])
    seen = { from => true }; q = [from]
    until q.empty?
      c = q.shift
      DIRS.each_value do |dx, dy|
        n = [c[0] + dx, c[1] + dy]
        next if seen[n] || cells.include?(n)
        next if !hole.include?(n) && !$game_map.passable?(*n, 0)
        seen[n] = true; q << n
      end
    end
    seen.keys
  end

  PUSH_TIME = 0.7
  def pushing
    p = @push; s = p[:spot]; k = [(now - p[:t0]) / PUSH_TIME, 1].min; e = 1 - ((1 - k)**2)
    frame = [(k * 4).floor, 3].min + (s["angle"] < 0 ? 4 : 0)
    p[:spr].src_rect.x = frame * 224
    p[:x] = s["from"][0] + ((s["to"][0] - s["from"][0]) * e); p[:y] = s["from"][1] + ((s["to"][1] - s["from"][1]) * e)
    place(p)
    return if k < 1
    pbSEPlay("Rock Smash", 90, 70); $game_screen.start_shake(5, 14, 8); MGRumble.pulse(200, 0.6)
    3.times { |i| MGPuffs.add((s["to"][0] * 2) - 30 + (i * 30), (s["to"][1] * 2) + 30, rise: 14, life: 0.9, color: Color.new(205, 215, 222, 150)) }
    @fallen << { pile: s["pile"], cells: s["cells"], hole: s["hole"], spr: p[:spr], x: p[:x], y: p[:y], bottom: s["to"][1] + 22 }
    @push = nil
    ration(s)
  end

  # un contenedor (empujado o cayendo) en su sitio de la pantalla: su base en (x, y) px de arte; tapa a quien este detras (por encima)
  def place(f)
    m = $game_map; ox = m.display_x / Game_Map::X_SUBPIXELS; oy = m.display_y / Game_Map::Y_SUBPIXELS
    f[:spr].x = (f[:x] * 2) - ox; f[:spr].y = (f[:y] * 2) - oy
    f[:spr].z = ((f[:bottom] || (f[:y] + 22)) * 2) - oy
  end

  #-----------------------------------------------------------------------------
  # con el boton A: el golpe (o la descarga) pegado a Raven, el C4 (ante un monton, o detonar el que haya), la mira (al principio de un
  # pasillo) o el Pokemon electrico
  def use
    return false if !active? || @busy || $game_player.moving? || @scope || @push
    @busy = true                                                           # (mientras pregunta o sale el Pokemon, A no vuelve a entrar aqui)
    begin
      act
    ensure
      @busy = false
    end
  end
  def act
    return (strike; true) if close?
    return false if MGAction.events_in_front.any? { |e| e.list && e.list.size > 1 }   # (un objeto, una puerta...: lo suyo)
    return (detonate; true) if !@charges.empty?
    return true if !MGPokeRun.active? && MGCharge.plant(@charges)
    return false if MGPokeRun.active?
    if (z = snipe_zone) && (pk = MGWolfDuel.shooter)
      aim(z, pk); return true
    end
    if (pk = MGElectric.runner)
      return true if !pbConfirmMessage(_INTL("¿Envías a {1} contra Raven?", pk.name))
      pbHiddenMoveAnimation(pk); MGPokeRun.start(pk); @fuel_until = now + FUEL
      return true
    end
    false
  end

  def detonate
    c = @charges.shift or return
    MGCharge.blast(c, RAVEN_EV)
    wound if near_pair?(c[:x], c[:y], C4_NEAR)
    pbMGHurtParty(HIT, true) if @on && [($game_player.x - c[:x]).abs, ($game_player.y - c[:y]).abs].max <= 1
    lost if @on && $player.able_pokemon_count == 0
  end

  # el aviso de abajo: lo que hace el boton A ahi (o B, con el Pokemon enviado)
  def hint
    p = $game_player
    return if p.moving? || @scope                                          # (andando, el de antes: si no, parpadea a cada paso; con la mira,
    #                                                                        los suyos: open_scope)
    h = nil
    if !@scope && !@push && !$game_temp.message_window_showing && !pbMapInterpreterRunning?
      if MGPokeRun.active? then h = nil                                    # (el suyo: electrico.rb)
      elsif close? then h = ["boton_a", _INTL("Golpear")]
      elsif !@charges.empty? then h = ["boton_a", _INTL("Detonar el C4")]
      elsif MGCharge.wall?(p.x + DIRS[p.direction][0], p.y + DIRS[p.direction][1]) && !snipe_zone then h = ["boton_a", _INTL("Pegar el C4")]
      elsif snipe_zone && (pk = MGWolfDuel.shooter) then h = ["boton_a", _INTL("Apuntar con {1}", pk.name)]
      elsif (pk = MGElectric.runner) then h = ["boton_a", _INTL("Enviar a {1}", pk.name)]
      end
    end
    return if h == @hint_was
    @hint_was = h; @hint = true; MGHint.show(h)
  end

  #-----------------------------------------------------------------------------
  # pegado a Raven (Snake o el Pokemon enviado, quieto; no mientras huye del golpe de antes): con A, un golpe o la descarga
  def close?
    p = $game_player; r = raven
    active? && !p.moving? && !guarded? && (p.x - r.x).abs + (p.y - r.y).abs == 1
  end
  def strike
    p = $game_player; r = raven
    p.turn_generic(r.x > p.x ? 6 : r.x < p.x ? 4 : r.y > p.y ? 2 : 8)
    if (pk = MGPokeRun.active? && MGPokeRun.pokemon)
      MGCurrent.discharge(p, r)                                            # (sus rayos, los del pasillo electrificado: electrico.rb)
      pbMessage(_INTL("¡{1} ha soltado una descarga sobre Raven!", pk.name))
      MGPokeRun.finish
    end
    wound(pk ? 1 : PUNCH)
  end

  # el Pokemon electrico: si se le acaba el tiempo, vuelve
  def runner_tick
    return if now < (@fuel_until || now + 1)
    pbMessage(_INTL("{1} se ha quedado sin fuerzas y vuelve con Snake.", MGPokeRun.pokemon&.name)); MGPokeRun.finish
  end

  #-----------------------------------------------------------------------------
  # el francotirador: al principio de un pasillo, mirando a lo largo de el: en el hueco entre el ultimo monton y la pared (el autor; en los
  # de arriba abajo, sus 3 filas de arriba o de abajo; en los de lado a lado, junto a los montones de las paredes: sus 6 casillas)
  ZONE_V, ZONE_H = 3, 6
  def snipe_zone
    p = $game_player; d = p.direction
    VAISLES.each do |x0|
      next if !p.x.between?(x0, x0 + 3)
      return [:v, x0, TOP, BOTTOM] if (p.y > BOTTOM - ZONE_V && d == 8) || (p.y < TOP + ZONE_V && d == 2)
    end
    HAISLES.each do |y0|
      next if !p.y.between?(y0, y0 + 2)
      return [:h, y0, LEFT, RIGHT] if (p.x < LEFT + ZONE_H && d == 6) || (p.x > RIGHT - ZONE_H && d == 4)
    end
    nil
  end

  # como en el duelo con Wolf: el Pokemon sale como en las MO y se pone al lado de Snake (en el evento de Snake que espera, STAND, que con
  # la mira esta libre: el Pokemon electrico no esta fuera), y la mira, con un fundido; con B, al reves, y vuelve a su Poke Ball
  def aim(z, pk)
    pbHiddenMoveAnimation(pk)
    p = $game_player; fx, fy = DIRS[p.direction]
    spot = [[-fy, fx], [fy, -fx], [-fx, -fy]].map { |dx, dy| [p.x + dx, p.y + dy] }.find { |c| free?(*c) }
    if spot && (e = MGPokeRun.stand)
      e.moveto(*spot); e.instance_variable_set(:@character_name, MGPokeRun.charset({ species: pk.species, form: pk.form }))
      e.direction = p.direction; e.through = false; e.opacity = 255; @shooter = e
    end
    pbSEPlay("Battle recall"); pk.play_cry rescue nil
    pbWait(0.5)
    fade { open_scope(z, pk) }
  end
  def unaim
    fade { close_scope }
    pbSEPlay("Battle recall")
  end
  def fade
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 8); pbWait(0.4)
    yield
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 8); pbWait(0.4)
  end

  def open_scope(z, pk)
    axis, a0, lo, hi = z
    p = $game_player
    @scope = { axis: axis, band: axis == :v ? [a0 * 32, (a0 + 4) * 32] : [a0 * 32, (a0 + 3) * 32], lo: lo * 32, hi: (hi + 1) * 32, pk: pk, last: 0 }
    @ax = axis == :v ? (a0 * 32) + 64 : (p.x * 32) + 16; @ay = axis == :v ? (p.y * 32) + 16 : (a0 * 32) + 48
    pbSEPlay("GUI sel cursor", 60, 60)
    w, h = Graphics.width, Graphics.height
    @svp = Viewport.new(0, 0, w, h); @svp.z = 5060
    @sspr = Sprite.new(@svp); @sspr.bitmap = MGWolfDuel.scope_bitmap
    MGHint.show([["boton_a", _INTL("Disparar")], ["boton_b", _INTL("Quitar la mira")]]); @hint_was = :scope
    scope_view                                                             # (ya en su sitio: si no, salia abajo a la derecha hasta el fundido)
  end

  def close_scope
    return if !@scope && !@sspr
    @sspr&.bitmap&.dispose; @sspr&.dispose; @svp&.dispose; @sspr = @svp = nil
    @scope = nil
    (@shooter.moveto(0, 0); @shooter.instance_variable_set(:@character_name, ""); @shooter.through = true; @shooter = nil) if @shooter
    $game_player.center($game_player.x, $game_player.y) if $game_map
    MGHint.show(nil); @hint_was = nil
  end

  def scope_input
    s = @scope; dt = [Graphics.delta, 0.1].min
    return unaim if Input.trigger?(Input::BACK)
    d = Input.dir8
    dx = [1, 4, 7].include?(d) ? -1 : ([3, 6, 9].include?(d) ? 1 : 0); dy = [1, 2, 3].include?(d) ? 1 : ([7, 8, 9].include?(d) ? -1 : 0)
    sp = 260
    if s[:axis] == :v
      @ax = (@ax + (dx * sp * dt)).clamp(s[:band][0] + 8, s[:band][1] - 8); @ay = (@ay + (dy * sp * dt)).clamp(s[:lo] + 8, s[:hi] - 8)
    else
      @ax = (@ax + (dx * sp * dt)).clamp(s[:lo] + 8, s[:hi] - 8); @ay = (@ay + (dy * sp * dt)).clamp(s[:band][0] + 8, s[:band][1] - 8)
    end
    px, py = scope_view
    snipe(px, py) if Input.trigger?(Input::USE) && now - s[:last] >= RELOAD
  end
  def scope_view                                                           # la camara con la mira, y la mira en su sitio: donde apunta
    m = $game_map
    m.display_x = ((@ax - (Graphics.width / 2)) * Game_Map::X_SUBPIXELS).round.clamp(0, ((m.width * 32) - Graphics.width) * Game_Map::X_SUBPIXELS)
    m.display_y = ((@ay - (Graphics.height / 2)) * Game_Map::Y_SUBPIXELS).round.clamp(0, ((m.height * 32) - Graphics.height) * Game_Map::Y_SUBPIXELS)
    px, py = reticle
    @sspr.x = px.round - Graphics.width; @sspr.y = py.round - Graphics.height
    [px, py]
  end

  def reticle
    m = $game_map; t = now
    [@ax - (m.display_x / Game_Map::X_SUBPIXELS) + (Math.sin(t * 1.7) * 5) + (Math.sin(t * 4.3) * 2),
     @ay - (m.display_y / Game_Map::Y_SUBPIXELS) + (Math.sin((t * 1.3) + 1) * 4) + (Math.cos(t * 3.1) * 2)]
  end

  def snipe(px, py)
    @scope[:last] = now
    pbSEPlay("MGS disparo", 85)
    if pair.any? { |e| (px - e.screen_x).abs <= 15 && py.between?(e.screen_y - 58, e.screen_y - 8) }
      wound; close_scope if !@on
    else
      pbSEPlay("Battle damage weak", 60)
      m = $game_map
      MGPuffs.add(px + (m.display_x / Game_Map::X_SUBPIXELS), py + (m.display_y / Game_Map::Y_SUBPIXELS), rise: 8, life: 0.8, color: Color.new(200, 206, 212, 180))
    end
  end

  #-----------------------------------------------------------------------------
  # las trazas de la rafaga, del Vulcan al blanco (en el mapa), y los contenedores caidos en su sitio de la pantalla
  def tracer(tx, ty)
    vp = Spriteset_Map.viewport
    (@trace = Sprite.new(vp); @trace.bitmap = Bitmap.new(Graphics.width, Graphics.height); @trace.z = 3000) if !@trace || @trace.disposed?
    r = (m = mate) && (m.x - raven.x).abs + (m.y - raven.y).abs <= 2 ? m : raven   # (desde su Mamoswine, si esta con el)
    fx, fy = DIRS[r.direction]
    x0, y0 = r.screen_x + (fx * 16), r.screen_y - 18 + (fy * 8)
    t = tx == $game_player.x && ty == $game_player.y ? $game_player : (MGPokeRun.stand || $game_player)
    x1, y1 = t.screen_x + rand(-6..6), t.screen_y - 16 + rand(-6..6)
    b = @trace.bitmap; n = [Math.hypot(x1 - x0, y1 - y0) / 6, 1].max.round
    (0..n).each do |i|                                                       # (esquirlas de hielo: blancas con el borde azulado)
      next if i % 3 != 0
      k = i / n.to_f; x, y = (x0 + ((x1 - x0) * k)).round, (y0 + ((y1 - y0) * k)).round
      b.fill_rect(x - 2, y - 2, 5, 4, Color.new(150, 205, 235, 200)); b.fill_rect(x - 1, y - 1, 3, 2, Color.new(240, 250, 255))
    end
    b.fill_rect(x0 - 6, y0 - 6, 12, 12, Color.new(180, 225, 250, 150)); b.fill_rect(x0 - 2, y0 - 8, 4, 16, Color.new(235, 248, 255)); b.fill_rect(x0 - 8, y0 - 2, 16, 4, Color.new(235, 248, 255))
    @trace.opacity = 255
  end

  def draw_fx
    (@trace.opacity -= 45; @trace.bitmap.clear if @trace.opacity <= 0) if @trace && !@trace.disposed? && @trace.opacity > 0
    (@fallen || []).each { |f| place(f) }
    (@rations || []).each { |q| place_ration(q) }
  end

  #-----------------------------------------------------------------------------
  # la racion que sale de debajo del contenedor al caer: salta desde su centro a su casilla y, al pisarla Snake, cura al momento
  RATION_HOP = 0.45
  def ration(s)
    spr = Sprite.new(Spriteset_Map.viewport); spr.bitmap = MGRappel.ration_bitmap; spr.ox = spr.oy = 24
    @rations << { xy: s["ration"], from: s["to"], t0: now, spr: spr }
    pbSEPlay("MGS item equip", 60)
  end
  def place_ration(q)
    m = $game_map; ox = m.display_x / Game_Map::X_SUBPIXELS; oy = m.display_y / Game_Map::Y_SUBPIXELS
    k = [(now - q[:t0]) / RATION_HOP, 1].min
    tx, ty = (q[:xy][0] * 32) + 16, (q[:xy][1] * 32) + 16
    fx, fy = q[:from][0] * 2, (q[:from][1] * 2) - 16
    q[:spr].x = (fx + ((tx - fx) * k)).round - ox
    q[:spr].y = (fy + ((ty - fy) * k) - (Math.sin(k * Math::PI) * 28)).round - oy
    q[:spr].z = ((q[:xy][1] + 1) * 32) - oy                                 # (en el suelo: debajo de quien la pisa; encima del contenedor)
  end
  def rations_tick
    p = $game_player
    return if MGPokeRun.active? || p.moving?                                # (solo Snake, no el Pokemon que se maneja)
    @rations.reject! do |q|
      next false if [p.x, p.y] != q[:xy] || now - q[:t0] < RATION_HOP
      MGRappel.eat_ration(p); q[:spr].dispose
      true
    end
  end
end

class Game_Map                                                                  # (los contenedores caidos tapan; el hueco que dejan, se pisa)
  alias __mg_raven_passable passable? unless method_defined?(:__mg_raven_passable)
  def passable?(x, y, d, self_event = nil)
    if @map_id == MGRaven::MAP
      return false if MGRaven.fallen_cell?(x, y)
      return true if MGRaven.hole_cell?(x, y)
    end
    __mg_raven_passable(x, y, d, self_event)
  end

  alias __mg_raven_setup setup unless method_defined?(:__mg_raven_setup) || private_method_defined?(:__mg_raven_setup)
  def setup(map_id)
    MGRaven.reset if map_id == MGRaven::MAP || MGRaven.active?
    __mg_raven_setup(map_id)
  end
end

class Game_Player
  alias __mg_raven_passable? passable? unless method_defined?(:__mg_raven_passable?) || private_method_defined?(:__mg_raven_passable?)
  def passable?(x, y, d, strict = false)                                        # (el Mamoswine de Raven no se deja atravesar: lo es solo para el)
    if MGRaven.active? && (m = MGRaven.mate)
      nx = x + (d == 6 ? 1 : d == 4 ? -1 : 0); ny = y + (d == 2 ? 1 : d == 8 ? -1 : 0)
      return false if [m.x, m.y] == [nx, ny]
    end
    __mg_raven_passable?(x, y, d, strict)
  end

  alias __mg_raven_update update unless method_defined?(:__mg_raven_update) || private_method_defined?(:__mg_raven_update)
  def update
    MGRaven.use if pbMGFieldUse? && MGRaven.active? && !MGRaven.scope?
    __mg_raven_update
  end

  alias __mg_raven_update_command_new update_command_new unless method_defined?(:__mg_raven_update_command_new) || private_method_defined?(:__mg_raven_update_command_new)
  def update_command_new                                                        # (con la mira, Snake no se mueve: la cruceta la mueve)
    return if MGRaven.active? && MGRaven.scope?
    __mg_raven_update_command_new
  end
end

class Scene_Map
  alias __mg_raven_update_spritesets updateSpritesets unless method_defined?(:__mg_raven_update_spritesets) || private_method_defined?(:__mg_raven_update_spritesets)
  def updateSpritesets(*args)
    __mg_raven_update_spritesets(*args)
    MGRaven.update
  end
end

# sus Pokemon, tocados por los golpes del minijuego (como los de Wolf y el Ninja): sin vida, a la mitad
EventHandlers.add(:on_trainer_load, :mg_raven_hits,
  proc { |tr|
    next if !tr || tr.trainer_type != :RAVEN || MGRaven.hits <= 0 || !MGRaven.here?
    tr.party.each { |pk| pk.hp = pk.totalhp - (pk.totalhp * MGRaven.hits / (MGRaven::HITS * 2)).floor }
  })
