#===============================================================================
# Pokemon Metal Gear: el rapel por la fachada de la Torre A (MGS1, cap. 19; mapa 104, tools/torreA_events.rb). Boton A: mantenerlo coge impulso y, al soltarlo, salta;
# cuanto mas impulso, mas baja (un toque, poco a poco); en el aire, a los lados salta de lado; pegado al muro, a los lados
# avanza despacio. El Hind barre el muro con rafagas que vienen del lado contrario al de Snake y los chorros de vapor (en horizontal, de un lado del muro hacia el
# otro) queman (pueden acabar con el: GAME OVER y vuelve
# a empezar arriba). Saltando se pasa por encima de ambos, sin que hagan dano; con el boton del menu se abre el codec; las raciones del muro se cogen al pasar y curan al momento; vuelven a estar si hay que empezar de nuevo. Todo en sus propios sprites, sobre el mapa: Snake no pisa el muro. Al llegar abajo salta al balcon,
# de espaldas, y sigue andando.
#===============================================================================
# Los impactos de una rafaga del Hind, en px del mapa: el chispazo y el agujero que deja, que se va borrando (el rapel y el salto del tejado)
module MGBullets
  LIFE = 0.5
  module_function

  def bitmap                                                       # (el chispazo y, al lado, el agujero)
    @bitmap ||= begin
      b = Bitmap.new(48, 24); o = Color.new(255, 150, 50)
      b.fill_rect(10, 0, 4, 24, o); b.fill_rect(0, 10, 24, 4, o); b.fill_rect(6, 6, 12, 12, o)
      b.fill_rect(8, 8, 8, 8, Color.new(255, 228, 140)); b.fill_rect(10, 10, 4, 4, Color.new(255, 255, 240))
      b.fill_rect(32, 8, 8, 8, Color.new(52, 58, 68)); b.fill_rect(32, 16, 8, 2, Color.new(170, 178, 190)); b
    end
  end

  def hit(x, y)
    s = Sprite.new(Spriteset_Map.viewport); s.bitmap = bitmap; s.src_rect.set(0, 0, 24, 24); s.ox = s.oy = 12; s.z = 625; pbDayNightTint(s)
    (@shots ||= []) << [s, System.uptime, x, y]
  end

  def update
    @shots&.reject! do |s, t0, x, y|
      age = System.uptime - t0
      s.x, s.y = MGRoof.screen(x, y); s.src_rect.x = age < 0.09 ? 0 : 24
      s.opacity = 255 * (1 - (age / LIFE))
      next false if age < LIFE
      s.dispose; true
    end
  end

  def clear = (@shots&.each { |s, *| s.dispose }; @shots = nil)
end

module MGRappel
  T = 32
  MAP, EVENT, SW_DONE = 104, 1, 220                                # (el evento del rapel: torreA_events.rb; hecho: Liquid, visto en la ficha)
  MUSIC = "Duel"                                                   # (la de los minijuegos de los jefes, desde que salta del tejado)
  CHARGE = 0.7                                                     # lo que tarda en coger todo el impulso (s)
  JUMP, DROP = [0.32, 0.8], [20, 120]                              # lo que dura un salto (s) y lo que baja (px): de un toque y con todo el impulso
  SIDE, OUT = [36, 96], [0.55, 1.0]                                # lo que se va de lado (px) y lo que se separa del muro, igual
  CREEP = 34                                                       # andar pegado al muro (px/s)
  ROPE_DX = 6                                                      # la cuerda, a la izquierda de Snake (px)
  RATION, RATION_ITEM = 0.3, :SUPERPOTION                          # lo que cura una racion del muro (de la vida de cada Pokemon) y su icono
  ON_BEAM = 11                                                     # (su centro, sobre la fila de la viga: asi el icono se apoya en ella)
  X_MIN, X_MAX = 3 * T, 19 * T                                     # hasta donde llega (las columnas)
  VIEW_W = 22                                                      # lo que se ve del mapa en el rapel: la fachada de la A con sus columnas (casillas)
  GUN_GAP, GUN_HIT = 12.0, 0.25                                    # el Hind: cada cuanto dispara y lo que quita
  SHOT_SPEED, SHOT_STEP = 280.0, 26                                # la rafaga: a que velocidad cruza el muro (px/s) y cada cuantos px cae un disparo
  PASSES, PASS_SECS = [0.3, 0.65], 2.6                             # por donde del descenso pasa el Hind y lo que tarda en cruzar
  HIND_F, HIND_Y, HIND_SWING, HIND_TILT = 448, 395, 480, 7         # (hind.png, de espaldas: su fotograma; donde queda el rotor; hasta donde va; grados)
  STEAM_EVERY, STEAM_ON, STEAM_HIT = 3.0, 1.4, 0.2                 # el vapor: cada cuanto, cuanto dura y lo que quita
  OVER = 0.3                                                       # (separado del muro mas que esto, pasa por encima del vapor)
  STEAM_LEN, STEAM_SPEED = 300, 700.0                              # hasta donde llega desde la boca (px) y a que velocidad
  STEAM_H, STEAM_FRAMES = 36, 4                                    # (tools/vapor_rapel.py)
  ROPE = Color.new(150, 140, 96)
  module_function

  def now = System.uptime
  def landed? = @landed
  def active? = @running
  # guardado a media bajada (Mei Ling), se carga como tras un GAME OVER: el evento del rapel vuelve a empezar, arriba
  def on_load = ($game_system.map_interpreter.clear if $game_map.map_id == MAP && !$game_self_switches[[MAP, EVENT, "A"]])
  def screen(x, y) = MGRoof.screen(x, y)
  def screen_x = @sx                                               # (donde se ve Snake: el jugador se queda arriba; para MGPop)
  def screen_y = @sy

  def sprites
    vp = Spriteset_Map.viewport
    @rope = Sprite.new(vp); @rope.bitmap = Bitmap.new(2, 1); @rope.bitmap.fill_rect(0, 0, 2, 1, ROPE); @rope.z = 600
    @shadow = Sprite.new(vp); @shadow.color = Color.new(10, 14, 24, 255); @shadow.opacity = 90; @shadow.z = 590
    @snake = Sprite.new(vp); @snake.z = 610
    [@shadow, @snake].each { |s| s.bitmap = RPG::Cache.picture("snake_rapel"); s.ox = 32; s.oy = 64; s.src_rect.set(0, 0, 64, 64); pbDayNightTint(s) }
    @bars = MGBars.new
    @hind = Sprite.new(vp); @hind.bitmap = RPG::Cache.load_bitmap("", "Graphics/Characters/hind"); @hind.src_rect.set(0, 3 * HIND_F, HIND_F, HIND_F)
    @hind.ox = @hind.oy = HIND_F / 2; @hind.z = 630; @hind.visible = false; pbDayNightTint(@hind)
  end

  def dispose = (([@rope, @shadow, @snake, @hind] + @items.map(&:last) + @vents.map { |v| v[:spr] }).each(&:dispose); MGBullets.clear; @bars.hide; MGHint.show(nil))

  def draw(out)
    $game_map.display_x, $game_map.display_y = MGCam.target(@x / T.to_f - 0.5, @y / T.to_f - 1).map(&:round)
    $game_map.display_x = [$game_map.display_x, ((VIEW_W * T) - Graphics.width) * Game_Map::X_SUBPIXELS].min   # (a la derecha, la Torre B: no se ve)
    pose = @jump ? (out < 0.45 ? 1 : 2) : 0
    z = 1 + (0.14 * out); @out = out; @snake.z = out > OVER ? 620 : 610              # (el vapor, entre medias: z 615)
    sx, sy = screen(@x, @y); @sx = sx; @sy = sy
    @snake.src_rect.x = @shadow.src_rect.x = pose * 64
    @snake.x = sx; @snake.y = sy; @snake.zoom_x = z; @snake.zoom_y = z * (1 - (0.14 * (@charge || 0)))   # (cogiendo impulso, se encoge contra el muro)
    @shadow.x = sx + 3 + (out * 12); @shadow.y = sy + 3 + (out * 22)
    ax, ay = screen(*@anchor); hx, hy = sx - ROPE_DX, sy - 56
    @rope.x = ax; @rope.y = ay; @rope.zoom_y = Math.hypot(hx - ax, hy - ay); @rope.angle = Math.atan2(hx - ax, hy - ay) * 180 / Math::PI
    @items.each { |x, y, spr| spr.x, spr.y = screen(x, y) }
  end

  def by(range, k) = range[0] + ((range[1] - range[0]) * k)

  def move(dt)
    if @jump
      j = @jump; j[:t] += dt / j[:secs]; k = [j[:t], 1].min
      j[:side] = -1 if j[:side] == 0 && Input.press?(Input::LEFT)                    # (en el aire, se va de lado)
      j[:side] = 1 if j[:side] == 0 && Input.press?(Input::RIGHT)
      @y = j[:y] + (j[:drop] * k); @x = (j[:x] + (j[:side] * j[:reach] * k)).clamp(X_MIN, X_MAX)
      return Math.sin(k * Math::PI) * j[:out] if k < 1
      pbSEPlay("Player bump", 50, 120)
      @jump = nil
      return 0
    end
    if @charge                                                                       # A pulsado: coge impulso; al soltarlo, salta segun lo que haya cogido
      return (@charge = [@charge + (dt / CHARGE), 1].min; 0) if Input.press?(Input::USE)
      c = @charge; @charge = nil
      @jump = { t: 0.0, x: @x, y: @y, secs: by(JUMP, c), drop: by(DROP, c), reach: by(SIDE, c), out: by(OUT, c), side: 0 }
      return 0
    end
    @x = (@x + ((Input.press?(Input::RIGHT) ? 1 : Input.press?(Input::LEFT) ? -1 : 0) * CREEP * dt)).clamp(X_MIN, X_MAX)
    @charge = 0.0 if Input.trigger?(Input::USE)
    0
  end

  def hurt(frac)
    pbMGHurtParty(frac, true)
    @dead = $player.able_pokemon_count == 0
  end

  # la rafaga: los disparos cruzan el muro de lado a lado a la altura de Snake (o adonde va a caer, si esta en el aire), viniendo del lado contrario al suyo,
  # asi que se ven llegar y hay tiempo de saltar (MGS1)
  def gun
    if !@burst
      return if now < @next_shot
      j = @jump; dir = @x < (X_MIN + X_MAX) / 2 ? -1 : 1
      @burst = { x: dir < 0 ? X_MAX : X_MIN, y: (j ? j[:y] + j[:drop] : @y) - 26, dir: dir, next: now, hit: false, n: 0 }
    end
    b = @burst
    while now >= b[:next] && b[:x].between?(X_MIN, X_MAX)
      MGBullets.hit(b[:x], b[:y] + rand(-5..5))
      pbSEPlay("Anim/PRSFX- Bullet Seed", 55, 130) if (b[:n] += 1).odd?
      (hurt(GUN_HIT); b[:hit] = true) if !b[:hit] && @out <= OVER && (b[:x] - @x).abs < 22 && (b[:y] - (@y - 26)).abs < 32
      b[:x] += b[:dir] * SHOT_STEP; b[:next] += SHOT_STEP / SHOT_SPEED
    end
    (@burst = nil; @next_shot = now + GUN_GAP) if !b[:x].between?(X_MIN, X_MAX)
  end

  # el Hind, a la altura de Snake por fuera de la torre: asoma por abajo, del morro al principio de las alas, y cruza de un lado a otro, inclinandose hacia donde va; un par de veces en el
  # descenso, por el mismo lado que su rafaga
  def hind_pass
    if !@pass && @passes[0] && @y >= @passes[0]
      @passes.shift; @pass = { t: now, dir: @x < (X_MIN + X_MAX) / 2 ? -1 : 1 }; @next_shot = [@next_shot, now + 0.5].min
    end
    return @hind.visible = false if !@pass
    k = (now - @pass[:t]) / PASS_SECS
    return (@pass = nil; @hind.visible = false) if k >= 1
    w = Graphics.width; d = @pass[:dir]
    @hind.visible = true; @hind.src_rect.x = ((now * 16).to_i % 4) * HIND_F
    @hind.x = (w / 2) + (d * ((2 * HIND_SWING * k) - HIND_SWING)); @hind.y = HIND_Y + (Math.sin(now * 3) * 3).round
    @hind.angle = -d * HIND_TILT * Math.sin(k * Math::PI)
  end

  def menu                                                                            # (el boton del menu: el codec, los objetos...; el tiempo se para)
    t0 = now
    $scene.call_menu
    d = now - t0; @next_shot += d; @burst[:next] += d if @burst; @pass[:t] += d if @pass
  end

  def steam                                                                          # (el chorro: sale de la boca, llega hasta el final y se corta)
    @vents.each_with_index do |v, i|
      s = v[:spr]; t = (now + (i * 1.1)) % STEAM_EVERY
      s.visible = t < STEAM_ON
      next v[:hit] = v[:loud] = nil if !s.visible
      reach = [t * STEAM_SPEED, STEAM_LEN].min; x, y = screen(v[:x], v[:y]); near = (v[:y] - @y).abs < 280
      v[:loud] ||= (pbSEPlay("Anim/PRSFX- Steam Eruption1", 40) if near; true)
      s.src_rect.set(0, ((now * 12).to_i % STEAM_FRAMES) * STEAM_H, reach, STEAM_H); s.x = v[:dir] > 0 ? x : x - reach; s.y = y
      s.opacity = 255 * [(STEAM_ON - t) / 0.15, 1].min
      next if v[:hit] || @out > OVER || (v[:y] - (@y - 26)).abs > 26 || !(0..reach).cover?((@x - v[:x]) * v[:dir])
      hurt(STEAM_HIT); v[:hit] = true; pbSEPlay("Anim/PRSFX- Scald1", 50)
    end
  end

  def items                                                                          # (las raciones del muro curan al momento: no van a la mochila)
    @items.reject! do |x, y, spr|
      next false if (x - @x).abs > 26 || (y - (@y - 26)).abs > 34
      eat_ration(self); spr.dispose
      true
    end
  end

  # una racion de las que curan al momento (no van a la mochila): las del muro y las que salen de debajo de los contenedores que tira
  # Raven (raven.rb). ch: quien la coge (su nombre sale encima: MGPop)
  def eat_ration(ch)
    $player.party.each { |pk| pk.hp = [pk.hp + (pk.totalhp * RATION).floor, pk.totalhp].min if !pk.fainted? }
    pbSEPlay("MGS item used"); MGPop.say(ch, GameData::Item.get(RATION_ITEM).name)
  end
  def ration_bitmap = RPG::Cache.load_bitmap("", GameData::Item.icon_filename(RATION_ITEM))

  # lo deja colgado en (cx, cy), quieto, con la cuerda a la vista (la llamada de Campbell); rations: [[x, y]...]
  def hang(cx, cy, foot, vents, rations)
    $game_player.transparent = true
    @x = (cx * T) + 16.0; @y = (cy + 1) * T.to_f; @anchor = [@x.to_i - ROPE_DX, 2 * T]; @foot = foot
    @landed = @dead = false; @jump = @charge = @burst = @pass = nil; @out = 0
    @passes = PASSES.map { |k| @y + ((((foot + 2) * T) - @y) * k) }
    sprites
    @vents = vents.map do |x, y, dir|
      s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture("vapor"); s.oy = STEAM_H / 2; s.z = 615; s.mirror = dir < 0; s.visible = false; pbDayNightTint(s)
      { x: x, y: y, dir: dir, spr: s }
    end
    @items = rations.map do |x, y|
      s = Sprite.new(Spriteset_Map.viewport); s.bitmap = ration_bitmap; s.ox = s.oy = 24; s.z = 580; pbDayNightTint(s)
      [(x * T) + 16, (y * T) - ON_BEAM, s]
    end
    draw(0)
    pbBGSPlay(MGRoof::ROTOR, 70)
    pbBGMPlay(MUSIC) if $game_system.playing_bgm&.name != MUSIC          # (tras un GAME OVER o al cargar)
  end

  # desde donde cuelga hasta el pie del muro
  def run
    p = $game_player; foot = @foot; stop_y = foot * T.to_f; @next_shot = now + 2.2
    MGHint.show(["boton_a", _INTL("Impulsarse")])
    last = now; @running = true
    until @y >= stop_y || @dead
      menu if Input.trigger?(Input::ACTION)
      dt = [now - last, 0.05].min; last = now
      out = move(dt); items
      draw(out); gun; steam; hind_pass; MGBullets.update; @bars.show([[_INTL("VIDA"), MGBars.party_life]])
      MGRoof.step
    end
    @running = false
    dispose
    return pbStartOver(true) if @dead
    @landed = true
    p.moveto((@x / T).to_i, foot - 1); p.turn_up; p.transparent = false; p.center(p.x, p.y)   # (se suelta y salta al balcon, de espaldas: mirando al muro)
    p.through = true; p.instance_variable_set(:@direction_fix, true); pbSEPlay("Player jump"); p.jump(0, 2)
    MGRoof.step while p.jumping?
    p.through = false; p.instance_variable_set(:@direction_fix, false); pbSEPlay("Player bump", 70)
    $game_switches[SW_DONE] = true
    $PokemonGlobal.mg_entrance = [$game_map.map_id, p.x, p.y, 2]                     # (si cae despues, vuelve al balcon, no a lo alto del muro)
    $game_map.play_bgs; pbBGMFade(1.0)
  end
end
