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
    MGJeep.update; MGBarrier.update; MGCrashSite.update
  end
  alias __mg_jeep_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_jeep_dispose_spritesets) || private_method_defined?(:__mg_jeep_dispose_spritesets)
  def disposeSpritesets(*args)
    MGJeep.clear; MGBarrier.dispose; MGCrashSite.dispose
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

# Lo que deja el choque en la salida (mapa 133): el guardarrail roto (Pictures/escape_guardarrail_roto, de tools/blocks/escape_blocks.py: encima
# del suelo y debajo de los personajes; su esquina, RAIL_AT) y el humo y las explosiones pequenas del jeep de Snake, que queda en mal estado
# (SMOKE_AT, su capo). Desde
# que el jeep lo rompe (MGCrashSite.on, en el choque) y despues, con el interruptor del choque
module MGCrashSite
  MAP, RAIL_AT, SMOKE_AT = 133, [12, 7], [14.0, 10.6]                  # (RAIL_AT: "rail_cut" de escape_points.json; con el margen de rocas de los lados)
  module_function

  def on = (@on = true)
  def update
    return dispose if $game_map&.map_id != MAP || !$scene.is_a?(Scene_Map) || !(@on || $game_switches[MGEscape::SW_CRASHED])
    vp = Spriteset_Map.viewport
    (@rail = Sprite.new(vp); @rail.bitmap = RPG::Cache.picture("escape_guardarrail_roto"); @rail.z = 1) if !@rail || @rail.disposed?
    (@fog = Sprite.new(vp); @fog.bitmap = Bitmap.new(Graphics.width, Graphics.height); @fog.z = 2000; @puffs = []; @next = 0; @pops = []; @next_pop = 0) if !@fog || @fog.disposed?
    dx, dy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
    @rail.x = (RAIL_AT[0] * 32) - dx; @rail.y = (RAIL_AT[1] * 32) - dy; pbDayNightTint(@rail)   # (con el tono del mapa, como las baldosas)
    now = System.uptime
    (@puffs << [(SMOKE_AT[0] * 32) + rand(16) - 8, SMOKE_AT[1] * 32, now]; @next = now + 0.18) if now >= @next && $game_switches[MGEscape::SW_CRASHED]
    @puffs.reject! { |_, _, t| now - t > 1.6 }
    if now >= @next_pop && $game_switches[MGEscape::SW_CRASHED]          # (y, de vez en cuando, una explosion pequena: su fogonazo y su chispazo)
      @pops << [(SMOKE_AT[0] * 32) + rand(40) - 20, (SMOKE_AT[1] * 32) + rand(24), now]; @next_pop = now + 2.5 + (rand * 3.5)
      pbSEPlay("Explosion", 40, 140) if @pops.length == 1 || rand < 0.7
    end
    @pops.reject! { |_, _, t| now - t > 0.35 }
    b = @fog.bitmap; b.clear; pbDayNightTint(@fog)
    @puffs.each do |x, y, t|                                           # (bocanadas que suben, crecen y se van)
      k = (now - t) / 1.6; r = (5 + (10 * k)).round; c = Color.new(150, 152, 158, (150 * (1 - k)).round)
      cx, cy = x - dx + (6 * Math.sin((t * 7) + (k * 3))), y - dy - (40 * k)
      b.fill_rect(cx - r, cy - (r / 2), r * 2, r, c); b.fill_rect(cx - (r / 2), cy - r, r, r * 2, c)
    end
    @pops.each do |x, y, t|
      k = (now - t) / 0.35; r = (4 + (8 * k)).round; cx, cy = x - dx, y - dy
      b.fill_rect(cx - r, cy - r, r * 2, r * 2, Color.new(255, 170, 70, (200 * (1 - k)).round))
      b.fill_rect(cx - (r / 2), cy - (r / 2), r, r, Color.new(255, 245, 200, (230 * (1 - k)).round))
      4.times { |i| a = (i * 1.57) + t; b.fill_rect(cx + (Math.cos(a) * r * 1.6), cy + (Math.sin(a) * r * 1.6), 2, 2, Color.new(255, 220, 120)) }
    end
  end
  def dispose
    [@rail, @fog].each { |s| next if !s || s.disposed?; s.bitmap.dispose if s == @fog; s.dispose }
    @rail = @fog = nil; @on = false
  end
end

module MGEscape
  SW_DONE, SW_CLEARED = 265, 264
  LANES = [10.5, 13.5, 16.5]                                           # los tres carriles (x, casillas; los de tools/blocks/escape_blocks.py)
  LOOP = [66.0, 78.0]                                                  # el tramo abierto que se repite sin costuras (12 filas)
  FREE_LOOP, FREE_SECS = [30.0, 42.0], 12.0                             # el tramo libre entre los controles: se repite (12 filas) mientras dura
  SPEED = 6.0                                                          # (casillas por segundo)
  BEHIND = 5.45                                                        # Liquid, tantas filas por detras: de su jeep, arriba, se ve la mitad
  CAM_Y = 300                                                          # (la base del jeep, en pantalla: abajo, para que se vea lo de detras)
  JEEP_HP, LIQUID_HP = 100, 56
  SHOT, RATION_HP = 7, 25                                              # lo que quita una bala de Liquid y lo que cura una racion del suelo
  WARN, BURST, GAP = 0.5, 3, 0.16                                      # el fogonazo antes de disparar, las balas de la rafaga y entre ellas
  MUZZLE, LMUZZLE, BACK = 4.8, 1.25, 4.1                               # filas desde la base de cada jeep (en coordenadas de scr): la boca de
                                                                       #   nuestra ametralladora (atras), la de la de Liquid (delante, sobre su
                                                                       #   capo) y nuestra trasera (tools/jeep_sprite.py: el fotograma, 172 px)
  ROCKS = [84.4, 92.2]                                                 # (las filas del derrumbe del final: ROCK_SPAN de escape_blocks.py)
  ENGINE = "Camion motor"                                              # (el motor de los jeeps, mientras estan en marcha o al ralenti)
  # las fases, segun la vida que le quede a Liquid (como el tunel de MGS1: el derrumbe y luego la mediana): por debajo de 2/3, rocas caidas
  # contra el muro de la derecha, que cierran su carril; por debajo de 1/3, tramos de mediana en el de en medio (y alguna roca). Sus piezas,
  # las del mapa sueltas (tools/blocks/escape_blocks.py, PIECES): dibujo, su columna izquierda, filas de lo que ocupan (desde lo alto del
  # dibujo) y columnas que cierran
  OBSTACLES = { rocks: ["escape_rocas", 14, [0.4, 8.2], [15.31, 21.0]], median: ["escape_mediana", 12, [0.0, 6.0], [12.88, 14.12]] }
  HIT = 10                                                             # (lo que quita chocar con ellas)
  module_function

  def place(ch, tx, ty, dir = nil)
    ch.instance_variable_set(:@real_x, (tx * Game_Map::REAL_RES_X).round); ch.instance_variable_set(:@real_y, (ty * Game_Map::REAL_RES_Y).round)
    ch.instance_variable_set(:@x, tx.round); ch.instance_variable_set(:@y, ty.round)
    ch.direction = dir if dir
  end
  def camera(tx, ty)
    sx = (tx * Game_Map::REAL_RES_X) - (((Graphics.width / 2) - 16) * Game_Map::X_SUBPIXELS)
    sy = (ty * Game_Map::REAL_RES_Y) - ((CAM_Y - 32) * Game_Map::Y_SUBPIXELS)
    $game_map.display_x = sx.round.clamp(0, [($game_map.width * Game_Map::REAL_RES_X) - (Graphics.width * Game_Map::X_SUBPIXELS), 0].max)
    $game_map.display_y = sy.round.clamp(0, [($game_map.height * Game_Map::REAL_RES_Y) - (Graphics.height * Game_Map::Y_SUBPIXELS), 0].max)
  end
  def pos(ch) = [ch.real_x.to_f / Game_Map::REAL_RES_X, ch.real_y.to_f / Game_Map::REAL_RES_Y]
  def frame = (Graphics.update; Input.update; pbUpdateSceneMap; MGJeep.update; MGBarrier.update)

  def drive(ev, to_y, secs = nil)
    jeep = ev.is_a?(Integer) ? $game_map.events[ev] : ev
    x, y = pos(jeep); secs ||= (to_y - y).abs / SPEED
    rolling(jeep, true); engine(true)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      place(jeep, x, y + ((to_y - y) * k), 2); camera(x, y + ((to_y - y) * k)); frame
      break if k >= 1
    end
    rolling(jeep, false)                                               # (parado: las ruedas, quietas)
  end
  # entre los controles conduce el jugador, sin peligro: de la fila y0 a la y1 cambia de carril con la cruceta y dispara con el boton A (como
  # en la persecucion; al empezar, sus instrucciones); despues el jeep vuelve solo al carril de la izquierda y para delante de la barrera
  # (to_y). Filas: "free" de escape_points.json
  def free_drive(ev, y0, y1, to_y)
    jeep = ev.is_a?(Integer) ? $game_map.events[ev] : ev
    px, py = pos(jeep); lane = 0; last = t0 = System.uptime; told = false
    rolling(jeep, true); engine(true); fx_on
    loop do
      frame
      if !told && py >= y0
        told = true; last = t0 = System.uptime
        MGIntro.instructions([_INTL("Huid por el túnel en el jeep."), _INTL("Cambia de carril con la cruceta y dispara con el botón A.")])
      end
      now = System.uptime; dt = [now - last, 0.05].min; last = now
      if py.between?(y0, y1)
        lane -= 1 if Input.trigger?(Input::LEFT) && lane > 0
        lane += 1 if Input.trigger?(Input::RIGHT) && lane < 2
        gun(px, py, dt)
      elsif py > y1
        lane = 0
      end
      d = LANES[lane] - px; px += d.clamp(-12 * dt, 12 * dt)
      py = [py + (SPEED * dt), to_y].min
      (py -= 12; shift(-12)) if py >= FREE_LOOP[1] && told && now - t0 < FREE_SECS   # (el tramo se repite sin costuras, como el de la persecucion)
      @shots.each { |s| s[1] -= 24 * dt }; @shots.reject! { |s| s[1] < py - 12 }
      place(jeep, px, py, d < -0.05 ? 4 : d > 0.05 ? 6 : 2); camera(LANES[0], py); draw(dt)
      @now = { lane: lane, px: px, py: py }                           # (las pruebas)
      break if py >= to_y && (px - LANES[0]).abs < 0.01
    end
    fx_off; jeep.direction = 2; rolling(jeep, false)
  end
  def engine(on) = on ? (pbBGSPlay(ENGINE, 70) if $game_system.playing_bgs&.name != ENGINE) : pbBGSFade(0.6)
  def rolling(jeep, on) = (jeep.instance_variable_set(:@step_anime, on); jeep.instance_variable_set(:@walk_anime, false))   # (las ruedas giran)

  def crew = [["snake_walk", :gunner], [$game_switches[198] ? "otacon" : "meryl_chaleco", :driver]]   # (Snake y su acompanante, el evento 3)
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
  def get_off(jeep, snake, partner, e = $game_map.events[3])
    p = $game_player
    dx, dy = $game_map.display_x, $game_map.display_y
    [[p, snake], [e, partner]].each { |ch, (x, y)| ch.moveto(x, y); ch.transparent = true }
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
    was = paths.map { |ch, _| ch.through }                             # (atraviesan mientras andan; luego, como estaban: si no, Snake se
    #                                                                      quedaba atravesandolo todo, hasta en el posjuego)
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
    paths.zip(was).each { |(ch, _), w| ch.through = w }
  end

  # --- la persecucion ---------------------------------------------------------------------------------------------------------------
  # si el jeep se queda sin vida, GAME OVER (gameover.rb): CONTINUAR, otra vez desde el principio; SALIR, a la pantalla de titulo (false)
  def active? = !!@running                                             # (el minijuego, en marcha: las puertas, bloqueadas, MGBossLock)
  def chase(jeep_id, liquid_id)
    @running = true
    chase_loop(jeep_id, liquid_id)
  ensure
    @running = false
  end
  def chase_loop(jeep_id, liquid_id)
    jeep, liq = $game_map.events[jeep_id], $game_map.events[liquid_id]
    fx_on; bars = MGBars.new
    liq.instance_variable_set(:@character_name, "$jeep_liquid"); liq.through = true; liq.opacity = 255   # (su ametralladora, hacia delante)
    rolling(jeep, true); rolling(liq, true)
    board(jeep) unless MGJeep.riding?(jeep)
    MGJeep.ride(liq, [["liquid_sin", :driver]])
    pbBGMPlay("Huida") if $game_system.playing_bgm&.name != "Huida"
    liquid_arrives(jeep, liq)
    MGIntro.instructions([_INTL("Liquid os persigue en su jeep y os dispara."), _INTL("Dispárale con el botón A hasta detenerle.")])
    loop do
      pbBGMPlay("Huida") if $game_system.playing_bgm&.name != "Huida"   # (tras un GAME OVER)
      engine(true)
      break if chase_round(jeep, liq, bars)
      bars.hide; @fx.bitmap.clear
      pbSEPlay("Explosion", 90); $game_screen.start_flash(Color.new(255, 140, 80, 220), 14); $game_screen.start_shake(6, 20, 20)
      t = System.uptime; frame while System.uptime - t < 1.2
      next if MGGameOver.show
      bars.hide; fx_off; MGJeep.clear; $scene = pbCallTitle
      return false
    end
    bars.hide; fx_off
    true
  end

  # Liquid aparece por detras (MGS1, el guion en castellano: Snake oye otro motor y ve llegar otro jeep con Liquid al volante): su jeep llega
  # desde lejos hasta su sitio en la persecucion mientras el de Snake sigue, durante un tramo entero (12 filas: acaba donde empieza
  # chase_round, sin salto); y hablan, antes de las instrucciones (que no lo adelanten)
  ARRIVE_FROM = 7.0                                                    # (filas mas atras de las de la persecucion: fuera de la pantalla)
  def liquid_arrives(jeep, liq)
    px, py, gone, last = pos(jeep)[0], LOOP[0], 0.0, System.uptime
    while gone < 12
      frame
      now = System.uptime; dt = [now - last, 0.05].min; last = now
      step = [SPEED * dt, 12 - gone].min; py += step; gone += step
      k = gone / 12.0
      place(jeep, px, py, 2); place(liq, LANES[1], py - BEHIND - (ARRIVE_FROM * ((1 - k)**2)), 2)
      camera(LANES[1], py)
    end
    py -= 12; place(jeep, px, py, 2); place(liq, LANES[1], py - BEHIND, 2); camera(LANES[1], py); frame   # (el mismo tramo, 12 filas antes)
    pbMessage(_INTL("Liquid: ¡Aún no, Snake! ¡Aún no ha acabado!"))
    pbMessage(_INTL("Snake: ¡Liquid!"))
  end

  def chase_round(jeep, liq, bars)
    lane = LANES.index(LANES.min_by { |l| (l - pos(jeep)[0]).abs }); px, py = LANES[lane], LOOP[0]   # (en el carril en que venga)
    llane, lx = 1, LANES[1]
    hp, lhp = JEEP_HP, LIQUID_HP
    state, timer, shots = :move, 1.6, 0                                # Liquid: :move (va a un carril), :warn (fogonazo), :fire
    @bullets = []; @rations = []; @shots.clear; @sparks.clear; next_ration = 6.0
    clear_obstacles; phase = 0; next_obst = 0.0
    last = System.uptime
    loop do
      frame
      now = System.uptime; dt = [now - last, 0.05].min; last = now
      timer -= dt; next_ration -= dt; next_obst -= dt
      # el jeep: carril a carril, con su deslizamiento y las ruedas inclinadas al cambiar
      lane -= 1 if Input.trigger?(Input::LEFT) && lane > 0
      lane += 1 if Input.trigger?(Input::RIGHT) && lane < 2
      d = LANES[lane] - px; px += d.clamp(-12 * dt, 12 * dt)          # (de carril a carril, en un cuarto de segundo)
      dir = d < -0.05 ? 4 : d > 0.05 ? 6 : 2
      py += SPEED * dt
      (py -= 12; shift(-12)) if py >= LOOP[1]                          # el tramo se repite: todo sube 12 filas a la vez
      ly = py - BEHIND
      # las fases: al bajarle la vida a Liquid, el derrumbe y luego la mediana, por delante (aparecen por abajo); chocar quita vida y echa al
      # jeep a un carril libre
      ph = lhp > LIQUID_HP * 2 / 3 ? 0 : lhp > LIQUID_HP / 3 ? 1 : 2
      (phase = ph; pbSEPlay("PRSFX- Earthquake", 80); $game_screen.start_shake(5, 20, 30); next_obst = 1.0) if ph > phase
      if phase > 0 && next_obst <= 0
        kind = phase == 1 || rand < 0.3 ? :rocks : :median
        add_obstacle(kind, py + 3.2); next_obst = (phase == 1 ? 3.5 : 3.0) + (rand * 1.5)
      end
      @obst.each do |o|
        next if o[:hit] || !over?(o, py - 3.6, py + 1) || !in_lane?(o, px)
        o[:hit] = true; hp -= HIT; pbSEPlay("Rock Smash", 90); $game_screen.start_shake(5, 16, 10)
        lane = ([0, 1, 2] - blocked(py - 3.6, py + 1)).min_by { |l| (LANES[l] - px).abs } || lane   # (rebota a un carril libre)
      end
      @obst.reject! { |o| (o[:top] + OBSTACLES[o[:kind]][2][1] < py - 10) && (o[:spr].dispose || true) }
      # Liquid: se pone en un carril (mas a menudo en el tuyo), avisa con un fogonazo y dispara una rafaga hacia delante, por el; si le llega
      # algo de lo de la calzada a su carril, se aparta (y deja de disparar)
      lfree = [0, 1, 2] - blocked(ly - 4.6, ly + 4.0)
      (llane = lfree.min_by { |l| (LANES[l] - lx).abs }; state = :move; timer = 0.4) if !lfree.include?(llane) && lfree.any?
      case state
      when :move                                                       # (al acabar de moverse, a por tu carril casi siempre)
        (llane = rand < 0.7 && lfree.include?(lane) ? lane : (lfree.sample || llane); state = :aim) if timer <= 0
        lx += (LANES[llane] - lx).clamp(-5 * dt, 5 * dt)
      when :aim
        lx += (LANES[llane] - lx).clamp(-6 * dt, 6 * dt)
        (state = :warn; timer = WARN) if (lx - LANES[llane]).abs < 0.05
      when :warn
        (state = :fire; timer = 0; shots = BURST) if timer <= 0
      when :fire
        if timer <= 0
          @bullets << [lx, ly - LMUZZLE]; @sparks << [lx, ly - LMUZZLE, 0.06]; pbSEPlay("MGS disparo", 90, 85); shots -= 1; timer = GAP
          (state = :move; timer = 0.6 + (rand * 0.6); llane = ([0, 1, 2] - [lane]).sample) if shots <= 0   # (y se aparta de tu carril)
        end
      end
      # las raciones (las del rapel y el almacen de Raven: MGRappel), por la calzada: al pasarles por encima, curan al jeep
      if next_ration <= 0 && (free = [0, 1, 2] - blocked(py + 3.5, py + 5.5)).any?
        @rations << [LANES[free.sample], py + 5.0]; next_ration = 10.0 + (rand * 4)
      end
      @rations.reject! do |r|
        got = r[1].between?(py - BACK, py + 0.3) && (r[0] - px).abs < 1.2
        (hp = [hp + RATION_HP, JEEP_HP].min; pbSEPlay("MGS item used")) if got
        got || r[1] < py - 12
      end
      # las balas de Liquid bajan por su carril hasta nuestra trasera
      @bullets.each { |b| b[1] += 15 * dt }
      @bullets.reject! do |b|
        hit = b[1] >= py - BACK && (b[0] - px).abs < 1.1
        (hp -= SHOT; pbSEPlay("Battle damage super", 85); $game_screen.start_shake(3, 12, 8); @sparks << [b[0], py - BACK, 0.12]) if hit
        hit || b[1] > py + 2
      end
      # Snake dispara hacia atras: sus balas suben hasta el capo de Liquid, si va por su carril
      gun(px, py, dt)
      @shots.each { |s| s[1] -= 24 * dt }
      @shots.reject! do |s|
        hit = s[1] <= ly - 0.1 && (s[0] - lx).abs < 1.0
        (lhp -= 1; pbSEPlay("Battle damage normal", 80, 130); @sparks << [s[0], ly - 0.1, 0.1]) if hit
        hit || s[1] < py - 12
      end
      # todo en su sitio
      place(jeep, px, py, dir); place(liq, lx, ly, (LANES[llane] - lx) < -0.05 ? 4 : (LANES[llane] - lx) > 0.05 ? 6 : 2)
      camera(LANES[1], py)
      draw(dt, state == :warn ? [lx, ly - LMUZZLE] : nil)
      @now = { lane: lane, px: px, py: py, liquid_lane: llane, lx: lx, state: state, rations: @rations, bullets: @bullets, hp: hp, lhp: lhp,
               phase: phase, blocked: blocked(py - 3.6, py + 6) }   # (las pruebas)
      bars.show([[_INTL("JEEP"), hp.to_f / JEEP_HP], [_INTL("LIQUID"), lhp.to_f / LIQUID_HP, 120, MGBars::BOSS]])
      return true if lhp <= 0
      return false if hp <= 0
    end
  end

  def now = @now                                                       # (lo que pasa en la persecucion: para las pruebas, work/tests/escape_bot.rb)
  def scr(tx, ty) = [((tx * Game_Map::REAL_RES_X) - $game_map.display_x) / Game_Map::X_SUBPIXELS + 16,
                     ((ty * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS + 16]

  # la capa de los disparos, las raciones y los fogonazos (encima del mapa), con lo que hay en ella: nuestras balas (@shots), las de Liquid
  # (@bullets), las raciones (@rations) y los fogonazos (@sparks: x, y, lo que le queda)
  def fx_on
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 95_000
    @fx = Sprite.new(@vp); @fx.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    @shots, @bullets, @rations, @sparks, @cd = [], [], [], [], 0.0
    clear_obstacles
  end
  def fx_off = (clear_obstacles; @fx.bitmap.dispose; @fx.dispose; @vp.dispose)
  def shift(dy) = ([@shots, @bullets, @rations, @sparks].each { |l| l.each { |o| o[1] += dy } }; (@obst || []).each { |o| o[:top] += dy })

  # lo de las fases en la calzada (OBSTACLES): o[:top], la fila de lo alto de su dibujo; en el mapa, debajo de los jeeps segun su base
  def add_obstacle(kind, top)
    name, col, = OBSTACLES[kind]
    s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture(name)
    @obst << { kind: kind, top: top, col: col, spr: s }
  end
  def clear_obstacles = ((@obst || []).each { |o| o[:spr].dispose }; @obst = [])
  def over?(o, y0, y1) = (r = OBSTACLES[o[:kind]][2]) && o[:top] + r[0] < y1 && o[:top] + r[1] > y0   # (filas del mapa: la casilla y, de y a y + 1)
  def in_lane?(o, x) = (c = OBSTACLES[o[:kind]][3]) && x + 1.55 > c[0] && x - 1.55 < c[1]         # (el jeep: 1,55 casillas a cada lado)
  def blocked(y0, y1) = [0, 1, 2].select { |l| @obst.any? { |o| over?(o, y0, y1) && in_lane?(o, LANES[l]) } }
  def place_obstacles
    @obst.each do |o|
      x, y = scr(o[:col], o[:top]); o[:spr].x = x - 16; o[:spr].y = y - 16
      o[:spr].z = o[:spr].y + o[:spr].bitmap.height                  # (como los personajes: por su base)
    end
  end

  # Snake dispara con el boton A (mantenido), hacia atras: de la boca de la ametralladora salen las balas, con su fogonazo
  def gun(px, py, dt)
    @cd -= dt
    return if !Input.press?(Input::USE) || @cd > 0
    @cd = 0.18; @shots << [px, py - MUZZLE]; @sparks << [px, py - MUZZLE, 0.05]; pbSEPlay("MGS disparo", 80, 120)
  end

  def draw(dt, warn = nil)
    place_obstacles
    b = @fx.bitmap; b.clear
    rb = MGRappel.ration_bitmap
    @rations.each { |rx, ry| x, y = scr(rx, ry); b.blt(x - (rb.width / 2), y - (rb.height / 2), rb, rb.rect) }
    @shots.each do |sx, sy|                                            # (las nuestras, subiendo; las de Liquid, bajando)
      x, y = scr(sx, sy); b.fill_rect(x - 1, y - 2, 3, 10, Color.new(255, 214, 110)); b.fill_rect(x, y - 1, 1, 6, Color.new(255, 250, 225))
    end
    @bullets.each do |bx, by|
      x, y = scr(bx, by); b.fill_rect(x - 1, y - 8, 3, 10, Color.new(255, 150, 70)); b.fill_rect(x, y - 5, 1, 6, Color.new(255, 240, 200))
    end
    @sparks.each do |s|
      s[2] -= dt; x, y = scr(s[0], s[1])
      b.fill_rect(x - 4, y - 4, 8, 8, Color.new(255, 210, 110, 200)); b.fill_rect(x - 2, y - 2, 4, 4, Color.new(255, 255, 235))
    end
    @sparks.reject! { |s| s[2] <= 0 }
    (@smoke || []).each do |m|                                         # humo (y nieve levantada, :snow): bocanadas que crecen y se van (m[5]: lo que bajan por segundo; si no, suben)
      m[2] -= dt; m[1] += dt * (m[5] || -1.2); k = m[2].clamp(0, 1); x, y = scr(m[0], m[1]); r = (m[3] * (14 - (8 * k))).round
      c = m[4] == :snow ? Color.new(236, 242, 250, (200 * k).round) : Color.new(150, 152, 158, (190 * k).round)
      b.fill_rect(x - r, y - (r / 2), r * 2, r, c); b.fill_rect(x - (r / 2), y - r, r, r * 2, c)
    end
    @smoke&.reject! { |m| m[2] <= 0 }
    return if !warn
    x, y = scr(*warn)                                                  # el fogonazo en el arma de Liquid: va a disparar
    b.fill_rect(x - 5, y - 5, 10, 10, Color.new(255, 220, 120, 200)); b.fill_rect(x - 2, y - 2, 4, 4, Color.new(255, 255, 230))
  end

  # vencido Liquid: el jeep sale solo, por el carril de la izquierda (libre de la mediana y del derrumbe), y Liquid le sigue detras, a la
  # misma distancia, con su jeep echando humo, chispas y alguna explosion; a la salida, a blanco (el choque, fuera: crash)
  def final_run(jeep_id, liquid_id)
    jeep, liq = $game_map.events[jeep_id], $game_map.events[liquid_id]
    px, py = pos(jeep); lx, = pos(liq); last = System.uptime; puff = boom = 0.0; bump = false; said = 0
    fx_on; @smoke = []
    who = $game_switches[198] ? "Otacon" : "Meryl"
    over_jeep = Struct.new(:screen_x, :screen_y).new(jeep.screen_x, jeep.screen_y - 120)   # (encima del jeep: la camara le sigue)
    loop do
      frame
      now = System.uptime; dt = [now - last, 0.05].min; last = now; puff -= dt; boom -= dt
      py += (SPEED + 2) * dt; ly = py - BEHIND
      # Liquid, a la altura del derrumbe, se descontrola hacia la derecha y pasa por encima de las rocas, dando botes; luego sigue por ahi
      wild = ly + 1 > ROCKS[0] - 4; over = ly + 1 > ROCKS[0] && ly - 3.6 < ROCKS[1]
      lx += ((wild ? LANES[2] + (0.4 * Math.sin(now * 9)) : LANES[0]) - lx).clamp(-6 * dt, 6 * dt)
      px += (LANES[0] - px).clamp(-6 * dt, 6 * dt)
      hop = over ? 0.45 * Math.sin(now * 16).abs : 0
      if over && hop < 0.05 && !bump                                   # (cada bote contra las rocas)
        bump = true; pbSEPlay("Rock Smash", 80); $game_screen.start_shake(4, 16, 6); 3.times { @sparks << [lx + ((rand - 0.5) * 2.4), ly + 0.2, 0.15] }
      elsif hop > 0.2
        bump = false
      end
      (@smoke << [lx + (rand - 0.5), ly - 1.2, 0.9, 1.5, nil, SPEED - 1]; puff = 0.07) if puff <= 0   # (el humo, de su capo: se queda atras)
      if boom <= 0                                                     # (chispas y, de vez en cuando, una explosion)
        2.times { @sparks << [lx + ((rand - 0.5) * 2), ly - 0.6 - rand, 0.12] }; boom = 0.12 + (rand * 0.2)
        (pbSEPlay("Explosion", 55, 120); $game_screen.start_shake(3, 14, 6); @smoke << [lx, ly - 1.0, 0.5, 2.2, nil, SPEED]) if rand < 0.25
      end
      place(jeep, px, py, 2); place(liq, lx, ly - hop, wild && !over ? 6 : 2); camera(LANES[1], py); draw(dt)
      # el acompanante, al ver la salida (MGS1): sin parar, encima del jeep
      (said = 1; MGPop.say(over_jeep, _INTL("{1}: ¡Mira Snake, hay luz!", who))) if said == 0 && py >= 98
      (said = 2; MGPop.say(over_jeep, _INTL("{1}: ¡Vamos a chocar!", who))) if said == 1 && py >= 110
      break if py >= 116.5                                             # (la boca: "exit" de escape_points.json)
    end
    pbSEPlay("Explosion", 90); $game_screen.start_shake(6, 20, 25)
    MGFade.fade_out(white: true, secs: 0.45)
    fx_off; MGJeep.clear; $game_switches[SW_DONE] = true
  end

  # el choque, ya fuera (mapa 133, tras el blanco): el jeep de Snake sale del tunel (por arriba), rompe el guardarrail y se queda en la cornisa, a
  # la izquierda, sin volcar pero echando humo (MGCrashSite); el de Liquid sale rodando hacia la derecha, por encima del guardarrail, y se queda
  # boca abajo. Los dos, en el sitio de sus eventos (mine y his: con el interruptor SW_CRASHED, el de Snake tal cual y el de Liquid volcado).
  # Snake y su acompanante (partner) saltan del jeep, como en los controles, y se ponen delante (snake y mate: [x, y, pasos, direccion])
  CRASH = [[[20.0, 1.0], [18.6, 7.6]], [[23.5, 0.5], [24.0, 6.0]]]    # (de donde sale cada uno y por donde pasa el guardarrail: el hueco, 17-21;
  #                                                                      con las 8 columnas del margen de rocas de los lados: escape_blocks.py, OX)
  SW_CRASHED = 270
  def crash(mine, his, partner, snake, mate)
    me, him = $game_map.events[mine], $game_map.events[his]; ends = [me, him].map { |e| [e.x.to_f, e.y.to_f] }
    look = ->(e, g, d) { e.instance_variable_set(:@character_name, g); e.direction = d }
    look.(me, "$jeep", 2); look.(him, "$jeep_liquid", 2)
    [me, him].each { |e| e.through = true; e.transparent = false; rolling(e, true) }
    $game_player.transparent = true; partner.transparent = true
    MGJeep.ride(me, crew); MGJeep.ride(him, [["liquid_sin", :driver]])
    fx_on; @smoke = []; engine(true)
    run = lambda do |secs, &blk|                                       # (k, de 0 a 1, en secs segundos)
      t0 = last = System.uptime
      loop do
        frame; now = System.uptime; dt = now - last; last = now; k = [(now - t0) / secs, 1].min
        blk.call(k); draw(dt); break if k >= 1
      end
    end
    (a, b), (la, lb) = CRASH
    run.(0.7) do |k|                                                   # salen: Snake, hacia el guardarrail; Liquid, detras, ya sin control
      place(me, a[0] + ((b[0] - a[0]) * k), a[1] + ((b[1] - a[1]) * k), 4)
      place(him, la[0] + ((lb[0] - la[0]) * k * 0.6), la[1] + ((lb[1] - la[1]) * k * 0.6) - (0.5 * Math.sin(k * Math::PI)), 6)
    end
    pbSEPlay("Rock Smash", 100); pbSEPlay("Battle damage super", 90); $game_screen.start_shake(6, 20, 12); MGRumble.pulse(500)
    pbBGMFade(1.5)                                                     # (con el choque se acaba la musica de la huida, la del tunel: la salida no tiene)
    MGCrashSite.on; 5.times { @sparks << [b[0] + ((rand - 0.5) * 3), b[1] - rand, 0.25] }
    MGJeep.clear(him)                                                  # (Liquid, dentro mientras da vueltas)
    lm = [la[0] + ((lb[0] - la[0]) * 0.6), la[1] + ((lb[1] - la[1]) * 0.6)]; bounce = 0
    run.(1.2) do |k|                                                   # Snake derrapa hasta pararse; Liquid da vueltas hacia la derecha y cae
      e = 1 - ((1 - k)**2)                                             #   (frenando)
      place(me, b[0] + ((ends[0][0] - b[0]) * e), b[1] + ((ends[0][1] - b[1]) * e), k < 0.85 ? 4 : 2)
      (x1, y1) = ends[1]; h = 1.4 * ((Math.sin(k * Math::PI * 3).abs) * (1 - (k * 0.6)))   # (tres botes, cada vez mas bajos)
      look.(him, *(k >= 1 || (k * 6).to_i.odd? ? ["$jeep_volcado", 4] : ["$jeep_liquid", 6]))
      place(him, lm[0] + ((x1 - lm[0]) * k), lm[1] + ((y1 - lm[1]) * k) - h)
      if (n = (k * 3).to_i) > bounce && k < 1                          # (cada bote, en la nieve)
        bounce = n; pbSEPlay("Rock Smash", 70); $game_screen.start_shake(3, 14, 6); 3.times { @smoke << [x1 - (2 * (1 - k)), y1 - 0.8, 0.8, 1.4, :snow] }
      end
    end
    [me, him].each { |e| rolling(e, false) }
    pbSEPlay("Explosion", 85); pbSEPlay("PRSFX- Earthquake", 70); $game_screen.start_shake(7, 22, 18); MGRumble.pulse(700)
    6.times { @smoke << [ends[1][0] + ((rand - 0.5) * 3), ends[1][1] - 1.0 - rand, 0.9, 1.6, :snow] }   # (la nieve que levanta)
    engine(false)
    run.(0.5) { |_| }
    get_off(me, snake, mate, partner)                                  # (saltan del jeep, como en los controles)
    $game_switches[SW_CRASHED] = true; $game_map.refresh
    fx_off
  end
end

# las partidas guardadas tras la huida antes de arreglarlo: Snake se quedaba atravesandolo todo (al cargar no hay escena en marcha)
module Game
  class << self
    alias __mg_escape_load load unless method_defined?(:__mg_escape_load) || private_method_defined?(:__mg_escape_load)
    def load(save_data)
      __mg_escape_load(save_data)
      $game_player.through = false
    end
  end
end

# al bajar por el sendero de la salida, tras la llamada de Naomi, Snake recuerda sus palabras (MGS1, el epilogo del guion en castellano,
# resumido): encima de Snake, en letra pequena y sin parar (MGPop, como lo que dice el acompanante en la huida), cada frase al llegar a su
# fila (la primera, nada mas colgar: Snake dice para si que sus palabras le resuenan) y al acabar la anterior, en trozos cortos; si se llega antes a la llanura, sigue mientras van al trineo y suben, y el fundido a blanco
# espera a que acabe (done?, tools/escape.rb)
module MGNaomiMemory
  MAP, SW_FOXDIE, SW_CLEARED = 133, 266, 264
  LINES = [[11, ["Toda persona nace con el destino escrito", "en su propio código genético...", "Pero la vida no es tan solo eso."]],
           [15, ["Quería saber quién era y de dónde venía.", "Pensé que mi ADN me lo diría...", "Pero me equivoqué."]],
           [18, ["Lo máximo que podemos decir del ADN", "es que gobierna el potencial de una persona...", "el posible destino."]],
           [21, ["Los humanos pueden elegir", "el tipo de vida que desean vivir."]],
           [24, ["Snake, no importa si estás o no", "en el programa FoxDie.", "Lo importante es que elijas tu propia vida...", "y luego, vivas."]],
           [27, ["Yo también voy a elegir vivir.", "Hasta hoy buscaba una razón para vivir.", "Ahora voy a limitarme a vivir."]],
           [30, ["Los genes existen para transmitir", "nuestros sueños al futuro, a través de los hijos.", "Vivir es vincularse al futuro."]],
           [33, ["Amarse entre sí... enseñarse entre sí.", "Es la única manera de cambiar el mundo.", "Por fin lo descubrí... Gracias, Snake."]]]
  SIZE = 21                                                            # (letra pequena, como lo que se dice para si)
  module_function

  def secs(t) = 1.6 + (t.length * 0.06)                                # (lo que tarda en leerse)
  def update
    return @k = nil if $game_map&.map_id != MAP || !$game_switches[SW_FOXDIE] || $game_switches[SW_CLEARED]
    @k ||= LINES.count { |row, _| row < $game_player.y }               # (al cargar a medio sendero: lo de antes, ya recordado)
    @queue ||= []
    return if (@until || 0) > System.uptime
    (t = @queue.shift; @until = System.uptime + secs(t); return MGPop.say($game_player, t, secs: secs(t), size: SIZE)) if @queue.any?
    return if @k >= LINES.size || $game_player.y < LINES[@k][0]
    @queue = LINES[@k][1].map { |t| _INTL(t) }; @k += 1                 # (sin su nombre: lo anuncia Snake al colgar, tools/escape.rb)
  end
  def done? = !!@k && @k >= LINES.size && @queue&.empty? && (@until || 0) <= System.uptime
end

class Scene_Map                                                        # (tambien en las esperas de las escenas: sigue con Snake ya en el trineo)
  alias __mg_naomi_update_spritesets updateSpritesets unless method_defined?(:__mg_naomi_update_spritesets) || private_method_defined?(:__mg_naomi_update_spritesets)
  def updateSpritesets(*args)
    __mg_naomi_update_spritesets(*args)
    MGNaomiMemory.update
  end
end

module MGCredits
  module_function

  # over: lo que sigue moviendose detras (el trineo bajando por la ladera, MGSled.update): los creditos, encima del mapa (sin el fondo negro),
  # en negrita, blancos y con contorno (como los rotulos de accion.rb y golpes.rb) para que se lean sobre la nieve
  def play(meryl_ending, over: nil)
    pbBGMPlay("The Best is Yet to Come")                               # (la del final de MGS1, en los dos finales)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_999
    bg = Sprite.new(vp); bg.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    bg.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.new(8, 12, 18)) if !over

    txt = Sprite.new(vp)
    # (sin rayas ni comillas « »: la fuente no las tiene; "# " delante, el titulo de una seccion; las fuentes, CREDITOS.md y los de Essentials y sus plugins)
    lines = [
      "POKÉMON METAL GEAR", "",
      meryl_ending ? "Final A: Meryl Silverburgh" : "Final B: Hal \"Otacon\" Emmerich (Philanthropy)", "",
      "# Un fangame de", "Alberto Oishii", "Diseño, mapas, sistemas y guion en español", "",
      "# Basado en", "Metal Gear Solid (Konami, 1998)", "creado por Hideo Kojima", "",
      "Pokémon (Nintendo, Game Freak,", "Creatures y The Pokémon Company)", "creado por Satoshi Tajiri", "",
      "# Diseño de personajes", "Metal Gear: Yoji Shinkawa", "Pokémon: Ken Sugimori y Game Freak", "",
      "# Música", "Metal Gear Solid: Kazuki Muraoka,", "Norihiko Hibino y Rika Muranaka", "\"The Best is Yet to Come\": Aoife Ní Fhearraigh",
      "Pokémon: Junichi Masuda y Go Ichinose", "Versiones MIDI de fans: Jay Payne, KM,", "William Ascenzo, Ian Bennett y James Young", "",
      "# Reparto principal", "Solid Snake · Liquid Snake", "Meryl Silverburgh · Roy Campbell", "Hal \"Otacon\" Emmerich · Naomi Hunter",
      "Mei Ling · Nastasha Romanenko", "Revolver Ocelot · Gray Fox", "Psycho Mantis · Sniper Wolf · Vulcan Raven", "",
      "# Motor", "Pokémon Essentials v21.1", "Poccil (Peter O.) y Maruno,", "inspirado en el trabajo de Flameguru,", "y todos sus colaboradores",
      "mkxp-z: Roza, sobre mkxp de Ancurio", "RPG Maker XP: Enterbrain", "",
      "# Plugins", "Deluxe Battle Kit, Modular UI Scenes,", "Enhanced Pokémon UI: Lucidious89", "Animated Pokémon System: Lucidious89,",
      "Golisopod User y Luka S.J.", "Pokédex Data Page: Lucidious89,", "Skyflyer y DPertierra", "Generation 9 Pack: Caruban y Eevee Expo",
      "Gigantamax Megas Pack: Hazy Crazy", "[SV] Summary Screen: Shashu-Greninja,", "GameUIDatabase y Lucidious89", "Dynamic Darkness: Caruban",
      "Visible Overworld Wild Encounters:", "derFischae y TrankerGolD", "Incubator: Kyu, Clara, Turner y Bergium",
      "Following Pokémon EX: Golisopod User y Thundaga", "Better Bitmaps: Marin", "v21.1 Hotfixes: Maruno", "",
      "# Gráficos", "Kit Essentials-BW: Eronan y KleinStudio", "Gen 5 interior tileset: Akizakura16,", "Shiney570 y UltimoSpriter",
      "Pokémon Añil: Eric Lostie, Skyflyer y DPertierra", "Cuevas de Blanco/Negro: DegelAlex", "Animaciones de combate: Pokémon Essentials BES",
      "(PokeLiberty, Pira y Clara), Pokémon Reborn Team", "y los Gen 8 y Gen 9 Animation Projects", "Sprites de los Pokémon: MissingLukey, help-14,",
      "Smogon y la comunidad de Eevee Expo", "",
      "# Textos en español", "PokéAPI · La Base de Sky · WikiDex", "",
      "# Sonido", "Efectos de Metal Gear Solid (PS1)", "Pokemon Emerald Soundfont: Machopoliveira24", "",
      "# Mapas de referencia", "VGCartography", "",
      "# Imágenes reales", "Gobierno de EE. UU., dominio público", "(Wikimedia Commons)", "",
      "# Menciones especiales, por la inspiración", "Tenchi Fater Wear · Mimikyu86", "Folagor03 · Eric Lostie", "Oscar Brock", "",
      "\"Los humanos pueden elegir el tipo de vida", "que desean vivir. Vive, Snake.\"", "",
      "Pokémon es propiedad de Nintendo, Game Freak,", "Creatures y The Pokémon Company.", "Metal Gear es propiedad de Konami.",
      "Fangame sin ánimo de lucro.", "¡Apoya los juegos oficiales!", "",
      "¡Gracias por jugar a Pokémon Metal Gear!", "El posjuego ya está desbloqueado."
    ]
    lh = 30; h = [(lines.size * lh) + 80, Graphics.height + 120].max
    bmp = Bitmap.new(Graphics.width, h)
    pbSetSystemFont(bmp); bmp.font.bold = true
    lines.each_with_index do |line, i|
      head = line.start_with?("# "); t = _INTL(head ? line[2..] : line)
      bmp.font.size = i == 0 ? 32 : (head ? 26 : 24)
      bmp.font.size -= 1 while bmp.font.size > 16 && bmp.text_size(t).width > Graphics.width - 24   # (las largas, mas pequenas: caben)
      base = head ? Color.new(170, 235, 200) : Color.new(245, 245, 245)  # (los titulos, en el verde claro del codec)
      pbDrawTextPositions(bmp, [[t, Graphics.width / 2, 40 + (i * lh), :center, base, Color.new(30, 30, 36), :outline]])
    end
    txt.bitmap = bmp
    txt.y = Graphics.height

    total_h = h + Graphics.height
    t0 = System.uptime
    dur = total_h / (over ? 23.0 : 60.0)                                # (a velocidad fija, px por segundo: con el trineo detras, despacio)
    last = t0
    loop do
      Graphics.update; Input.update
      (now = System.uptime; pbUpdateSceneMap; over.call(now - last); last = now) if over   # (lo de detras despues del mapa: su camara manda)
      el = System.uptime - t0
      break if el >= dur || Input.trigger?(Input::USE) || Input.trigger?(Input::BACK)
      txt.y = (Graphics.height - (total_h * (el / dur))).round
    end
    MGFade.fade_out(white: false, secs: 0.4)
    MGSled.clear if over                                               # (el trineo, ya en negro)
    pbBGMFade(1.0)
    ocelot_call(vp)
    $game_switches[MGEscape::SW_CLEARED] = true; MGRexReplay.finish   # (y, si se repetia el final, de vuelta al posjuego: rex.rb)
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
