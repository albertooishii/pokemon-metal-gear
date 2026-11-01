#===============================================================================
# Pokemon Metal Gear: el tanque de Vulcan Raven en el Canon (MGS1, cap. 7): la pelea es el propio tanque (sin combate).
# El tanque (M1, tools/tank_sprite.py) va y viene despacio por la explanada; su torreta gira hacia Snake.
#   - Con el tanque fuera de la pantalla (MGS1): el canon le apunta y, al tenerle en la mira, pone un marcador en su
#     casilla y dispara (un segundo despues): si sigue ahi o al lado, dana a sus Pokemon. Una granada chaff le deja ciego
#     (la torreta gira sin rumbo) y las rocas le tapan.
#   - Juntos en pantalla: el tanque va a por Snake y, si le pilla delante o detras, le arrolla (dana a sus Pokemon y
#     le lanza a un lado); el artillero asoma por la escotilla y le dispara rafagas (espaciadas) si esta cerca (GUN_RANGE), salvo pegado al tanque por un lado o
#     por detras (no le ve): desde ahi, con el boton A, Snake mete una granada por la escotilla. Cada granada: el
#     artillero sale despedido, cae muerto en la nieve y desaparece, y asoma otro (el segundo, con su frase). La tercera:
#     el tanque medio explota, el ultimo artillero queda en el suelo (con la tarjeta al lado) y el tanque se va
#     deslizando por la nieve, dando vueltas, hasta chocar a la derecha, bajo la torreta (MGTank.crash).
# El tanque puede acabar con Snake: sus golpes pueden debilitar a sus Pokemon (pbMGHurtParty, lethal) y, si caen todos,
# GAME OVER (pagina G del evento de la escena: al continuar, la pelea empieza otra vez sin la presentacion).
# La escena es el evento "Raven y el tanque" (tools/canon_events.rb): MGTank.start al acabar la presentacion (en ella
# Raven asoma por la escotilla: MGTank.who = :raven); al terminar, su interruptor B (el final). El tanque se ve desde que
# llega (interruptor A del evento del tanque). Por la escotilla, el artillero solo asoma para disparar (cerca de Snake).
#===============================================================================
module MGTank
  MAP, SCENE_EV, TANK_EV, GUNNER_EV = 91, 41, 40, 43
  SW_RAVEN = 133                  # tanque vencido (tools/canon_events.rb): desde entonces, siniestrado en WRECK
  PARK_X = 23                     # su columna (la del evento: tools/canon_events.rb)
  WRECK = [31, 25]                # donde acaba tras la explosion: a la derecha, bajo la torreta de la camara (sin tapar la puerta)
  ROWS = [11, 20]                 # filas entre las que va y viene (la fila de delante del casco, la del evento)
  SPEED = 2                       # (Snake anda a 3)
  GRENADE_RANGE = 2               # para meter la granada por la escotilla
  GUN_RANGE = 5                   # el artillero solo dispara de cerca (casillas hasta el casco)
  AIM_SPEED = 2.2                 # radianes por segundo
  LOCK, RELOAD = 1.0, 3.5         # segundos con el marcador antes del disparo / entre disparos
  BURST_GAP = 7.0                 # segundos entre rafagas del artillero (para poder acercarse)
  SHELL_HIT, GUN_HIT, CRUSH_HIT = 1.0 / 6, 1.0 / 12, 1.0 / 6
  MAX_HITS = 3
  TAUNT = _INTL("Soldado: ¡A ver si te gusta esto!")                 # (el segundo artillero, antes de su primera rafaga)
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
    @ang ||= 0.0; @t = nil; @lock = nil; @taunt = false; @next_shot = now + 2; @next_burst = now + 1; @duck_until = 0; @dir = 1
    t = tank; t.through = true; t.move_speed = SPEED
  end

  def stop = (@on = false; @lock = nil)

  # dano que puede matar: si caen todos sus Pokemon, se acaba (la pagina G de la escena lanza el GAME OVER)
  def hurt(frac)
    pbMGHurtParty(frac, true)
    return if $player.able_pokemon_count > 0
    stop; pbBGSStop; ss("G", true); $game_map.need_refresh = true
  end

  def finish
    stop; ss("B", true)
    $game_map.need_refresh = true
  end

  # para el final: el tanque en su sitio (donde se queda) y Snake a un lado (con un fundido si hace falta)
  def stage(px, py)
    t = tank
    return if [t.x, t.y, $game_player.x, $game_player.y] == [PARK_X, ROWS[0], px, py]
    MGFade.fade_out
    t.moveto(PARK_X, ROWS[0])
    $game_player.moveto(px, py); $game_player.turn_up; $game_player.center(px, py)
  end

  def player_xy = [$game_player.x, $game_player.y]
  # distancia (en casillas) de Snake al casco
  def dist
    t = tank; px, py = player_xy
    [[(px - t.x).abs - 2, 0].max, [t.y - 4 - py, py - t.y, 0].max].max
  end
  def in_front? = $game_player.y > tank.y && ($game_player.x - tank.x).abs <= 3
  def blind? = dist <= GRENADE_RANGE && !in_front?                      # pegado por un lado o por detras: el artillero no le ve
  def on_screen?                                                        # el tanque, en la pantalla de Snake
    t = tank; sx, sy = t.screen_x, t.screen_y
    sx + 80 > 0 && sx - 80 < Graphics.width && sy + 12 > 0 && sy - 180 < Graphics.height
  end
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
    (@bars ||= MGBars.new).boss(active?, "RAVEN", 1 - (@hits.to_i / MAX_HITS.to_f))   # (la vida: barras.rb)
    return if @busy
    @busy = true
    begin
      if (@on && !here?) || (!@on && here? && ss("C") && !ss("B"))   # (se ha ido del mapa, o partida cargada a medias: la
        stop; ss("A", false); ss("C", false); ss("D", true)          #   pelea vuelve a empezar, ya sin la presentacion; sin el motor)
        pbBGSStop if !here?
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
      pbSEPlay("MGS tank cannon", 100)
      MGMoveAnim.play(:EXPLOSION, TANK_EV, x, y)
      $game_screen.start_shake(7, 14, 12)
      hurt(SHELL_HIT) if (x - $game_player.x).abs <= 1 && (y - $game_player.y).abs <= 1
      return
    end
    return if now < @next_shot || d.abs > 0.2 || on_screen? || !clear_shot?
    pbSEPlay("MGS alert")
    @lock = { xy: player_xy, at: now + LOCK }
  end

  # juntos en pantalla: rafagas del artillero (si no esta agachado o recien caido, y si le ve)
  def gunner
    return if now < @next_burst || now < @duck_until || !on_screen? || dist > GUN_RANGE || blind?
    @next_burst = now + BURST_GAP
    (pbMessage(TAUNT); @taunt = false) if @taunt
    MGMoveAnim.play(:PINMISSILE, TANK_EV, $game_player.x, $game_player.y, fps: 14, path: true)
    hurt(GUN_HIT)
  end

  # va y viene entre sus filas; con Snake a la vista, delante o detras de el, va a por el y, si le pilla, le arrolla
  def drive
    t = tank
    return if t.moving?
    px, py = player_xy
    @dir = (py > t.y ? 1 : -1) if on_screen? && (px - t.x).abs <= 2   # (a por el)
    @dir = -1 if t.y >= ROWS[1]; @dir = 1 if t.y <= ROWS[0]
    ny = t.y + @dir
    crush if (px - t.x).abs <= 2 && (@dir > 0 ? py == ny : py == ny - 4)
    @dir > 0 ? t.move_down : t.move_up
  end

  # le pasa por encima: dana a sus Pokemon y Snake sale despedido a un lado, fuera de las cadenas
  def crush
    pbSEPlay("Battle damage super"); $game_screen.start_shake(8, 16, 12); hurt(CRUSH_HIT)
    p = $game_player; side = p.x >= tank.x ? 1 : -1
    [side, -side].each do |sd|
      tx = tank.x + (3 * sd)
      next if !$game_map.passable?(tx, p.y, 0)
      p.jump(tx - p.x, 0); p.moveto(tx, p.y) if !p.jumping?
      return
    end
    p.moveto(p.x, p.y + (@dir > 0 ? 1 : -1))                            # (sin sitio a los lados: delante de el)
  end

  def grenade_ready? = active? && !pbMapInterpreterRunning? && blind?   # (el aviso del boton A, accion.rb)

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

  # granada: con el boton A, pegado al tanque y fuera de la vista del artillero (a un lado o detras)
  def use
    return false if !active? || @busy || $game_player.moving? || !blind?
    @busy = true
    begin
      pbSEPlay("Battle throw")
      MGMoveAnim.play(:EXPLOSION, TANK_EV, tank.x, tank.y - 2)
      $game_screen.start_shake(6, 12, 10); pbSEPlay("Battle damage super")
      @hits += 1
      return (finish; true) if @hits >= MAX_HITS                       # (el tercero se queda: la escena del final)
      fallen
      @duck_until = now + 2.5; @taunt = (@hits == 1)                    # asoma otro (el segundo, con su frase)
    ensure
      @busy = false
    end
    true
  end

  # un artillero sale despedido por la escotilla, cae muerto en la nieve y desaparece (el evento del artillero, que vuelve
  # a su sitio sin dibujo)
  def fallen
    g = $game_map.events[GUNNER_EV]; x0, y0 = g.x, g.y; t = tank
    g.instance_variable_set(:@character_name, "genome_down"); g.instance_variable_set(:@step_anime, true)
    g.through = true; g.opacity = 255; g.moveto(t.x + 1, t.y - 2); g.jump(2, 3)
    wait = ->(s) { t0 = now; (Graphics.update; Input.update; pbUpdateSceneMap) while now - t0 < s }
    wait.(1.4)
    t0 = now
    while (k = (now - t0) / 0.6) < 1
      g.opacity = 255 * (1 - k); Graphics.update; Input.update; pbUpdateSceneMap
    end
    g.instance_variable_set(:@character_name, ""); g.opacity = 255; g.moveto(x0, y0)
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
    row = @who == :raven ? 2 : (active? && now >= @duck_until && on_screen? && dist <= GUN_RANGE && !blind?) ? 0 : 1   # (asoma a disparar)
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
