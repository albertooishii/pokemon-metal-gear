#===============================================================================
# Pokemon Metal Gear: radar Soliton (arriba a la derecha), como en MGS1.
# En ALERTA, EVASION o con interferencias, el radar muestra su panel (como en MGS1). Muestra el entorno de Snake (punto blanco), los enemigos (puntos rojos: guardias y camaras) y su campo de
# vision en azul (amarillo el de las camaras; lo que tapa la vista no se pinta), sobre un fondo verde transparente
# con el contorno del mapa en verde, como en MGS1. En ALERTA y EVASION el radar queda bloqueado.
# Solo aparece en mapas con guardias y se oculta durante las escenas (salvo MGRadar.scene = true: la explicacion del radar,
# y la alarma de una escena, MGAlert.hold!: se ve en ALERTA/EVASION aunque no queden guardias).
#===============================================================================
module MGRadar
  CELL = 6                  # px por casilla
  RX, RY = 10, 7            # casillas a cada lado de Snake (21x15)
  W, H = ((2 * RX) + 1) * CELL, ((2 * RY) + 1) * CELL
  C_BG    = Color.new(8, 44, 32, 120)        # fondo verde transparente (se ve el juego debajo), como en MGS1
  C_EDGE  = Color.new(10, 24, 18, 220)       # marco
  C_LINE  = Color.new(40, 205, 110)          # contorno del mapa en verde
  C_WATER = Color.new(20, 80, 100, 110)
  C_CRAWL = Color.new(30, 120, 70, 110)
  C_CONE  = Color.new(80, 160, 255, 120)    # campo de vision: azul, como en MGS1
  C_GUARD = Color.new(255, 70, 60)
  C_SNAKE = Color.new(255, 255, 255)
  C_CAMCONE = Color.new(240, 215, 60, 120)  # camaras: punto rojo y zona de vision amarilla, como en MGS1
  C_CAM   = Color.new(255, 70, 60)
  C_TARGET = Color.new(110, 255, 130)       # la senal que se busca (Jefe DARPA), en verde vivo
  C_MINE   = Color.new(255, 170, 60)        # Voltorb enterrados (con el detector de minas: minas.rb)
  module_function

  # zonas con interferencias (mapa => si hay en la casilla): la zona sur de la Armeria (B2; ahi tampoco se oye a Meryl por el codec,
  # STATIC), el pasillo de los soldados muertos del laboratorio, mientras el Ninja anda cerca (de la matanza a vencerle), la Cueva
  # entera, los pisos de la Torre A (el autor) y la Torre B por dentro: su planta de la pasarela, sus pisos y su carpa (MGS1: JAMMING; en
  # su azotea se ve al Hind)
  JAMMED = { 89 => ->(_x, _y) { true }, 98 => ->(_x, _y) { true }, 99 => ->(_x, _y) { true }, 102 => ->(_x, _y) { true },
             105 => ->(_x, _y) { true }, 106 => ->(_x, _y) { true }, 107 => ->(_x, _y) { true }, 108 => ->(_x, _y) { true }, 109 => ->(_x, _y) { true },
             95 => ->(x, y) { $game_switches[154] && !$game_switches[169] && MGPause::B2_DEAD.call(x, y) } }
  STATIC = [89]
  ALWAYS = [91, 110, 120]                                            # mapas con el radar siempre a la vista, aunque no haya guardias (el
  #                                                                    autor: normal y corriente): el Canon (con el detector, ademas, las
  #                                                                    minas), el campo nevado (a Wolf no la marca) y el piso de abajo
  #                                                                    del montacargas (MGS1: ahi el radar va)
  def jammed? = !!JAMMED[$game_map.map_id]&.call($game_player.x, $game_player.y)
  def static? = jammed? && STATIC.include?($game_map.map_id)

  def scene=(v)
    @scene = v
  end

  def active? = $game_map && (ALWAYS.include?($game_map.map_id) || jammed? || MGAlert.scripted? ||   # (con interferencias se ve aunque no haya guardias: JAMMING)
                               $game_map.events.each_value.any? { |e| (e.mg_guard? && e.mg_guard_active?) || e.mg_camera_range || target?(e) } ||
                               (MGMines.detector? && MGMines.mines.any?))
  def target?(e) = e.name.start_with?("Objetivo") && e.character_name != ""   # senal que se busca (Jefe DARPA...): punto verde que parpadea

  def update
    return dispose if !active?
    create if !@spr
    build_map if @map_id != $game_map.map_id
    @spr.visible = !MGWolfDuel.scope? && !MGPhoto.on? && (@scene || MGAlert.scripted? || (!$game_system.map_interpreter.running? && !$game_player.move_route_forcing && !MGTrap.falling?))   # (alarma de
    #                                                                     escena: a la vista; mirando por el Telescopio, no)
    return if !@spr.visible || (@t || 0) > System.uptime - 0.066         # ~15 fotogramas por segundo
    @t = System.uptime
    case                                                                 # como en MGS1, el propio radar cambia de estado
    when MGAlert.phase == :alert   then draw_panel("radar_alert", format("%05.2f", MGAlert.alert_left))
    when MGAlert.phase == :evasion then draw_panel("radar_evasion", format("%05.2f", MGAlert.evasion_left))
    when MGChaff.active? || jammed? then draw_panel("radar_jamming")   # el chaff tambien bloquea tu radar; y las zonas con interferencias
    else draw
    end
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

  # Mapa de fondo (una vez por mapa): solo el contorno de lo que se puede pisar, en verde (como en MGS1); el agua y
  # los huecos de gatear, con un relleno suave
  def build_map
    @map&.dispose; @map_id = $game_map.map_id; @cones = {}
    @map = Bitmap.new($game_map.width * CELL, $game_map.height * CELL)
    walk = ->(x, y) { $game_map.valid?(x, y) && $game_map.passable?(x, y, 0) }
    $game_map.height.times do |y|
      $game_map.width.times do |x|
        next if !walk.(x, y)
        sx, sy = x * CELL, y * CELL
        tag = $game_map.terrain_tag(x, y).id
        @map.fill_rect(sx, sy, CELL, CELL, C_CRAWL) if tag == :Crawl
        @map.fill_rect(sx, sy, CELL, CELL, C_WATER) if tag == :Puddle
        @map.fill_rect(sx, sy, CELL, 1, C_LINE) if !walk.(x, y - 1)
        @map.fill_rect(sx, sy + CELL - 1, CELL, 1, C_LINE) if !walk.(x, y + 1)
        @map.fill_rect(sx, sy, 1, CELL, C_LINE) if !walk.(x - 1, y)
        @map.fill_rect(sx + CELL - 1, sy, 1, CELL, C_LINE) if !walk.(x + 1, y)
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
    b.fill_rect(0, 0, W + 4, H + 4, C_EDGE)
    b.fill_rect(1, 1, W + 2, H + 2, C_BG)
  end

  def draw
    b = @spr.bitmap; frame(b)
    px, py = $game_player.x, $game_player.y
    b.blt(2, 2, @map, Rect.new((px - RX) * CELL, (py - RY) * CELL, W, H))
    crouch = $game_player.respond_to?(:mg_crouching?) && $game_player.mg_crouching? && defined?(MGGuard::CROUCH_RANGE)
    guards = $game_map.events.values.select { |e| e.mg_guard? && e.mg_guard_active? }
    guards.each do |g|                                                     # conos
      next if (g.x - px).abs > RX + 12 || (g.y - py).abs > RY + 12
      range = crouch ? [g.mg_guard?, MGGuard::CROUCH_RANGE].min : g.mg_guard?
      cone_cells(g, range, g.mg_guard_state != :patrol).each { |x, y| cell(b, x, y, C_CONE) }
    end
    MGCamera.cameras.each do |c|                                          # camaras: zona amarilla y punto rojo
      MGCamera.cells(c).each { |x, y| cell(b, x, y, C_CAMCONE) }
      cell(b, c.x, c.y, C_CAM, 1)
    end
    MGMines.mines.each { |m| cell(b, m.x, m.y, C_MINE, 1) } if MGMines.detector?
    guards.each { |g| cell(b, g.x, g.y, C_GUARD, 1) }
    if (System.uptime * 2).floor.even?
      $game_map.events.each_value { |e| cell(b, e.x, e.y, C_TARGET, 1) if target?(e) }
    end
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

  # Panel de ALERT / EVASION / JAMMING (graficos de tools/radar_panels.py) con el contador en digitos
  def draw_panel(name, timer = nil)
    b = @spr.bitmap; b.clear
    pic = RPG::Cache.picture(name); b.blt(0, 0, pic, Rect.new(0, 0, pic.width, pic.height))
    return if !timer
    dig = RPG::Cache.picture("radar_digits"); gw = dig.width / 11
    x = ((W + 4) - ((timer.length * gw) - 2)) / 2              # centrado al pixel (la ultima casilla deja hueco a la derecha)
    timer.each_char do |ch|
      i = "0123456789.".index(ch) or next
      b.blt(x, 59, dig, Rect.new(i * gw, 0, gw, dig.height)); x += gw
    end
  end
end

class Scene_Map
  alias __mg_radar_update_spritesets updateSpritesets unless method_defined?(:__mg_radar_update_spritesets) || private_method_defined?(:__mg_radar_update_spritesets)
  def updateSpritesets(*args)
    __mg_radar_update_spritesets(*args)
    MGRadar.update
  end

  alias __mg_radar_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_radar_dispose_spritesets) || private_method_defined?(:__mg_radar_dispose_spritesets)
  def disposeSpritesets(*args)
    MGRadar.dispose
    __mg_radar_dispose_spritesets(*args)
  end
end
