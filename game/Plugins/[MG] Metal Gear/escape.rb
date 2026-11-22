#===============================================================================
# Pokemon Metal Gear: la huida en jeep por el tunel (MGS1, cap. 26; el mapa 132, tools/escape.rb) y los creditos.
#   MGJeep.ride(ev, [[charset, :gunner/:driver], ...]) -> encima del jeep (el evento ev, $jeep), los charsets que se le digan, en sus
#                     asientos (los de tools/jeep_sprite.py: SEATS), de cuerpo entero, y encima del conductor, el volante
#                     (jeep_volante); MGJeep.clear, se bajan. MGJeep.jump, saltan entre su asiento y el suelo
#   MGEscape.get_on / get_off -> suben al jeep andando hasta su lado y saltando a su asiento / bajan saltando y van andando a su sitio
#   MGEscape.drive(ev, y, secs) -> el jeep va solo por el tunel hasta la fila y, con la camara detras
#   MGEscape.free_drive(ev, y0, y1, y) -> entre los controles conduce el jugador (cambia de carril, sin peligro; el tramo se repite
#                     FREE_SECS segundos: FREE_LOOP) y para en la fila y
#   MGEscape.chase(jeep, liquid) -> la persecucion de Liquid (el minijuego): tres carriles, el tramo que se repite sin costuras (LOOP);
#                     Liquid detras, en su carril, avisa con un fogonazo y dispara por el; las cajas caidas, por esquivar. Se gana
#                     dejandole sin vida; si el jeep se queda sin ella, se repite entera
#   MGEscape.final_run(jeep, liquid) -> vencido, el jeep sale solo hacia la boca del tunel, con Liquid embistiendo detras
#   MGCredits.play(meryl_ending) -> los creditos y el posjuego
#===============================================================================
module MGJeep
  FW, FH = 128, 172                                                    # (el fotograma del jeep: tools/jeep_sprite.py)
  SEATS = { gunner: [64, 86, 3], driver: [86, 114, 0, "jeep_volante"] }   # asiento: x (el centro de su silueta), y (los pies), en px del
  module_function                                                      #   fotograma; fila del charset (3: de espaldas, mirando atras; 0: de
                                                                       #   frente) y lo del jeep que le tapa. Snake, de pie en el pasillo, tras
                                                                       #   la ametralladora; el conductor, sentado

  JUMP, PEAK = 0.45, 26                                                # un salto: lo que dura (s) y lo alto del arco (px)

  def ride(ev, list)
    clear(ev)
    list.each { |name, seat| add(ev, name, seat) }
  end

  # sube a uno a su asiento (y, encima de el, lo del jeep que le tapa); los asientos, en el orden de SEATS (el de atras, debajo)
  def add(ev, name, seat)
    vp = Spriteset_Map.viewport
    s = Sprite.new(vp); s.bitmap = RPG::Cache.character(name, 0)
    x, y, row, front = SEATS[seat]; cw, chh = s.bitmap.width / 4, s.bitmap.height / 4
    s.src_rect.set(0, row * chh, cw, chh); s.ox = mid(s.bitmap, s.src_rect); s.oy = chh
    list = ((@rides ||= {})[ev] ||= [])
    list << [s, x, y, seat]
    (f = Sprite.new(vp); f.bitmap = RPG::Cache.picture(front); list << [f, 0, 0, seat]) if front
    list.sort_by!.with_index { |(*, st), i| [SEATS.keys.index(st), i] }
    update
  end

  def remove(ev, seat) = @rides&.[](ev)&.reject! { |s, *, st| st == seat && (s.dispose; true) }

  # saltan a la vez entre su asiento y el suelo: list, [[ch, charset, asiento], ...] (ch, el personaje del mapa, ya en su casilla del
  # suelo); on: true, del suelo al asiento; si no, al reves. En el aire, su charset mirando hacia donde salta, en arco
  def jump(ev, list, on:)
    vp = Spriteset_Map.viewport
    jumps = list.map do |ch, name, seat|
      x, y, row = SEATS[seat]
      s = Sprite.new(vp); s.bitmap = RPG::Cache.character(name, 0); cw, chh = s.bitmap.width / 4, s.bitmap.height / 4
      seat_ox = mid(s.bitmap, Rect.new(0, row * chh, cw, chh))
      right = (ev.screen_x - (FW / 2) + x > ch.screen_x) == on        # (hacia donde va: al asiento o desde el)
      on ? ch.transparent = true : remove(ev, seat)
      (right ? ch.turn_right : ch.turn_left) if !on
      [s, ch, name, seat, x, y, cw, chh, seat_ox, right ? 2 : 1]
    end
    pbSEPlay("Player jump")
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / JUMP, 1].min; a = on ? k : 1 - k      # (a: 0, en el suelo; 1, en el asiento)
      jumps.each do |s, ch, _, _, x, y, cw, chh, seat_ox, row|
        sx, sy = ev.screen_x - (FW / 2) + x, ev.screen_y - FH + y
        s.src_rect.set(k < 1 ? cw : 0, row * chh, cw, chh)
        s.ox = (cw / 2) + ((seat_ox - (cw / 2)) * a); s.oy = chh
        s.x = ch.screen_x + ((sx - ch.screen_x) * a); s.y = ch.screen_y + ((sy - ch.screen_y) * a) - (PEAK * 4 * k * (1 - k))
        s.z = ev.screen_z(FH) + 10
      end
      MGEscape.frame
      break if k >= 1
    end
    jumps.each do |s, ch, name, seat|
      s.dispose
      on ? add(ev, name, seat) : ch.transparent = false
    end
  end

  # el centro de la silueta (no todos los charsets estan centrados en su fotograma)
  def mid(b, r)
    xs = (r.x...r.x + r.width).select { |x| (r.y...r.y + r.height).any? { |y| b.get_pixel(x, y).alpha > 0 } }
    xs.empty? ? r.width / 2 : (xs.first + xs.last + 1) / 2 - r.x
  end

  def clear(ev = nil)
    return if !@rides
    (ev ? [ev] : @rides.keys).each { |e| (@rides.delete(e) || []).each { |s, *| s.dispose } }
  end

  def update
    return if !@rides
    @rides.each do |ev, list|
      list.each_with_index do |(s, x, y), i|
        s.x = ev.screen_x - (FW / 2) + x; s.y = ev.screen_y - FH + y; s.z = ev.screen_z(FH) + 1 + i
        s.opacity = ev.opacity; s.visible = !ev.transparent && ev.character_name != ""
      end
    end
  end

  def riding?(ev) = @rides&.[](ev)&.any? && @rides[ev].none? { |s, *| s.disposed? }
end

class Scene_Map
  alias __mg_jeep_update_spritesets updateSpritesets unless method_defined?(:__mg_jeep_update_spritesets) || private_method_defined?(:__mg_jeep_update_spritesets)
  def updateSpritesets(*args)
    __mg_jeep_update_spritesets(*args)
    MGJeep.update; MGBarrier.update
  end
  alias __mg_jeep_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_jeep_dispose_spritesets) || private_method_defined?(:__mg_jeep_dispose_spritesets)
  def disposeSpritesets(*args)
    MGJeep.clear; MGBarrier.dispose
    __mg_jeep_dispose_spritesets(*args)
  end
end

# Las barreras de los controles del tunel (mapa 132; la garita en su isleta y los postes, en tools/blocks/escape_blocks.py): un brazo a rayas a
# cada lado de la isleta, hasta el bordillo, que se levantan girando sobre su poste (MGBarrier.open, al ganar el combate del control)
module MGBarrier
  MAP, ROWS = 132, [20, 54]                                            # (las filas de los controles: CPS de tools/blocks/escape_blocks.py)
  ARMS = [[12.5, 8.3], [14.5, 18.7]]                                   # (cada brazo: su poste y su punta, en casillas)
  module_function

  def open(cy)
    pbSEPlay("Door exit", 70, 60)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / 0.9, 1].min
      (@open ||= {})[cy] = k; Graphics.update; Input.update; pbUpdateSceneMap; update
      break if k >= 1
    end
  end

  def update
    return dispose if $game_map&.map_id != MAP || !$scene.is_a?(Scene_Map)
    @sprites ||= ROWS.flat_map do |cy|
      ARMS.map do |pivot, tip|
        s = Sprite.new(Spriteset_Map.viewport); w = ((pivot - tip).abs * 32).round
        s.bitmap = Bitmap.new(w, 8)
        s.bitmap.fill_rect(0, 0, w, 8, Color.new(46, 52, 56))
        (0...w).step(24) { |x| s.bitmap.fill_rect(x + 1, 1, 12, 6, Color.new(185, 162, 76)); s.bitmap.fill_rect(x + 13, 1, 10, 6, Color.new(210, 214, 216)) }
        s.bitmap.fill_rect(1, 1, w - 2, 1, Color.new(235, 235, 225, 140))
        s.ox, s.oy = (tip < pivot ? w : 0), 4                          # (gira sobre su poste)
        [cy, pivot, tip < pivot ? -1 : 1, s]
      end
    end
    @sprites.each do |cy, pivot, sign, s|
      s.x = ((pivot * Game_Map::REAL_RES_X) - $game_map.display_x) / Game_Map::X_SUBPIXELS
      s.y = (((cy + 0.25) * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS
      s.angle = sign * 90 * ((@open || {})[cy] || 0); s.z = s.y + 32   # (el de la izquierda, a derechas; el otro, al reves: los dos, hacia arriba)
    end
  end

  def dispose
    @sprites&.each { |*, s| s.bitmap.dispose; s.dispose }; @sprites = nil; @open = nil
  end
end

module MGEscape
  SW_DONE, SW_CLEARED = 265, 264
  LANES = [10.5, 13.5, 16.5]                                           # los tres carriles (x, casillas; los de tools/blocks/escape_blocks.py)
  LOOP = [66.0, 78.0]                                                  # el tramo abierto que se repite sin costuras (12 filas)
  FREE_LOOP, FREE_SECS = [30.0, 42.0], 12.0                             # el tramo libre entre los controles: se repite (12 filas) mientras dura
  SPEED = 6.0                                                          # (casillas por segundo)
  BEHIND = 4.6                                                         # Liquid, tantas filas por detras
  JEEP_HP, LIQUID_HP = 100, 48
  SHOT, CRATE = 14, 16                                                 # lo que quita una bala de Liquid y chocar con una caja
  WARN, BURST, GAP = 0.5, 3, 0.16                                      # el fogonazo antes de disparar, las balas de la rafaga y entre ellas
  module_function

  def place(ch, tx, ty, dir = nil)
    ch.instance_variable_set(:@real_x, (tx * Game_Map::REAL_RES_X).round); ch.instance_variable_set(:@real_y, (ty * Game_Map::REAL_RES_Y).round)
    ch.instance_variable_set(:@x, tx.round); ch.instance_variable_set(:@y, ty.round)
    ch.direction = dir if dir
  end
  def camera(tx, ty)
    sx = (tx * Game_Map::REAL_RES_X) - (((Graphics.width / 2) - 16) * Game_Map::X_SUBPIXELS)
    sy = (ty * Game_Map::REAL_RES_Y) - (((Graphics.height * 2 / 3) - 16) * Game_Map::Y_SUBPIXELS)   # (el jeep, abajo: se ve lo de detras)
    $game_map.display_x = sx.round.clamp(0, [($game_map.width * Game_Map::REAL_RES_X) - (Graphics.width * Game_Map::X_SUBPIXELS), 0].max)
    $game_map.display_y = sy.round.clamp(0, [($game_map.height * Game_Map::REAL_RES_Y) - (Graphics.height * Game_Map::Y_SUBPIXELS), 0].max)
  end
  def pos(ch) = [ch.real_x.to_f / Game_Map::REAL_RES_X, ch.real_y.to_f / Game_Map::REAL_RES_Y]
  def frame = (Graphics.update; Input.update; pbUpdateSceneMap; MGJeep.update; MGBarrier.update)

  def drive(ev, to_y, secs = nil)
    jeep = ev.is_a?(Integer) ? $game_map.events[ev] : ev
    x, y = pos(jeep); secs ||= (to_y - y).abs / SPEED
    rolling(jeep, true)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      place(jeep, x, y + ((to_y - y) * k), 2); camera(x, y + ((to_y - y) * k)); frame
      break if k >= 1
    end
    rolling(jeep, false)                                               # (parado: las ruedas, quietas)
  end
  # entre los controles conduce el jugador, sin peligro: de la fila y0 a la y1 cambia de carril con la cruceta (como en la persecucion);
  # despues el jeep vuelve solo al carril de la izquierda y para delante de la barrera (to_y). Filas: "free" de escape_points.json
  def free_drive(ev, y0, y1, to_y)
    jeep = ev.is_a?(Integer) ? $game_map.events[ev] : ev
    px, py = pos(jeep); lane = 0; last = t0 = System.uptime; told = false
    rolling(jeep, true)
    loop do
      frame
      (told = true; pbMessage(_INTL("Cambia de carril con la cruceta.")); last = t0 = System.uptime) if !told && py >= y0
      now = System.uptime; dt = [now - last, 0.05].min; last = now
      if py.between?(y0, y1)
        lane -= 1 if Input.trigger?(Input::LEFT) && lane > 0
        lane += 1 if Input.trigger?(Input::RIGHT) && lane < 2
      elsif py > y1
        lane = 0
      end
      d = LANES[lane] - px; px += d.clamp(-12 * dt, 12 * dt)
      py = [py + (SPEED * dt), to_y].min
      py -= 12 if py >= FREE_LOOP[1] && told && now - t0 < FREE_SECS      # (el tramo se repite sin costuras, como el de la persecucion)
      place(jeep, px, py, d < -0.05 ? 4 : d > 0.05 ? 6 : 2); camera(LANES[0], py)
      @now = { lane: lane, px: px, py: py }                           # (las pruebas)
      break if py >= to_y && (px - LANES[0]).abs < 0.01
    end
    jeep.direction = 2; rolling(jeep, false)
  end
  def rolling(jeep, on) = (jeep.instance_variable_set(:@step_anime, on); jeep.instance_variable_set(:@walk_anime, false))   # (las ruedas giran)

  def crew = [["snake_walk", :gunner], [$game_switches[198] ? "otacon" : "meryl", :driver]]   # (Snake y su acompanante, el evento 3)
  def board(jeep = $game_map.events[5]) = MGJeep.ride(jeep, crew)

  # suben: cada uno anda hasta su lado del jeep (Snake, snake; su acompanante, partner: sus pasos, [:up, :left...], o la casilla, [x, y])
  # y salta a su asiento
  def get_on(jeep, snake, partner)
    p, e = $game_player, $game_map.events[3]
    d0 = [$game_map.display_x, $game_map.display_y]
    camera(*pos(jeep)); cam = [$game_map.display_x, $game_map.display_y]   # (la camara, mientras van, al encuadre del jeep: el de la marcha)
    $game_map.display_x, $game_map.display_y = d0
    snake, partner = [[p, snake], [e, partner]].map { |ch, to| to[0].is_a?(Integer) ? route(ch, *to, jeep) : to }
    walk([p, snake], [e, partner], cam: cam)
    MGJeep.jump(jeep, [p, e].zip(crew).map { |ch, (name, seat)| [ch, name, seat] }, on: true)
  end

  # bajan: saltan de su asiento a su casilla y andan sus pasos hasta su sitio, mirando hacia dir. snake y partner: [x, y, pasos, dir]
  def get_off(jeep, snake, partner)
    p, e = $game_player, $game_map.events[3]
    dx, dy = $game_map.display_x, $game_map.display_y
    [[p, snake], [e, partner]].each { |ch, (x, y)| ch.moveto(x, y); ch.through = true; ch.transparent = true }
    $game_map.display_x, $game_map.display_y = dx, dy                  # (la camara, quieta: moveto de Snake la centraria en el)
    MGJeep.jump(jeep, [p, e].zip(crew).map { |ch, (name, seat)| [ch, name, seat] }, on: false)
    walk([p, snake[2]], [e, partner[2]])
    [[p, snake], [e, partner]].each { |ch, (*, dir)| ch.direction = dir }
  end

  # los pasos hasta (x, y): primero en horizontal; si asi cruzaria el jeep, rodeandolo por delante (por la fila de delante de su morro)
  def route(ch, x, y, jeep)
    jx, jy = pos(jeep); mid, front = jx + 0.5, (jy + 1).ceil           # (el centro del jeep y la primera fila libre delante de el)
    sy = ch.y; steps = []
    (steps += [:down] * (front - sy); sy = front) if (ch.x + 0.5 - mid) * (x + 0.5 - mid) < 0 && sy < front
    steps + ([x > ch.x ? :right : :left] * (x - ch.x).abs) + ([y > sy ? :down : :up] * (y - sy).abs)
  end

  # andan a la vez, cada uno sus pasos ([:down, :lower_left...]), sin chocar, a la velocidad speed, y con la camara quieta, yendo poco a
  # poco a cam ([display_x, display_y]) o, con follow, siguiendo a Snake como siempre. Con trail, el acompanante va detras del primero,
  # por las casillas que deja y a la distancia de siempre (MGFollow: si no, la cinta de Snake le tapa)
  def walk(*paths, cam: nil, speed: 4, follow: false, trail: false)    # (4: deprisa, van huyendo)
    dx, dy = $game_map.display_x, $game_map.display_y; t0 = System.uptime
    paths = paths.map { |ch, steps| ch.through = true; ch.move_speed = speed; [ch, steps.dup] }
    lead = paths[0][0]; last = [lead.x, lead.y]; left = []
    loop do
      paths.each { |ch, steps| ch.send(:"move_#{steps.shift}") if !ch.moving? && steps.any? }
      frame
      if trail && [lead.x, lead.y] != last
        left << last; last = [lead.x, lead.y]
        MGFollow.step(*left.shift) if left.size > MGFollow::GAP
      end
      k = cam ? [(System.uptime - t0) / 0.8, 1].min : 0; k = k * k * (3 - (2 * k))   # (suave)
      $game_map.display_x, $game_map.display_y = (cam || [dx, dy]).zip([dx, dy]).map { |to, from| (from + ((to - from) * k)).round } if !follow
      break if paths.all? { |ch, steps| steps.empty? && !ch.moving? } && k >= (cam ? 1 : 0) && !(trail && MGFollow.ev&.moving?)
    end
  end

  # --- la persecucion ---------------------------------------------------------------------------------------------------------------
  def chase(jeep_id, liquid_id)
    jeep, liq = $game_map.events[jeep_id], $game_map.events[liquid_id]
    pbBGMPlay("Huida")
    pbMessage(_INTL("Liquid os persigue en su jeep. Dispara con el botón A hasta detenerle."))   # (la cruceta, ya en el tramo libre)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 95_000
    fx = Sprite.new(vp); fx.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    bars = MGBars.new
    liq.instance_variable_set(:@character_name, "$jeep"); liq.through = true; liq.opacity = 255
    rolling(jeep, true); rolling(liq, true)
    board(jeep) unless MGJeep.riding?(jeep)
    MGJeep.ride(liq, [["liquid_sin", :driver]])
    won = false
    until won
      won = chase_round(jeep, liq, fx, bars)
      next if won
      bars.hide; fx.bitmap.clear
      pbSEPlay("Explosion", 90); $game_screen.start_flash(Color.new(255, 140, 80, 220), 14)
      pbMessage(_INTL("¡El jeep no aguanta más!"))
    end
    bars.hide; fx.bitmap.dispose; fx.dispose; vp.dispose
    true
  end

  def chase_round(jeep, liq, fx, bars)
    lane = LANES.index(LANES.min_by { |l| (l - pos(jeep)[0]).abs }); px, py = LANES[lane], LOOP[0]   # (en el carril en que venga)
    llane, lx = 1, LANES[1]
    hp, lhp = JEEP_HP, LIQUID_HP
    hurt = shot_cd = 0.0
    state, timer, shots = :move, 1.6, 0                                # Liquid: :move (va a un carril), :warn (fogonazo), :fire
    bullets = []; crates = []; next_crate = 2.5; tracers = []
    last = System.uptime
    loop do
      frame
      now = System.uptime; dt = [now - last, 0.05].min; last = now
      hurt -= dt; shot_cd -= dt; timer -= dt; next_crate -= dt
      # el jeep: carril a carril, con su deslizamiento y las ruedas inclinadas al cambiar
      lane -= 1 if Input.trigger?(Input::LEFT) && lane > 0
      lane += 1 if Input.trigger?(Input::RIGHT) && lane < 2
      d = LANES[lane] - px; px += d.clamp(-12 * dt, 12 * dt)          # (de carril a carril, en un cuarto de segundo)
      dir = d < -0.05 ? 4 : d > 0.05 ? 6 : 2
      py += SPEED * dt
      if py >= LOOP[1]                                                 # el tramo se repite: todo sube 12 filas a la vez
        py -= 12; bullets.each { |b| b[1] -= 12 }; crates.each { |c| c[1] -= 12 }
      end
      ly = py - BEHIND
      # Liquid: se pone en un carril (mas a menudo en el tuyo), avisa con un fogonazo y dispara una rafaga por el
      case state
      when :move                                                       # (al acabar de moverse, a por tu carril casi siempre)
        (llane = rand < 0.7 ? lane : rand(3); state = :aim) if timer <= 0
        lx += (LANES[llane] - lx).clamp(-5 * dt, 5 * dt)
      when :aim
        lx += (LANES[llane] - lx).clamp(-6 * dt, 6 * dt)
        (state = :warn; timer = WARN) if (lx - LANES[llane]).abs < 0.05
      when :warn
        (state = :fire; timer = 0; shots = BURST) if timer <= 0
      when :fire
        if timer <= 0
          bullets << [lx, ly + 1.2]; pbSEPlay("MGS disparo", 70, 90); shots -= 1; timer = GAP
          (state = :move; timer = 0.6 + (rand * 0.6); llane = ([0, 1, 2] - [lane]).sample) if shots <= 0   # (y se aparta de tu carril)
        end
      end
      # las cajas caidas por la calzada, por delante (se acercan al jeep)
      if next_crate <= 0
        crates << [LANES[rand(3)], py + 9.0]; next_crate = 1.6 + (rand * 1.4)
      end
      crates.each do |c|
        next if c[2] || (c[1] - py).abs > 0.7 || (c[0] - px).abs > 1.0
        c[2] = true; (hp -= CRATE; hurt = 0.8; pbSEPlay("Battle damage normal"); $game_screen.start_shake(4, 14, 10)) if hurt <= 0
      end
      crates.reject! { |c| c[1] < py - 4 || c[2] }
      # las balas de Liquid bajan por su carril
      bullets.each { |b| b[1] += 15 * dt }
      bullets.each do |b|
        next if b[2] || (b[1] - py).abs > 0.6 || (b[0] - px).abs > 0.9
        b[2] = true; (hp -= SHOT; hurt = 0.12; pbSEPlay("Battle damage normal", 80); $game_screen.start_shake(3, 12, 8)) if hurt <= 0
      end
      bullets.reject! { |b| b[2] || b[1] > py + 6 }
      # Snake dispara hacia atras, por su carril: le da a Liquid si va por el
      if Input.press?(Input::USE) && shot_cd <= 0
        shot_cd = 0.18; pbSEPlay("MGS disparo", 60, 120)
        tracers << [px, py - 0.8, ly + 0.4, 0.06]
        (lhp -= 1; pbSEPlay("Battle damage normal", 70, 130)) if (lx - px).abs < 0.9
      end
      # todo en su sitio
      place(jeep, px, py, dir); place(liq, lx, ly, (LANES[llane] - lx) < -0.05 ? 4 : (LANES[llane] - lx) > 0.05 ? 6 : 2)
      camera(LANES[1], py)
      draw(fx, bullets, crates, tracers, state == :warn ? [lx, ly] : nil, dt)
      @now = { lane: lane, px: px, py: py, liquid_lane: llane, lx: lx, state: state, crates: crates, bullets: bullets, hp: hp, lhp: lhp }   # (las pruebas)
      bars.show([[_INTL("JEEP"), hp.to_f / JEEP_HP], [_INTL("LIQUID"), lhp.to_f / LIQUID_HP, 120, MGBars::BOSS]])
      return true if lhp <= 0
      return false if hp <= 0
    end
  end

  def now = @now                                                       # (lo que pasa en la persecucion: para las pruebas, work/tests/escape_bot.rb)
  def scr(tx, ty) = [((tx * Game_Map::REAL_RES_X) - $game_map.display_x) / Game_Map::X_SUBPIXELS + 16,
                     ((ty * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS + 16]

  def draw(fx, bullets, crates, tracers, warn, dt)
    b = fx.bitmap; b.clear
    crates.each do |cx, cy|                                            # caja de madera caida, en 3/4
      x, y = scr(cx, cy); x -= 14; y -= 10
      b.fill_rect(x + 2, y + 22, 26, 4, Color.new(10, 14, 22, 90))
      b.fill_rect(x, y, 28, 24, Color.new(58, 44, 28)); b.fill_rect(x + 1, y + 1, 26, 9, Color.new(196, 160, 108))
      b.fill_rect(x + 1, y + 10, 26, 13, Color.new(140, 106, 60)); b.fill_rect(x + 1, y + 10, 26, 1, Color.new(224, 192, 138))
      b.fill_rect(x + 13, y + 11, 2, 12, Color.new(110, 82, 46))
    end
    bullets.each do |bx, by|
      x, y = scr(bx, by); b.fill_rect(x - 2, y - 5, 4, 10, Color.new(255, 150, 70)); b.fill_rect(x - 1, y - 3, 2, 6, Color.new(255, 240, 200))
    end
    tracers.each do |t|
      t[3] -= dt; x0, y0 = scr(t[0], t[1]); _, y1 = scr(t[0], t[2])
      (y1.to_i..y0.to_i).step(6) { |yy| b.fill_rect(x0 - 1, yy, 2, 3, Color.new(255, 230, 140)) }
    end
    tracers.reject! { |t| t[3] <= 0 }
    return if !warn
    x, y = scr(warn[0], warn[1] + 0.6)                                 # el fogonazo en el arma de Liquid: va a disparar
    b.fill_rect(x - 5, y - 5, 10, 10, Color.new(255, 220, 120, 200)); b.fill_rect(x - 2, y - 2, 4, 4, Color.new(255, 255, 230))
  end

  # vencido Liquid: el jeep sale solo, por el carril de la izquierda (libre de la mediana y del derrumbe), con Liquid detras embistiendo
  def final_run(jeep_id, liquid_id)
    jeep, liq = $game_map.events[jeep_id], $game_map.events[liquid_id]
    px, py = pos(jeep); lx, = pos(liq); t0 = System.uptime; last = t0
    loop do
      frame
      now = System.uptime; dt = [now - last, 0.05].min; last = now
      px += (LANES[0] - px).clamp(-6 * dt, 6 * dt); lx += (LANES[0] - lx).clamp(-6 * dt, 6 * dt)
      py += (SPEED + 2) * dt
      ram = Math.sin((now - t0) * 3).abs < 0.08
      place(jeep, px, py, 2); place(liq, lx, py - (ram ? 3.2 : 3.8), 2); camera(LANES[1], py)
      $game_screen.start_shake(4, 16, 6) if ram
      break if py >= 116.5                                             # (la boca: "exit" de escape_points.json)
    end
    pbSEPlay("Explosion", 90); $game_screen.start_shake(6, 20, 25)
    MGFade.fade_out(white: true, secs: 0.45)
    MGJeep.clear; $game_switches[SW_DONE] = true
  end
end

module MGCredits
  module_function

  def play(meryl_ending)
    pbBGMPlay("The Best is Yet to Come")                               # (la del final de MGS1, en los dos finales)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_999
    bg = Sprite.new(vp); bg.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    bg.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.new(8, 12, 18))

    txt = Sprite.new(vp)
    lines = [
      "POKÉMON METAL GEAR",
      "",
      meryl_ending ? "Final A — Meryl Silverburgh" : "Final B — Hal «Otacon» Emmerich (Philanthropy)",
      "",
      "Basado en Metal Gear Solid (Konami, 1998)",
      "sobre Pokémon Essentials v21.1",
      "",
      "Autor y dirección: Alberto",
      "Diseño de mapas, sistemas y guion en español",
      "",
      "Reparto principal",
      "Solid Snake — Liquid Snake",
      "Meryl Silverburgh — Roy Campbell",
      "Hal «Otacon» Emmerich — Naomi Hunter",
      "Mei Ling — Nastasha Romanenko",
      "Revolver Ocelot — Gray Fox",
      "Psycho Mantis — Sniper Wolf — Vulcan Raven",
      "",
      "«Los humanos pueden elegir el tipo de vida",
      "que desean vivir. Vive, Snake.»",
      "",
      "¡Gracias por jugar a Pokémon Metal Gear!",
      "El posjuego ya está desbloqueado."
    ]
    h = [lines.size * 28 + 80, Graphics.height + 120].max
    bmp = Bitmap.new(Graphics.width, h)
    pbSetSystemFont(bmp)
    lines.each_with_index do |line, i|
      bmp.font.size = i == 0 ? 30 : 22
      bmp.font.color = i == 0 ? Color.new(120, 220, 170) : Color.new(228, 236, 240)
      bmp.draw_text(16, 40 + i * 28, Graphics.width - 32, 28, _INTL(line), 1)
    end
    txt.bitmap = bmp
    txt.y = Graphics.height

    total_h = h + Graphics.height
    t0 = System.uptime
    dur = 18.0
    loop do
      Graphics.update; Input.update
      el = System.uptime - t0
      break if el >= dur || Input.trigger?(Input::USE) || Input.trigger?(Input::BACK)
      txt.y = (Graphics.height - (total_h * (el / dur))).round
    end
    MGFade.fade_out(white: false, secs: 0.4)
    pbBGMFade(1.0)
    ocelot_call(vp)
    $game_switches[MGEscape::SW_CLEARED] = true
    $player.heal_party
    bmp.dispose; txt.dispose; bg.bitmap.dispose; bg.dispose; vp.dispose
  end

  # tras los creditos, a negro, la llamada de Ocelot (MGS1; el guion en castellano, resumido): da cuenta al Presidente. Solo se oye a Ocelot
  def ocelot_call(vp)
    black = Sprite.new(vp); black.bitmap = Bitmap.new(Graphics.width, Graphics.height); black.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.new(0, 0, 0))
    pbWait(1.2); pbSEPlay("MGS codec", 60); pbWait(1.0)
    ["Sí, señor. La unidad entera ha caído... Solo esos dos siguen con vida.",
     "¿El vector? FoxDie se activará muy pronto, tal y como estaba previsto.",
     "Los datos de la cabeza nuclear de REX están a salvo conmigo.",
     "No, señor. Nadie sabe quién soy en realidad. El único que lo sabía, el Jefe DARPA, ya no está.",
     "Al final ganó el que se creía inferior... Y el otro tampoco sabe la verdad.",
     "Nadie sabe que usted era el tercero... Solidus.",
     "¿La mujer? Entendido. La mantendré vigilada.",
     "Sí... Adiós, señor Presidente."].each { |l| pbMessage(_INTL("Ocelot: {1}", l)) }
    pbWait(1.0); black.bitmap.dispose; black.dispose
  end
end
