#===============================================================================
# Pokemon Metal Gear: el rapel por la fachada de la Torre A (MGS1, cap. 19; mapa 104, tools/torreA_events.rb). Boton A: se separa del muro; en el
# aire, abajo desciende (los saltos se alargan segun coge el ritmo, como en MGS1) y a los lados salta de lado; pegado al muro, a los lados
# avanza despacio. El Hind dispara a donde estaba un momento antes y las salidas de vapor queman (pueden acabar con el: GAME OVER y vuelve
# a empezar arriba); los objetos del muro se cogen al pasar. Todo en sus propios sprites, sobre el mapa: Snake no pisa el muro. Llega al balcon
# y sigue andando.
#===============================================================================
module MGRappel
  T = 32
  JUMP = 0.7                                                       # lo que dura un salto (s)
  DROP = [34, 112]                                                 # lo que baja: el primer salto y con todo el ritmo (px)
  RHYTHM = 8                                                       # px mas por salto seguido
  SIDE, CREEP = 72, 34                                             # salto de lado (px) y andar pegado al muro (px/s)
  X_MIN, X_MAX = 3 * T, 19 * T                                     # hasta donde llega (las columnas)
  GUN_GAP, GUN_LOCK, GUN_HIT = 1.7, 0.6, 0.15                      # el Hind: cada cuanto, lo que tarda en llegar y lo que quita
  STEAM_EVERY, STEAM_ON, STEAM_HIT = 3.0, 1.2, 0.1                 # el vapor: cada cuanto, cuanto dura y lo que quita
  ROPE = Color.new(150, 140, 96)
  module_function

  def now = System.uptime
  def landed? = @landed
  def screen(x, y) = MGRoof.screen(x, y)

  def sprites
    vp = Spriteset_Map.viewport
    @rope = Sprite.new(vp); @rope.bitmap = Bitmap.new(2, 1); @rope.bitmap.fill_rect(0, 0, 2, 1, ROPE); @rope.z = 600
    @shadow = Sprite.new(vp); @shadow.color = Color.new(10, 14, 24, 255); @shadow.opacity = 90; @shadow.z = 590
    @snake = Sprite.new(vp); @snake.z = 610
    [@shadow, @snake].each { |s| s.bitmap = RPG::Cache.picture("snake_rapel"); s.ox = 32; s.oy = 64; s.src_rect.set(0, 0, 64, 64); pbDayNightTint(s) }
    @bars = MGBars.new
  end

  def dispose = ([@rope, @shadow, @snake].each(&:dispose); @bars.hide; MGHint.show(nil))

  def draw(out)
    $game_map.display_x, $game_map.display_y = MGCam.target(@x / T.to_f - 0.5, @y / T.to_f - 1).map(&:round)
    pose = @jump ? (out < 0.45 ? 1 : 2) : 0
    z = 1 + (0.14 * out)
    sx, sy = screen(@x, @y)
    @snake.src_rect.x = @shadow.src_rect.x = pose * 64
    @snake.x = sx; @snake.y = sy; @snake.zoom_x = @snake.zoom_y = z
    @shadow.x = sx + 3 + (out * 12); @shadow.y = sy + 3 + (out * 22)
    ax, ay = screen(*@anchor); hx, hy = sx, sy - 56
    @rope.x = ax; @rope.y = ay; @rope.zoom_y = Math.hypot(hx - ax, hy - ay); @rope.angle = Math.atan2(hx - ax, hy - ay) * 180 / Math::PI
  end

  def move(dt)
    if @jump
      j = @jump; j[:t] += dt / JUMP; k = [j[:t], 1].min
      j[:drop] = [j[:drop], @reach].max if Input.press?(Input::DOWN)                 # (en el aire: baja...
      j[:side] = -1 if j[:side] == 0 && Input.press?(Input::LEFT)                     #   y se va de lado)
      j[:side] = 1 if j[:side] == 0 && Input.press?(Input::RIGHT)
      @y = j[:y] + (j[:drop] * k); @x = (j[:x] + (j[:side] * SIDE * k)).clamp(X_MIN, X_MAX)
      return Math.sin(k * Math::PI) if k < 1
      pbSEPlay("Player bump", 50, 120)
      @combo = j[:drop] > 8 ? @combo + 1 : 0; @jump = nil; @reach = [DROP[0] + (@combo * RHYTHM * 2), DROP[1]].min
      return 0
    end
    @x = (@x + ((Input.press?(Input::RIGHT) ? 1 : Input.press?(Input::LEFT) ? -1 : 0) * CREEP * dt)).clamp(X_MIN, X_MAX)
    @jump = { t: 0.0, x: @x, y: @y, drop: 0, side: 0 } if Input.trigger?(Input::USE)
    0
  end

  def hurt(frac)
    pbMGHurtParty(frac, true); @combo = 0; @reach = DROP[0]
    @dead = $player.able_pokemon_count == 0
  end

  def gun
    if !@lock
      return if now < @next_shot
      @lock = { at: now + GUN_LOCK, x: @x, y: @y, n: 0, hit: false }
    end
    return if now < @lock[:at]
    l = @lock; ix = l[:x] + ((l[:n] - 3) * 18); iy = l[:y] - 26 + rand(-6..6)
    pbSEPlay("Anim/PRSFX- Bullet Seed", 55, 130) if l[:n] % 2 == 0
    MGPuffs.add(ix, iy, rise: 8, life: 0.45, zoom: [1.0, 2.0], color: Color.new(150, 156, 164, 200))
    (hurt(GUN_HIT); l[:hit] = true) if !l[:hit] && (ix - @x).abs < 22 && (iy - (@y - 26)).abs < 32
    l[:n] += 1; l[:at] = now + 0.05
    (@lock = nil; @next_shot = now + GUN_GAP) if l[:n] > 6
  end

  def steam
    @vents.each_with_index do |v, i|
      t = (now + (i * 1.1)) % STEAM_EVERY
      on = t < STEAM_ON; vx, vy = (v[0] * T) + 14, (v[1] * T) + 14
      if on
        v[3] ||= (pbSEPlay("Anim/PRSFX- Steam Eruption1", 30) if (vy - @y).abs < 200; true)
        (v[4] = now; MGPuffs.add(vx + rand(-5..5), vy, rise: 34, life: 0.8, zoom: [1.2, 3.4], color: Color.new(235, 240, 245, 200))) if now - (v[4] || 0) > 0.06
        (hurt(STEAM_HIT); v[2] = true; pbSEPlay("Anim/PRSFX- Scald1", 50)) if !v[2] && (vx - @x).abs < 26 && (vy - (@y - 26)).abs < 40
      else
        v[2] = v[3] = nil
      end
    end
  end

  def items
    @items.reject! do |id, x, y, it, n|
      next false if (x - @x).abs > 26 || (y - (@y - 26)).abs > 34
      $bag.add(it, n); pbSEPlay("MGS item used"); MGPop.say($game_player, GameData::Item.get(it).name)
      $game_self_switches[[$game_map.map_id, id, "A"]] = true; $game_map.need_refresh = true
      true
    end
  end

  # lo deja colgado en (cx, cy), quieto, con la cuerda a la vista (la llamada de Campbell); items: [[evento, x, y, objeto, cantidad]...]
  def hang(cx, cy, foot, vents, things)
    $game_player.transparent = true
    @x = (cx * T) + 16.0; @y = (cy + 1) * T.to_f; @anchor = [@x.to_i, 2 * T]; @foot = foot
    @landed = @dead = false; @jump = nil; @combo = 0; @reach = DROP[0]; @lock = nil
    @vents = vents.map { |x, y| [x, y] }; @items = things.map { |id, x, y, it, n| [id, (x * T) + 16, (y * T) + 16, it, n] }
    sprites; draw(0)
    pbBGSPlay(MGRoof::ROTOR, 70)
  end

  # desde donde cuelga hasta el pie del muro
  def run
    p = $game_player; foot = @foot; stop_y = (foot + 2) * T.to_f; @next_shot = now + 2.2
    MGHint.show(["boton_a", _INTL("Separarse del muro")])
    last = now
    until @y >= stop_y || @dead
      dt = [now - last, 0.05].min; last = now
      out = move(dt); gun; steam; items
      draw(out); @bars.show([["PS", MGBars.party_life]])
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
