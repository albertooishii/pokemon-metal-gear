#===============================================================================
# Pokemon Metal Gear: radar Soliton (arriba a la derecha), como en MGS1.
# Muestra el entorno de Snake (punto blanco), los enemigos (puntos rojos: guardias y camaras) y su campo de
# vision en azul (lo que tapa la vista no se pinta), como lo explica Mei Ling. En ALERTA y EVASION el radar queda bloqueado.
# Solo aparece en mapas con guardias y se oculta durante las escenas (salvo MGRadar.scene = true: la explicacion del radar).
#===============================================================================
module MGRadar
  CELL = 6                  # px por casilla
  RX, RY = 10, 7            # casillas a cada lado de Snake (21x15)
  W, H = ((2 * RX) + 1) * CELL, ((2 * RY) + 1) * CELL
  C_BG    = Color.new(6, 26, 16, 210)
  C_FLOOR = Color.new(18, 64, 38)
  C_WALL  = Color.new(92, 190, 120)
  C_WATER = Color.new(16, 52, 64)
  C_CRAWL = Color.new(40, 110, 70)
  C_GRID  = Color.new(30, 90, 55, 120)
  C_CONE  = Color.new(80, 160, 255, 120)    # campo de vision: azul, como en MGS1
  C_GUARD = Color.new(255, 70, 60)
  C_SNAKE = Color.new(255, 255, 255)
  C_CAMCONE = Color.new(80, 160, 255, 120)  # camaras: punto rojo y cono azul, como los guardias
  C_CAM   = Color.new(255, 70, 60)
  module_function

  def scene=(v)
    @scene = v
  end

  def active? = $game_map && $game_map.events.each_value.any? { |e| (e.mg_guard? && e.mg_guard_active?) || e.mg_camera_range }

  def update
    return dispose if !active?
    create if !@spr
    build_map if @map_id != $game_map.map_id
    @spr.visible = @scene || (!$game_system.map_interpreter.running? && !$game_player.move_route_forcing)
    return if !@spr.visible || (@t || 0) > System.uptime - 0.066         # ~15 fotogramas por segundo
    @t = System.uptime
    (MGAlert.phase == :normal && !MGChaff.active?) ? draw : draw_jammed   # el chaff tambien bloquea tu radar
  end

  def create
    @vp = Viewport.new(Graphics.width - W - 12, 8, W + 4, H + 4); @vp.z = 5050   # mismo margen arriba que a la derecha
    @spr = Sprite.new(@vp); @spr.bitmap = Bitmap.new(W + 4, H + 4); pbSetSmallFont(@spr.bitmap)
    @cones = {}
  end

  def dispose
    return if !@spr
    @spr.bitmap.dispose; @spr.dispose; @vp.dispose; @map&.dispose
    @spr = @vp = @map = @map_id = nil
  end

  # Mapa de fondo (una vez por mapa): paredes, suelo, agua y huecos de reptar
  def build_map
    @map&.dispose; @map_id = $game_map.map_id; @cones = {}
    @map = Bitmap.new($game_map.width * CELL, $game_map.height * CELL)
    $game_map.height.times do |y|
      $game_map.width.times do |x|
        tag = $game_map.terrain_tag(x, y).id
        col = if tag == :Crawl then C_CRAWL
              elsif !$game_map.passable?(x, y, 0) then C_WALL
              elsif tag == :Puddle then C_WATER
              else C_FLOOR
              end
        @map.fill_rect(x * CELL, y * CELL, CELL, CELL, col)
      end
    end
  end

  def cell(b, x, y, col, inset = 0)
    sx = ((x - $game_player.x + RX) * CELL) + 2; sy = ((y - $game_player.y + RY) * CELL) + 2
    return if sx < 2 || sy < 2 || sx >= W + 2 || sy >= H + 2
    b.fill_rect(sx + inset, sy + inset, CELL - (2 * inset), CELL - (2 * inset), col)
  end

  def frame(b)
    b.clear
    b.fill_rect(0, 0, W + 4, H + 4, Color.new(120, 220, 150)); b.fill_rect(1, 1, W + 2, H + 2, Color.new(0, 0, 0))
    b.fill_rect(2, 2, W, H, C_BG)
  end

  def draw
    b = @spr.bitmap; frame(b)
    px, py = $game_player.x, $game_player.y
    b.blt(2, 2, @map, Rect.new((px - RX) * CELL, (py - RY) * CELL, W, H))
    (0..W).step(CELL * 5) { |x| b.fill_rect(x + 2, 2, 1, H, C_GRID) }
    (0..H).step(CELL * 5) { |y| b.fill_rect(2, y + 2, W, 1, C_GRID) }
    crouch = $game_player.respond_to?(:mg_crouching?) && $game_player.mg_crouching? && defined?(MGGuard::CROUCH_RANGE)
    guards = $game_map.events.values.select { |e| e.mg_guard? && e.mg_guard_active? }
    guards.each do |g|                                                     # conos
      next if (g.x - px).abs > RX + 12 || (g.y - py).abs > RY + 12
      range = crouch ? [g.mg_guard?, MGGuard::CROUCH_RANGE].min : g.mg_guard?
      cone_cells(g, range, g.mg_guard_state != :patrol).each { |x, y| cell(b, x, y, C_CONE) }
    end
    MGCamera.cameras.each do |c|                                          # camaras: cono azul y punto rojo
      MGCamera.cells(c).each { |x, y| cell(b, x, y, C_CAMCONE) }
      cell(b, c.x, c.y, C_CAM, 1)
    end
    guards.each { |g| cell(b, g.x, g.y, C_GUARD, 1) }
    cell(b, px, py, C_SNAKE, 1)
  end

  # Casillas que ve un guardia (cacheadas mientras no se mueva ni gire)
  def cone_cells(g, range, alert)
    key = [g.x, g.y, g.direction, range, alert]
    c = @cones[g.id]
    return c[1] if c && c[0] == key
    reach = (2 * range) + 2; cells = []
    (-reach..reach).each do |dy|
      (-reach..reach).each do |dx|
        next if !MGGuard.in_cone?(g.direction, dx, dy, range, alert)
        x, y = g.x + dx, g.y + dy
        cells << [x, y] if $game_map.valid?(x, y) && MGGuard.clear_ray?($game_map, g.x, g.y, x, y)
      end
    end
    @cones[g.id] = [key, cells]
    cells
  end

  def draw_jammed
    b = @spr.bitmap; frame(b)
    120.times do
      x = rand(W / 2) * 2; y = rand(H / 2) * 2; v = 40 + rand(140)
      b.fill_rect(x + 2, y + 2, 2 + (rand(3) * 2), 2, Color.new(v / 3, v, v / 2))
    end
    pbDrawTextPositions(b, [[_INTL("SIN SEÑAL"), (W / 2) + 2, (H / 2) - 10, :center, Color.new(140, 240, 170), Color.new(0, 30, 10)]])
  end
end

class Scene_Map
  alias __mg_radar_update_spritesets updateSpritesets
  def updateSpritesets(*args)
    __mg_radar_update_spritesets(*args)
    MGRadar.update
  end

  alias __mg_radar_dispose_spritesets disposeSpritesets
  def disposeSpritesets(*args)
    MGRadar.dispose
    __mg_radar_dispose_spritesets(*args)
  end
end
