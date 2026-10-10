#===============================================================================
# Pokemon Metal Gear: el tanque de Vulcan Raven en el Canon (MGS1, cap. 7): la pelea es el propio tanque (sin combate).
# El tanque (M1, tools/tank_sprite.py) va y viene despacio por la explanada; su torreta gira hacia Snake.
#   - Lejos: el canon le apunta y, al tenerle en la mira, pone un marcador en su casilla y dispara (un segundo despues): si
#     sigue ahi o al lado, dana a sus Pokemon. Una granada chaff le deja ciego (la torreta gira sin rumbo) y las rocas
#     le tapan.
#   - Cerca (a RANGE_NEAR casillas o menos), el canon ya no le alcanza: el artillero asoma por la escotilla y le dispara si
#     esta delante del tanque. A los lados o detras no le ve: con el boton A, Snake mete una granada por la escotilla.
#     Tres granadas: el tanque medio explota, el artillero sale despedido (y suelta la tarjeta) y el tanque se va
#     deslizando por la nieve, dando vueltas, hasta chocar a la izquierda (MGTank.crash).
# Lo que pierde Snake nunca baja a sus Pokemon de la mitad (pbMGHurtParty).
# La escena es el evento "Raven y el tanque" (tools/canon_events.rb): MGTank.start al acabar la presentacion (en ella
# Raven asoma por la escotilla: MGTank.who = :raven); al terminar, su interruptor B (el final). El tanque se ve desde que
# llega (interruptor A del evento del tanque). Por la escotilla, el artillero solo asoma para disparar (cerca de Snake).
#===============================================================================
module MGTank
  MAP, SCENE_EV, TANK_EV = 91, 41, 40
  SW_RAVEN = 133                  # tanque vencido (tools/canon_events.rb): desde entonces, siniestrado en WRECK
  WRECK = [6, 16]                 # donde acaba tras la explosion: a la izquierda, por encima de la torreta (sin tapar la puerta)
  ROWS = [11, 15]                 # filas entre las que va y viene (la fila de delante del casco, la del evento)
  SPEED = 2                       # (Snake anda a 3)
  RANGE_NEAR = 3                  # a esta distancia del casco (o menos), el canon no le alcanza
  RANGE_FAR = 9                   # ni mas alla (fuera de la pantalla)
  GRENADE_RANGE = 2               # para meter la granada por la escotilla
  AIM_SPEED = 2.2                 # radianes por segundo
  LOCK, RELOAD = 1.0, 2.4         # segundos con el marcador antes del disparo / entre disparos
  BURST_GAP = 1.4                 # segundos entre rafagas del artillero
  SHELL_HIT, GUN_HIT = 1.0 / 6, 1.0 / 12
  MAX_HITS = 3
  HIT_LINES = [_INTL("Raven: ¡Ugh! ¿Una granada? Ja, ja... No está mal, Ekans."),
               _INTL("Raven: ¡Grrr! ¡Cerrad esa escotilla!")]
  TURRET_W = 144                  # fotograma de la torreta (Pictures/tank_turret: 16 direcciones; filas: el artillero, nadie, Raven)
  module_function

  class << self; attr_reader :hits; attr_accessor :who; end
  def now = System.uptime
  def ss(ch, v = nil) = v.nil? ? $game_self_switches[[MAP, SCENE_EV, ch]] : ($game_self_switches[[MAP, SCENE_EV, ch]] = v)
  def tank = $game_map.events[TANK_EV]
  def here? = $game_map&.map_id == MAP && tank
  def shown? = here? && $game_self_switches[[MAP, TANK_EV, "A"]]
  def active? = @on && here?

  # casillas que ocupa el casco: 5x5, el evento en la fila de delante, en el centro
  def occupies?(x, y)
    return false if @ray || !shown?
    t = tank; (x - t.x).abs <= 2 && y.between?(t.y - 4, t.y)
  end

  def start
    @on = true; @busy = false; @hits = 0
    @ang ||= 0.0; @t = nil; @lock = nil; @next_shot = now + 2; @next_burst = now + 1; @duck_until = 0; @dir = 1
    t = tank; t.through = true; t.move_speed = SPEED
  end

  def stop = (@on = false; @lock = nil)

  def finish
    stop; ss("B", true)
    $game_map.need_refresh = true
  end

  # para el final: el tanque en su sitio (donde se queda) y Snake a un lado (con un fundido si hace falta)
  def stage(px, py)
    t = tank
    return if [t.x, t.y, $game_player.x, $game_player.y] == [16, ROWS[0], px, py]
    MGFade.fade_out
    t.moveto(16, ROWS[0])
    $game_player.moveto(px, py); $game_player.turn_up; $game_player.center(px, py)
  end

  def player_xy = [$game_player.x, $game_player.y]
  # distancia (en casillas) de Snake al casco
  def dist
    t = tank; px, py = player_xy
    [[(px - t.x).abs - 2, 0].max, [t.y - 4 - py, py - t.y, 0].max].max
  end
  def in_front? = $game_player.y > tank.y && ($game_player.x - tank.x).abs <= 3   # (donde le ve el artillero)
  def pivot = [tank.x + 0.5, tank.y - 2.0]                              # (centro de la torreta, en casillas)
  def target_angle
    (cx, cy) = pivot; Math.atan2(-($game_player.x + 0.5 - cx), $game_player.y + 0.5 - cy)
  end

  # linea de vision del canon: las rocas le tapan (el casco no)
  def clear_shot?
    @ray = true
    MGGuard.clear_ray?($game_map, tank.x, tank.y - 2, *player_xy)
  ensure
    @ray = false
  end

  def update
    return if @busy
    @busy = true
    begin
      if (@on && !here?) || (!@on && here? && ss("C") && !ss("B"))   # (se ha ido del mapa, o partida cargada a medias: la
        stop; ss("A", false); ss("C", false); ss("D", true)          #   pelea vuelve a empezar, ya sin la presentacion)
        $game_map.need_refresh = true if here?
      end
      tick if active?
      draw
    ensure
      @busy = false
    end
  end

  def tick
    return if pbMapInterpreterRunning?
    dt = (now - (@t || now)).clamp(0.0, 0.1); @t = now                   # (nunca hacia atras: p. ej. tras cargar la partida)
    if MGChaff.active?                                                  # ciego: la torreta gira sin rumbo
      @ang += 1.6 * dt; @lock = nil
    else
      d = ((target_angle - @ang + Math::PI) % (2 * Math::PI)) - Math::PI
      step = AIM_SPEED * dt
      @ang += d.clamp(-step, step)
      cannon(d)
    end
    gunner
    drive
  end

  def cannon(d)
    if @lock                                                            # marcador puesto: dispara al cumplirse
      return if now < @lock[:at]
      x, y = @lock[:xy]; @lock = nil; @next_shot = now + RELOAD
      MGMoveAnim.play(:EXPLOSION, TANK_EV, x, y)
      $game_screen.start_shake(7, 14, 12)
      pbMGHurtParty(SHELL_HIT) if (x - $game_player.x).abs <= 1 && (y - $game_player.y).abs <= 1
      return
    end
    return if now < @next_shot || d.abs > 0.2 || !dist.between?(RANGE_NEAR + 1, RANGE_FAR) || !clear_shot?
    pbSEPlay("MGS alert")
    @lock = { xy: player_xy, at: now + LOCK }
  end

  # cerca y delante del tanque: rafagas del artillero (si no esta agachado tras una granada)
  def gunner
    return if now < @next_burst || now < @duck_until || dist > RANGE_NEAR + 1 || !in_front?
    @next_burst = now + BURST_GAP
    MGMoveAnim.play(:PINMISSILE, TANK_EV, $game_player.x, $game_player.y, fps: 14, path: true)
    pbMGHurtParty(GUN_HIT)
  end

  # va y viene entre sus filas, sin pasar por encima de Snake
  def drive
    t = tank
    return if t.moving?
    @dir = -1 if t.y >= ROWS[1]; @dir = 1 if t.y <= ROWS[0]
    ny = t.y + @dir; px, py = player_xy
    blocked = (px - t.x).abs <= 2 && (@dir > 0 ? py == ny : py == ny - 4)
    return if blocked
    @dir > 0 ? t.move_down : t.move_up
  end

  def grenade_ready? = active? && !pbMapInterpreterRunning? && dist <= GRENADE_RANGE   # (el aviso del boton A, accion.rb)

  # tras la explosion: sale despedido por la nieve dando una vuelta entera y frenando, hasta chocar en WRECK
  def crash(secs = 1.8)
    t = tank; x0, y0 = t.x, t.y; x1, y1 = WRECK; t0 = now
    loop do
      k = [(now - t0) / secs, 1].min; e = 1 - ((1 - k)**2)
      @slide = [x0 + ((x1 - x0) * e), y0 + ((y1 - y0) * e), -360 * e]
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    @slide = nil; t.moveto(x1, y1)
    $game_screen.start_shake(8, 16, 14); pbSEPlay("Battle damage super")
  end

  # granada: con el boton A, cerca del tanque y fuera de la vista del artillero (a un lado o detras)
  def use
    return false if !active? || @busy || $game_player.moving? || dist > GRENADE_RANGE
    @busy = true
    begin
      pbSEPlay("Battle throw")
      if in_front?                                                      # de frente: el artillero la ve y se aparta
        pbMessage(_INTL("¡El artillero ha visto la granada y se ha agachado a tiempo!"))
        @duck_until = now + 1.0
        return true
      end
      MGMoveAnim.play(:EXPLOSION, TANK_EV, tank.x, tank.y - 2)
      $game_screen.start_shake(6, 12, 10); pbSEPlay("Battle damage super")
      @hits += 1; @duck_until = now + 2.5
      return (finish; true) if @hits >= MAX_HITS
      pbMessage(HIT_LINES[@hits - 1])
    ensure
      @busy = false
    end
    true
  end

  # el tanque en la capa del mapa: el casco con la profundidad de su fila de delante y la torreta encima, mirando a donde
  # apunta; el marcador del canon sobre la casilla de Snake
  def draw
    return dispose if !shown?
    vp = Spriteset_Map.viewport
    if !@hull || @hull.disposed?
      @hull = Sprite.new(vp); @hull.bitmap = RPG::Cache.picture("tank_hull"); @hull.ox = 80; @hull.oy = 96
      @turret = Sprite.new(vp); @turret.bitmap = RPG::Cache.picture("tank_turret"); @turret.ox = 72; @turret.oy = 76
      @mark = Sprite.new(vp); @mark.bitmap = Bitmap.new(32, 32); @mark.z = 5000
      c = Color.new(230, 60, 50); b = @mark.bitmap
      [[2, 2, 10, 2], [2, 2, 2, 10], [20, 2, 10, 2], [28, 2, 2, 10], [2, 28, 10, 2], [2, 20, 2, 10], [20, 28, 10, 2], [28, 20, 2, 10], [15, 10, 2, 12], [10, 15, 12, 2]].each { |r| b.fill_rect(*r, c) }
    end
    t = tank
    t.moveto(*WRECK) if !@slide && $game_switches[SW_RAVEN] && [t.x, t.y] != WRECK   # (siniestrado: siempre ahi)
    if @slide                                                          # (deslizandose: entre casillas y girando)
      fx, fy, angle = @slide
      sx = ((fx * Game_Map::REAL_RES_X) - $game_map.display_x) / Game_Map::X_SUBPIXELS + 16
      sy = ((fy * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS + 32
    else
      sx = t.screen_x; sy = t.screen_y; angle = 0                      # (abajo en el centro de su casilla)
    end
    @hull.x = sx; @hull.y = sy - 84; @hull.z = sy; @hull.angle = angle   # (girando sobre el centro del casco)
    k = ((@ang || 0) / (2 * Math::PI) * 16).round % 16
    row = @who == :raven ? 2 : (active? && now >= @duck_until && dist <= RANGE_NEAR + 1) ? 0 : 1   # (el artillero asoma a disparar)
    @turret.src_rect.set(k * TURRET_W, row * TURRET_W, TURRET_W, TURRET_W)
    @turret.x = sx; @turret.y = sy - 84; @turret.z = sy + 1; @turret.angle = angle   # (su sitio en el casco: el mismo centro)
    @mark.visible = !@lock.nil? && (now * 8).to_i.even?
    if @lock
      mx, my = MGMoveAnim.tile_screen(*@lock[:xy]); @mark.x = mx - 16; @mark.y = my - 32
    end
  end

  def dispose
    return if !@hull
    @mark.bitmap.dispose; [@hull, @turret, @mark].each(&:dispose); @hull = @turret = @mark = nil
  end
end

class Scene_Map
  alias __mg_tank_update_spritesets updateSpritesets unless method_defined?(:__mg_tank_update_spritesets) || private_method_defined?(:__mg_tank_update_spritesets)
  def updateSpritesets(*args)
    __mg_tank_update_spritesets(*args)
    MGTank.update
  end
end

class Game_Player
  alias __mg_tank_update update unless method_defined?(:__mg_tank_update) || private_method_defined?(:__mg_tank_update)
  def update
    MGTank.use if Input.trigger?(Input::USE) && MGTank.active? && !pbMapInterpreterRunning?
    __mg_tank_update
  end
end

# el casco no se atraviesa (Snake ni nadie)
class Game_Map
  alias __mg_tank_passable passable? unless method_defined?(:__mg_tank_passable)
  def passable?(x, y, d, self_event = nil)
    return false if MGTank.occupies?(x, y) && !(self_event.is_a?(Game_Event) && self_event.id == MGTank::TANK_EV)
    __mg_tank_passable(x, y, d, self_event)
  end
end
