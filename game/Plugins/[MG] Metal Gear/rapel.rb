#===============================================================================
# Pokemon Metal Gear: el rapel por la fachada de la Torre A (MGS1, cap. 19; mapa 104, tools/torreA_events.rb). Boton A: mantenerlo coge impulso y, al soltarlo, salta;
# cuanto mas impulso, mas baja (un toque, poco a poco); en el aire, a los lados salta de lado; pegado al muro, a los lados
# avanza despacio. El Hind dispara a donde estaba un momento antes y los chorros de vapor (en horizontal, de un lado del muro hacia el otro) queman (pueden acabar con el: GAME OVER y vuelve
# a empezar arriba). Saltando se pasa por encima del vapor, sin que queme; las raciones del muro se cogen al pasar y curan al momento (si no hace falta, a la mochila). Todo en sus propios sprites, sobre el mapa: Snake no pisa el muro. Llega al balcon
# y sigue andando.
#===============================================================================
module MGRappel
  T = 32
  CHARGE = 0.7                                                     # lo que tarda en coger todo el impulso (s)
  JUMP, DROP = [0.32, 0.8], [20, 120]                              # lo que dura un salto (s) y lo que baja (px): de un toque y con todo el impulso
  SIDE, OUT = [36, 96], [0.55, 1.0]                                # lo que se va de lado (px) y lo que se separa del muro, igual
  CREEP = 34                                                       # andar pegado al muro (px/s)
  ROPE_DX = 6                                                      # la cuerda, a la izquierda de Snake (px)
  RATION = 0.3                                                     # lo que cura una racion del muro (de la vida de cada Pokemon)
  ON_BEAM = 11                                                     # (su centro, sobre la fila de la viga: asi el icono se apoya en ella)
  X_MIN, X_MAX = 3 * T, 19 * T                                     # hasta donde llega (las columnas)
  GUN_GAP, GUN_LOCK, GUN_HIT = 1.5, 0.6, 0.25                      # el Hind: cada cuanto, lo que tarda en llegar y lo que quita
  STEAM_EVERY, STEAM_ON, STEAM_HIT = 3.0, 1.4, 0.2                 # el vapor: cada cuanto, cuanto dura y lo que quita
  OVER = 0.3                                                       # (separado del muro mas que esto, pasa por encima del vapor)
  STEAM_LEN, STEAM_SPEED = 300, 700.0                              # hasta donde llega desde la boca (px) y a que velocidad
  STEAM_H, STEAM_FRAMES = 36, 4                                    # (tools/vapor_rapel.py)
  ROPE = Color.new(150, 140, 96)
  module_function

  def now = System.uptime
  def landed? = @landed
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
  end

  def dispose = (([@rope, @shadow, @snake] + @items.map(&:last) + @vents.map { |v| v[:spr] }).each(&:dispose); @bars.hide; MGHint.show(nil))

  def draw(out)
    $game_map.display_x, $game_map.display_y = MGCam.target(@x / T.to_f - 0.5, @y / T.to_f - 1).map(&:round)
    pose = @jump ? (out < 0.45 ? 1 : 2) : 0
    z = 1 + (0.14 * out); @out = out; @snake.z = out > OVER ? 620 : 610              # (el vapor, entre medias: z 615)
    sx, sy = screen(@x, @y); @sx = sx; @sy = sy
    @snake.src_rect.x = @shadow.src_rect.x = pose * 64
    @snake.x = sx; @snake.y = sy; @snake.zoom_x = z; @snake.zoom_y = z * (1 - (0.14 * (@charge || 0)))   # (cogiendo impulso, se encoge contra el muro)
    @shadow.x = sx + 3 + (out * 12); @shadow.y = sy + 3 + (out * 22)
    ax, ay = screen(*@anchor); hx, hy = sx - ROPE_DX, sy - 56
    @rope.x = ax; @rope.y = ay; @rope.zoom_y = Math.hypot(hx - ax, hy - ay); @rope.angle = Math.atan2(hx - ax, hy - ay) * 180 / Math::PI
    @items.each { |_, x, y, _, _, spr| spr.x, spr.y = screen(x, y) }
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

  def gun
    if !@lock
      return if now < @next_shot
      j = @jump                                                                      # (apunta adonde va a caer, si esta en el aire)
      @lock = { at: now + GUN_LOCK, x: j ? j[:x] + (j[:side] * j[:reach]) : @x, y: j ? j[:y] + j[:drop] : @y, n: 0, hit: false }
    end
    return if now < @lock[:at]
    l = @lock; ix = l[:x] + ((l[:n] - 3) * 18); iy = l[:y] - 26 + rand(-6..6)
    pbSEPlay("Anim/PRSFX- Bullet Seed", 55, 130) if l[:n] % 2 == 0
    MGPuffs.add(ix, iy, rise: 8, life: 0.45, zoom: [1.0, 2.0], color: Color.new(150, 156, 164, 200))
    (hurt(GUN_HIT); l[:hit] = true) if !l[:hit] && (ix - @x).abs < 22 && (iy - (@y - 26)).abs < 32
    l[:n] += 1; l[:at] = now + 0.05
    (@lock = nil; @next_shot = now + GUN_GAP) if l[:n] > 6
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

  def items
    @items.reject! do |id, x, y, it, n, spr|
      next false if (x - @x).abs > 26 || (y - (@y - 26)).abs > 34
      hurt_ones = $player.party.select { |pk| !pk.fainted? && pk.hp < pk.totalhp }
      hurt_ones.each { |pk| pk.hp = [pk.hp + (pk.totalhp * RATION * n).floor, pk.totalhp].min }
      $bag.add(it, n) if hurt_ones.empty?
      pbSEPlay("MGS item used"); MGPop.say(self, GameData::Item.get(it).name)
      $game_self_switches[[$game_map.map_id, id, "A"]] = true
      spr.dispose
      true
    end
  end

  # lo deja colgado en (cx, cy), quieto, con la cuerda a la vista (la llamada de Campbell); items: [[evento, x, y, objeto, cantidad]...]
  def hang(cx, cy, foot, vents, things)
    $game_player.transparent = true
    @x = (cx * T) + 16.0; @y = (cy + 1) * T.to_f; @anchor = [@x.to_i - ROPE_DX, 2 * T]; @foot = foot
    @landed = @dead = false; @jump = @charge = @lock = nil
    sprites
    @vents = vents.map do |x, y, dir|
      s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture("vapor"); s.oy = STEAM_H / 2; s.z = 615; s.mirror = dir < 0; s.visible = false; pbDayNightTint(s)
      { x: x, y: y, dir: dir, spr: s }
    end
    @items = things.reject { |id, *| $game_self_switches[[$game_map.map_id, id, "A"]] }.map do |id, x, y, it, n|   # (los que aun estan: su icono, en el muro)
      s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.load_bitmap("", GameData::Item.icon_filename(it)); s.ox = s.oy = 24; s.z = 580; pbDayNightTint(s)
      [id, (x * T) + 16, (y * T) - ON_BEAM, it, n, s]
    end
    draw(0)
    pbBGSPlay(MGRoof::ROTOR, 70)
  end

  # desde donde cuelga hasta el pie del muro
  def run
    p = $game_player; foot = @foot; stop_y = (foot + 2) * T.to_f; @next_shot = now + 2.2
    MGHint.show(["boton_a", _INTL("Impulsarse")])
    last = now
    until @y >= stop_y || @dead
      dt = [now - last, 0.05].min; last = now
      out = move(dt); gun; items
      draw(out); steam; @bars.show([[_INTL("VIDA"), MGBars.party_life]])
      MGRoof.step
    end
    dispose
    return pbStartOver(true) if @dead
    @landed = true
    p.moveto((@x / T).to_i, foot + 1); p.turn_down; p.transparent = false; p.center(p.x, p.y)
    pbSEPlay("MGS item equip")
    $game_map.play_bgs
  end
end
