#===============================================================================
# Pokemon Metal Gear: la Torre de comunicaciones A (MGS1, cap. 18 "Ascension"). La camara de la base ve a Snake al salir por la puerta 6
# (MGS1: al coger la cuerda) y salta la alarma, que se queda en rojo hasta el tejado (MGAlert.hold!; la planta baja y los pisos la comparten:
# MGAlert::GROUPS, sigilo.rb; su interruptor la vuelve a poner al cargar la partida y se apaga en el tejado), y todos los guardias saben
# donde esta en todo momento. Los eventos "Perseguidor(n)" (tools/torreA_events.rb), cada uno una vez: los del 0 salen en la planta baja, bajando
# por la escalera que hay que subir, al poco de saltar; y al llegar a cada piso subiendo, unos segundos despues, los dos de ese piso: uno sube detras de el por
# la misma escalera y el otro le sale por la salida del piso (si le pillan juntos, combate doble: combate_doble.rb).
#===============================================================================
module MGChase
  DELAY, DOWN_DELAY = 3.0, 1.5                                    # segundos hasta que suben detras y hasta que bajan en la planta baja
  ALARM_SW, BASE, MAPS, ROOF = 212, 101, [101, 102], 103          # (SW_TA_ALARM; la planta baja; ella y los pisos; el tejado)
  module_function

  def arrive(x, y, floor, ex, ey)                                 # (lo llaman las escaleras que suben al llegar: la casilla por donde se sale de
    @pending = MGAlert.phase == :alert ? [$game_map.map_id, [x, y], [ex, ey], floor, System.uptime + DELAY] : nil   #   ella y la salida del piso)
  end

  def wake(n)                                                     # los de ese grupo que aun no han salido (salen ahi donde estan sus eventos)
    map = $game_map.map_id
    group = $game_map.events.values.select { |e| e.name.include?("Perseguidor(#{n})") && !$game_self_switches[[map, e.id, "D"]] && !$game_self_switches[[map, e.id, "A"]] }
    return group if group.empty?
    group.each { |ev| $game_self_switches[[map, ev.id, "D"]] = true }
    $game_map.need_refresh = true; $game_map.refresh
    group
  end

  def alarm
    return if !$game_switches&.[](ALARM_SW) || !$game_map
    return $game_switches[ALARM_SW] = false if $game_map.map_id == ROOF
    return if !MAPS.include?($game_map.map_id)
    MGAlert.hold!(se: false, track: true) if MGAlert.phase == :normal
    return if $game_map.map_id != BASE
    @down_at ||= System.uptime + DOWN_DELAY
    wake(0) if System.uptime >= @down_at
  end

  def update
    alarm
    return if !@pending || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    map, from, out, floor, t = @pending
    return @pending = nil if map != $game_map.map_id || MGAlert.phase == :normal
    return if System.uptime < t
    @pending = nil
    wake(floor).zip([from, out]).each { |ev, (x, y)| ev.moveto(x, y); ev.turn_down }
  end
end

#===============================================================================
# El tejado (mapa 103, tools/torreA_events.rb): al ir a cruzar el puente, los tres misiles del Hind (el puente, del que Snake se aparta a tiempo, lo que queda
# de el y la antena, que se precipita y se
# pierde tras la barandilla) Sobre el tejado no dispara a Snake hasta que se tira con la cuerda: sus rafagas, jump_off, le rozan. En la pasarela de abajo, al
# rodear la Torre B, le persigue por debajo (con la barra de VIDA del equipo arriba, como en el rapel), mirando a la pasarela y desplazandose de lado, con una rafaga que va por donde estaba Snake un momento antes: andando,
# le sigue a los talones; si se para, le da (como con el tanque de Raven, puede acabar con el). Lo destrozado, en sus baldosas (MGTiles: tools/blocks/tejado_blocks.py)
#===============================================================================
module MGRoof
  MAP, HIND_EV, GUN_EV, OVER_EV, SCENE_EV = 103, 20, 21, 5, 2
  NORTH = 24                                                      # la primera fila del tejado de la Torre A (tools/blocks/tejado_blocks.py)
  B_TOP, B_EDGE = 2, NORTH - 10                                   # (lo de encima, la azotea de la Torre B: su primera fila y donde acaba)
  B_ENTRANCE = [4, 10, 2]                                         # (delante de la puerta de su caseta: ahi se vuelve al continuar tras un GAME OVER)
  SW_DOWN = 215                                                   # (SW_TAT_DOWN)
  WALK = 104                                                      # (la fachada y la pasarela de abajo)
  FIRE = { MAP => [SW_DOWN, false], WALK => [217, true] }         # donde esta: su interruptor y si persigue a Snake (en el tejado no le dispara; en
  #                                                                 la pasarela, a los talones)
  CHASE_LAG, CHASE_EVERY, CHASE_REST = 18, 6, 48                 # la rafaga va adonde estaba Snake hace CHASE_LAG fotogramas (unas decimas), un disparo
  #                                                                 cada CHASE_EVERY y, tras darle, no vuelve a herir hasta CHASE_REST despues (en
  #                                                                 fotogramas, como el paso de Snake: si el juego va lento, la rafaga tambien)
  CHASE_START = 60                                                # (y el primer disparo, un segundo despues de que aparezca: para echar a andar)
  CHASE_FOLLOW = 0.035                                            # lo que se acerca el Hind cada fotograma a la altura de la rafaga (de lo que le falta)
  ROTOR, MUSIC = "MGS hind rotor", "Hind D"
  DISH, DISH_CLIP = [472, 612], 742                               # el centro del plato y donde se pierde (px del mapa)
  LAUNCH = [Graphics.width / 2, -24]                              # de donde vienen los misiles (en pantalla: de arriba, de detras de la Torre B)
  GUN_HIT = 0.2                                                   # lo que quita cada rafaga que le da (de la vida de cada Pokemon)
  STRAFE, STRAFE_STEP, STRAFE_SPEED = [[9, 33], [4, 30], [14, 30]], 26, 460.0   # las rafagas al saltar con la cuerda: hasta que casilla llegan, cada cuantos px
  #                                                                 cae un disparo y a que velocidad
  FAR = -24 * Game_Map::REAL_RES_Y                                # la camara por encima del mapa: solo el vacio (detras de la cabina de cerca)
  module_function

  def now = System.uptime
  def screen(x, y) = [x - ($game_map.display_x / Game_Map::X_SUBPIXELS), y - ($game_map.display_y / Game_Map::Y_SUBPIXELS)]   # (px del mapa, en pantalla)
  def wreck(&sel) = MGTiles.swap(MGTiles.story[MAP].flat_map { |_, c| c }.select { |x, y, *| sel.call(x, y) })
  def step = (Graphics.update; Input.update; pbUpdateSceneMap)

  def missile_bitmap
    @missile ||= begin
      b = Bitmap.new(24, 6)
      b.fill_rect(0, 2, 7, 2, Color.new(255, 196, 96)); b.fill_rect(7, 1, 13, 4, Color.new(120, 128, 138))        # la llama y el cuerpo,
      b.fill_rect(7, 1, 13, 1, Color.new(208, 214, 222)); b.fill_rect(20, 2, 3, 2, Color.new(70, 76, 86))         #   con su luz, y la punta
      b.fill_rect(7, 0, 3, 6, Color.new(70, 76, 86)); b
    end
  end

  # un misil hasta esa casilla, con su estela; al llegar, la explosion y lo que rompe (el bloque)
  def strike(tx, ty, secs = 0.55, from = LAUNCH, &broken)
    tgt = MGMoveAnim.tile_screen(tx, ty); x0, y0 = from
    s = Sprite.new(Viewport.new(0, 0, Graphics.width, Graphics.height)); s.viewport.z = 98
    s.bitmap = missile_bitmap; s.ox = 12; s.oy = 3
    s.angle = Math.atan2(y0 - tgt[1], tgt[0] - x0) * 180 / Math::PI
    pbSEPlay("Anim/PRSFX- Pin Missile", 90)
    t0 = last = now
    while (k = (now - t0) / secs) < 1
      s.x = x0 + ((tgt[0] - x0) * k); s.y = y0 + ((tgt[1] - y0) * k)
      if now - last > 0.04
        last = now; mx = s.x + ($game_map.display_x / Game_Map::X_SUBPIXELS); my = s.y + ($game_map.display_y / Game_Map::Y_SUBPIXELS)
        MGPuffs.add(mx, my, rise: 6, life: 0.6, zoom: [1.0, 2.5])
      end
      step
    end
    vp = s.viewport; s.dispose; vp.dispose
    broken&.call
    $game_screen.start_shake(7, 18, 18)
    MGMoveAnim.play(:EXPLOSION, nil, tx, ty)
  end

  def dish_falls                                                  # (bajo la nieve, con el tono del mapa; se pierde tras la barandilla, volcandose)
    wreck { |x, _| x > 9 }
    s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture("antena"); s.z = 500; pbDayNightTint(s)
    x, y = screen(*DISH); h = s.bitmap.height; s.ox = s.bitmap.width / 2; clip = screen(0, DISH_CLIP)[1]; t0 = now
    while (k = (now - t0) / 1.6) < 1
      z = 1 - (0.35 * k); top = y - (h / 2 * z) + (k * k * 460)
      s.zoom_y = z; s.x = x + (k * 18); s.y = top; s.src_rect.height = [((clip - top) / z).to_i, 0].max
      step
    end
    s.dispose
    pbWait(0.5)                                                   # (muchos metros mas abajo)
    pbSEPlay("Anim/PRSFX- Explosion2", 70, 70); $game_screen.start_shake(3, 10, 24); MGRumble.pulse(500, 0.5)
  end

  # Snake da dos pasos atras, sin dejar de mirar (sin parar la escena)
  def back_off
    p = $game_player; c = RPG::MoveCommand
    p.force_move_route(MGDetour.route([c.new(29, [5]), c.new(35), c.new(1), c.new(1), c.new(36), c.new(29, [p.move_speed])], false))
  end

  def attack
    strike(6, NORTH - 7) { wreck { |x, y| x <= 9 && y < NORTH - 2 } }
    back_off
    strike(6, NORTH - 2) { wreck { |x, y| x <= 9 && y >= NORTH - 2 } }
    pbWait(0.4)
    strike(15, NORTH - 1)
    dish_falls
  end

  # se pone al sitio, entrando desde esa distancia (de arriba o de fuera del mapa: moveto daria la vuelta al mapa, de ahi las coordenadas a mano); el rotor,
  # 6 filas sobre el evento. ev y sw: el Hind de la azotea de la B (MGHind) y su interruptor
  def hind_arrives(from_x, from_y, ev = HIND_EV, sw = FIRE[$game_map.map_id][0])
    $game_switches[sw] = true; $game_map.need_refresh = true; $game_map.refresh
    h = $game_map.events[ev]; at = [h.x, h.y]
    h.instance_variable_set(:@real_x, (h.x + from_x) * Game_Map::REAL_RES_X); h.instance_variable_set(:@real_y, (h.y + from_y) * Game_Map::REAL_RES_Y)
    MGFly.go({ ev => at }, 2.4, arc: 0, face: false)
  end

  # el pequeno zoom a la cabina, con Liquid dentro (MGS1): se acerca al morro y aparece la cabina de cerca (tools/hind_cabina.py), que tiembla un poco con
  # el rotor, con el vacio de verdad detras (su niebla y su nieve); cockpit_off, de vuelta a la vista normal
  def cockpit_on(ev = GUN_EV)
    MGZoom.glide(ev, 2, 0.7)
    Graphics.freeze
    MGZoom.off
    @cam = $game_map.display_y; $game_map.display_y = FAR
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 170   # (bajo los textos)
    @cabin = Sprite.new(vp); @cabin.bitmap = RPG::Cache.picture("hind_cabina")
    pbUpdateSceneMap
    Graphics.transition(12)
  end

  def cockpit_off
    Graphics.freeze
    vp = @cabin.viewport; @cabin.dispose; vp.dispose; @cabin = nil
    $game_map.display_y = @cam
    pbUpdateSceneMap
    Graphics.transition(12)
  end

  def cockpit_update = (@cabin.oy = 4 + (Math.sin(now * 9) * 1.5).round if @cabin)

  # el borde: Snake ata la cuerda y salta; las rafagas del Hind empiezan justo donde estaba, que se libra por poco, y barren el tejado
  def jump_off
    pbBGMPlay(MGRappel::MUSIC)
    p = $game_player; x, y = p.x, p.y; p.through = true; pbSEPlay("Player jump"); p.jump(0, -2)
    strafe(x, y, *STRAFE[0])
    MGCam.look(9, NORTH + 1, 0.5)
    STRAFE[1..].each { |to| strafe(x, y, *to) }
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 16)
    t0 = now
    (MGBullets.update; step) while now - t0 < 0.8
    MGBullets.clear
    p.through = false; p.transparent = true; p.opacity = 255
  end

  # una rafaga, de esa casilla a esa otra; mientras, Snake acaba de saltar y se pierde al otro lado
  def strafe(x, y, tx, ty)
    p = $game_player; x0, y0 = (x * 32) + 16, (y * 32) + 24; dx, dy = ((tx - x) * 32), ((ty - y) * 32) - 8
    n = (Math.hypot(dx, dy) / STRAFE_STEP).to_i; t0 = now; shot = 0
    while shot <= n
      while shot <= n && now >= t0 + (shot * STRAFE_STEP / STRAFE_SPEED)
        k = shot.to_f / n; hx, hy = x0 + (dx * k), y0 + (dy * k) + rand(-4..4)
        MGBullets.hit(hx.round, hy.round); MGPuffs.add(hx, hy, rise: 10, life: 0.4, zoom: [1.0, 2.2], color: Color.new(235, 240, 245, 220))
        pbSEPlay("Anim/PRSFX- Bullet Seed", 55, 130) if shot.even?
        shot += 1
      end
      p.opacity = [p.opacity - 45, 0].max if !p.jumping?
      MGBullets.update; step
    end
  end

  def hurt
    pbMGHurtParty(GUN_HIT, true)
    return if $player.able_pokemon_count > 0
    $game_self_switches[[$game_map.map_id, OVER_EV, "A"]] = true; $game_map.need_refresh = true
  end

  def gone? = $game_switches[MGRappel::SW_DONE]                    # (tras el rapel se va: vuelve en la azotea de la B)

  # su tema: desde la escena del tejado hasta que Snake se tira (el rapel, MGRappel, lleva el de los minijuegos de jefe) y en la pasarela, mientras le
  # persigue; tambien al cargar o al volver
  def music
    return if !$game_map || pbMapInterpreterRunning?
    m = $game_map.map_id
    on = (m == MAP && (($game_self_switches[[MAP, SCENE_EV, "A"]] && !gone?) || MGHind.present?)) || (m == WALK && $game_switches[FIRE[WALK][0]])   # (en la pasarela, mientras
    playing = $game_system.playing_bgm&.name == MUSIC                                                                     #   le persigue)
    pbBGMPlay(MUSIC) if on && !playing
    pbBGMFade(1.0) if !on && playing
  end

  def update
    music
    return pbBGSPlay(ROTOR, 70) if $game_map&.map_id == MAP && MGHind.present? && $game_system.playing_bgs&.name != ROTOR && !pbMapInterpreterRunning?
    return if $game_map&.map_id == MAP && MGHind.present?           # (el de la azotea de la B: el combate es aparte)
    sw, chases = FIRE[$game_map&.map_id]
    return stop_chase if !sw || !$game_switches[sw] || ($game_map.map_id == MAP && gone?)
    pbBGSPlay(ROTOR, 70) if $game_system.playing_bgs&.name != ROTOR && !pbMapInterpreterRunning?
    return if pbMapInterpreterRunning? || $game_temp.message_window_showing || $game_temp.in_menu || MGCodec.busy?
    chase if chases
  end

  # la persecucion de la pasarela: el Hind, por debajo y mirando hacia ella, se desplaza de lado hasta la altura de la rafaga, que va por el rastro de
  # Snake con retraso
  def chase
    h = $game_map.events[HIND_EV] or return
    return if h.character_name.empty?
    p = $game_player; @chasing = true; f = (@frame = (@frame || 0) + 1)
    (@bars ||= MGBars.new).show([[_INTL("VIDA"), MGBars.party_life]])                         # (la vida del equipo, como en el rapel)
    px, py = (p.real_x / Game_Map::X_SUBPIXELS) + 16, (p.real_y / Game_Map::Y_SUBPIXELS) + 22   # (los pies de Snake, en px del mapa)
    (@trail ||= []) << [px, py]
    @trail.shift while @trail.size > CHASE_LAG
    tx, ty = @trail.first
    rx = h.real_x + (((tx - 16) * Game_Map::X_SUBPIXELS) - h.real_x) * CHASE_FOLLOW
    h.instance_variable_set(:@real_x, rx); h.instance_variable_set(:@x, (rx / Game_Map::REAL_RES_X).round)
    MGBullets.update
    return if f < (@next_shot ||= f + CHASE_START)
    @next_shot = f + CHASE_EVERY
    sx, sy = tx + rand(-7..7), ty + rand(-6..6)
    MGBullets.hit(sx, sy); MGPuffs.add(sx, sy, rise: 10, life: 0.4, zoom: [1.0, 2.0], color: Color.new(225, 230, 238, 200))
    pbSEPlay("Anim/PRSFX- Bullet Seed", 55, 130) if (@shots = (@shots || 0) + 1).even?
    return if Math.hypot(sx - px, sy - py) > 16 || f < (@hurt_at || 0)
    @hurt_at = f + CHASE_REST
    hurt
  end

  def stop_chase
    return if !@chasing
    @chasing = false; @trail = @next_shot = @hurt_at = @frame = nil; MGBullets.clear; @bars&.hide
  end
end

# del tejado a la pasarela entre torres (el rapel) no sale el cartel de la zona: taparia la barra de VIDA del rapel (si sale al llegar de las torres)
Settings::NO_SIGNPOSTS.concat([MGRoof::MAP, MGRoof::WALK]) if !Settings::NO_SIGNPOSTS.each_slice(2).include?([MGRoof::MAP, MGRoof::WALK])

# al continuar tras un GAME OVER en la azotea de la B (el Hind), delante de su caseta: la entrada del mapa es la del tejado de la A, y entre
# las dos ya no hay puente
module MGZone
  class << self
    alias __mg_roof_entrance entrance unless method_defined?(:__mg_roof_entrance)
    def entrance(map_id = $game_map.map_id)
      return MGRoof::B_ENTRANCE if map_id == MGRoof::MAP && $game_player && $game_player.y < MGRoof::B_EDGE
      __mg_roof_entrance(map_id)
    end
  end
end

# en el mapa del tejado, la azotea de la Torre B (encima de la A: tools/blocks/tejado_blocks.py) lleva su nombre (el cartel de zona, al llegar
# por su caseta, no sale: se viene de la propia Torre B)
class Game_Map
  alias __mg_roof_name name unless method_defined?(:__mg_roof_name)
  def name = (@map_id == MGRoof::MAP && $game_player && $game_player.y < MGRoof::B_EDGE) ? _INTL("Torre de comunicaciones B") : __mg_roof_name
end

class Scene_Map
  alias __mg_roof_update_spritesets updateSpritesets unless method_defined?(:__mg_roof_update_spritesets) || private_method_defined?(:__mg_roof_update_spritesets)
  def updateSpritesets(*args)
    __mg_roof_update_spritesets(*args)
    MGRoof.cockpit_update
  end

  alias __mg_chase_update update unless method_defined?(:__mg_chase_update)
  def update
    __mg_chase_update
    MGChase.update
    MGRoof.update
  end
end
