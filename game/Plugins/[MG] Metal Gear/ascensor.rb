#===============================================================================
# Pokemon Metal Gear: ascensores de la instalacion (Hangar 1F / sotanos B1 y B2; almacen de cabezas nucleares 1F / B1 y B2; Torre B,
# la planta de la pasarela / planta baja), con la cabina dentro del propio mapa. Cada edificio es un grupo de CABINS, con sus plantas
# (FLOORS): de un ascensor se va a las plantas de su grupo. La Torre B, con la cabina y las hojas de malla (LOOK: la jaula de MGS1).
#   - Fuera, el boton del panel junto a la puerta (MGElevator.call) abre las hojas (las de siempre: door_lift).
#   - La cabina esta detras de la puerta (6x5 casillas: x0, y0 en CABINS; puerta en las columnas x0+2..x0+3, fila y0+4).
#     Por fuera se ve el muro; con Snake dentro se pinta la cabina (Pictures/lift_cabin, y lift_cabin_front por encima de
#     los personajes: Snake pasa por detras de la pared de delante) y lo de fuera queda en negro. Las hojas, vistas desde dentro, son door_lift_in (sin la cabina pintada en el hueco).
#   - El panel de dentro (MGElevator.panel: se pulsa A en la casilla de suelo bajo el panel) pregunta la planta, cierra, la cabina vibra con el motor mientras el indicador
#     va pasando de planta y Snake aparece en la cabina de la otra planta (sin fundido); alli se abre la puerta.
#   - Si Snake sale y se aleja, la puerta se cierra sola. Si se empieza dentro (cargar partida), la puerta se abre.
#===============================================================================
module MGElevator
  FLOORS = { hangar: ["1F", "B1", "B2"], nuke: ["1F", "B1", "B2"], torre_b: ["Piso 3", "Planta baja"] }   # (de arriba abajo: las luces del panel)
  CABINS = { 78 => ["1F", 12, 11, :hangar], 86 => ["B1", 5, -1, :hangar], 88 => ["B2", 17, 5, :hangar],   # mapa => [planta, x0, y0,
             92 => ["1F", 8, 9, :nuke], 94 => ["B1", 18, 9, :nuke], 95 => ["B2", 27, 5, :nuke],                                          #   edificio] (tools/*_events.rb)
             105 => ["Piso 3", 8, 8, :torre_b], 108 => ["Planta baja", 8, 8, :torre_b] }
  LOOK = { torre_b: "_malla" }                                                  # cabina (Pictures/lift_cabin_malla: tools/lift_cabin_malla.py) y hojas
                                                                                #   (door_lift_malla: tools/door_lift.py) de reja
  DOOR_NAME = "Puerta del ascensor"
  LIGHT_X, LIGHT_Y = 69, 2                                                      # luces del panel de la cabina (arte: tools/lift_cabin.py)
  module_function

  def cabin(map_id = $game_map&.map_id) = CABINS[map_id]
  def here = cabin&.first
  def floors = FLOORS[cabin[3]]

  # dentro de la cabina: su suelo (4x2) y el hueco de la puerta; en las de reja (LOOK), el suelo llega una fila mas abajo (4x3: por
  # los lados de la puerta, detras de la malla, hasta el pie de la pared, que no se pisa)
  def inside?(x = $game_player.x, y = $game_player.y)
    c = cabin or return false
    _, x0, y0, b = c
    return (x.between?(x0 + 1, x0 + 4) && y.between?(y0 + 1, y0 + 3)) || (x.between?(x0 + 2, x0 + 3) && y == y0 + 4) if LOOK[b]
    (x.between?(x0 + 1, x0 + 4) && y.between?(y0 + 1, y0 + 2)) || (x.between?(x0 + 2, x0 + 3) && y.between?(y0 + 3, y0 + 4)) || behind?(x, y)
  end

  # las dos casillas de detras de la pared de abajo (su fila de arriba; la de abajo, pegada al muro, no), a los lados de la puerta: se pisan desde dentro (Snake pasa por detras de la pared,
  # que la tapa: lift_cabin_front), aunque en el mapa sean muro
  def behind?(x, y)
    c = cabin or return false
    _, x0, y0, b = c
    !LOOK[b] && y == y0 + 3 && [x0 + 1, x0 + 4].include?(x)
  end

  # el panel se usa de cara, desde su casilla mirando arriba (no de lado)
  def at_panel? = $game_player.direction == 8 && $game_map.events.values.any? { |e| e.name == "Panel del ascensor" && e.x == $game_player.x && e.y == $game_player.y }

  def doors
    c = cabin or return []
    $game_map.events.values.select { |e| e.name == DOOR_NAME }
  end

  # estado de las hojas: 0 cerrada .. 3 abierta (filas del charset: abajo, izquierda, derecha, arriba)
  def state = (@state ||= 0)
  def set_state(s)
    @state = s
    doors.each { |e| [:turn_down, :turn_left, :turn_right, :turn_up][s].then { |m| e.send(m) }; e.through = (s == 3) }
  end

  def animate(to)                                                               # abre (to = 3) o cierra (to = 0), paso a paso
    return if state == to
    pbSEPlay("Door enter")
    (to == 3 ? [1, 2, 3] : [2, 1, 0]).each { |s| set_state(s); pbWait(0.08) }
  end

  # con Meryl (desde el aseo del B1, interruptor 168) no se vuelve atras en ascensor: se podria ir a por lo que hay mas alla antes de tiempo
  # (se baja de la Cueva hasta el aseo, pero no mas); desde que Sniper Wolf la hiere, si: Snake vuelve a la Armeria a por el Telescopio
  def meryl_lock
    return false if !$game_switches[168] || $game_switches[MGWolf::SW_SHOT]
    if MGFollow.ev
      pbMessage($game_switches[172] ? _INTL("Meryl: Snake, ¿adónde vas? El camino sigue tras la librería de la Sala del Comandante.") :
                                      _INTL("Meryl: Snake, ¿adónde vas? La Sala del Comandante está tras la puerta de nivel 5."))
    else pbMessage(_INTL("Snake: <fs=21>Meryl ha ido delante. No puedo dejarla sola.</fs>"))
    end
    true
  end

  # boton de fuera: llega el ascensor y se abre
  def call
    return if inside? && pbMapInterpreter&.get_self&.name == "Boton del ascensor"   # (el boton de fuera, desde dentro de la cabina no)
    return if state == 3 || !MGAlert.lift_ok?(_INTL("el ascensor")) || meryl_lock
    pbSEPlay("Elevator end"); pbWait(0.3)
    animate(3)
  end

  def choose(cur)
    fl = floors
    opts = fl.map { |f| f == cur ? _INTL("{1} (aquí)", f) : f } + [_INTL("Cancelar")]
    i = pbMessage(_INTL("¿A qué planta?"), opts, opts.length - 1)
    @pick = (i < fl.length && fl[i] != cur) ? fl[i] : nil
    if @pick && CABINS.none? { |_, c| c[0] == @pick && c[3] == cabin[3] }     # (aun no existe)
      pbMessage(_INTL("Todavía no hace falta bajar a {1}.", @pick)); @pick = nil
    end
    @pick
  end

  # panel de dentro: se elige planta, se cierra, el viaje y la llegada a la cabina de la otra planta
  def panel
    return if !at_panel?
    cur = here or return
    return if !MGAlert.lift_ok?(_INTL("el ascensor"))
    dest = choose(cur) or return
    animate(0)
    ride(cur, dest)
    arrive(dest)
  end

  # una escena en pleno viaje (la emboscada de la Torre B): se elige planta y se cierra; luego, en el evento, hum, la escena, ride y arrive
  def depart
    cur = here or return
    return if !MGAlert.lift_ok?(_INTL("el ascensor"))
    (@pick = choose(cur)) && animate(0)
    @pick
  end
  def dest = @pick

  def arrive(dest = @pick)
    map_id, (_, x1, y1) = CABINS.find { |_, c| c[0] == dest && c[3] == cabin[3] }
    _, x0, y0 = cabin
    $game_temp.player_new_map_id = map_id
    $game_temp.player_new_x = x1 + ($game_player.x - x0); $game_temp.player_new_y = y1 + ($game_player.y - y0)
    $game_temp.player_new_direction = $game_player.direction
    $game_temp.player_transferring = true                                      # (sin fundido: la cabina es la misma)
  end

  # el viaje: vibra, suena el motor y el indicador pasa de planta en planta
  def ride(cur = here, dest = @pick)
    fl = floors; a, b = fl.index(cur), fl.index(dest)
    pbSEPlay("Elevator moving")
    (a < b ? (a..b).to_a : a.downto(b).to_a).each { |k| @light = k; hum(0.9) }
    pbSEStop; pbSEPlay("Elevator end")
  end

  def hum(secs)                                                                 # la cabina vibra con el motor (sin cambiar de planta)
    t0 = System.uptime
    while System.uptime - t0 < secs
      $game_screen.start_shake(1, 25, 2) if (System.uptime * 10).to_i.even?
      Graphics.update; Input.update; pbUpdateSceneMap
    end
  end

  #-----------------------------------------------------------------------------
  # Cada fotograma: la cabina (con Snake dentro), lo de fuera en negro y las hojas vistas desde dentro; y la puerta, que
  # se abre al llegar (o al empezar dentro) y se cierra cuando Snake se aleja
  #-----------------------------------------------------------------------------
  def update
    c = cabin
    if c.nil? || @map_id != $game_map.map_id || @door_ev != doors.first     # (otro mapa, o el mismo recargado: puerta cerrada)
      dispose; @map_id = $game_map.map_id; @state = 0; @auto = nil; @door_ev = doors.first
      @open_at = System.uptime + 0.4 if c && inside?                          # (al llegar o al cargar dentro)
      return if c.nil?
    end
    if @open_at && System.uptime >= @open_at
      @open_at = nil; @light = nil; @auto = 3
    end
    step_auto
    near = $game_player.x.between?(c[1] + 1, c[1] + 4) && $game_player.y.between?(c[2] + 5, c[2] + 6)   # delante (y el boton)
    @auto = 0 if !inside? && !near && state > 0 && !@auto                      # Snake se ha alejado: se cierra
    draw(c)
  end

  def step_auto                                                                 # abrir / cerrar sin parar el juego
    return if !@auto
    if state == @auto then @auto = nil; return end
    return if (@auto_t || 0) > System.uptime
    pbSEPlay("Door enter") if state == (@auto == 3 ? 0 : 3)
    set_state(state + (@auto > state ? 1 : -1)); @auto_t = System.uptime + 0.08
  end

  def draw(c)
    door = "door_lift#{LOOK[c[3]]}"
    if !inside?
      doors.each { |e| e.instance_variable_set(:@character_name, door) if e.character_name == "#{door}_in" }
      return hide
    end
    doors.each { |e| e.instance_variable_set(:@character_name, "#{door}_in") if e.character_name == door }
    _, x0, y0 = c
    sx, sy = MGMoveAnim.tile_screen(x0, y0); sx -= 16; sy -= 32               # esquina de la cabina en pantalla
    vp = Spriteset_Map.viewport
    if !@back
      @back = Sprite.new(vp); @back.bitmap = RPG::Cache.picture("lift_cabin#{LOOK[c[3]]}"); @back.z = 1
      @front = Sprite.new(vp); @front.bitmap = RPG::Cache.picture("lift_cabin#{LOOK[c[3]]}_front"); @front.z = 99_999
      @lamp = Sprite.new(vp); @lamp.bitmap = Bitmap.new(8, 2); @lamp.bitmap.fill_rect(0, 0, 8, 2, Color.new(216, 240, 236)); @lamp.z = 2
      @mvp = Viewport.new(0, 0, Graphics.width, Graphics.height); @mvp.z = 100
      @mask = Sprite.new(@mvp); @mask.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    end
    [@back, @front, @lamp, @mask].each { |s| s.visible = true }
    [@back, @front].each { |s| s.x = sx; s.y = sy }
    k = @light || floors.index(c[0])
    @lamp.x = sx + (LIGHT_X * 2); @lamp.y = sy + ((LIGHT_Y + (k * 2)) * 2)
    if @mask_at != [sx, sy]                                                     # negro alrededor de la cabina
      @mask_at = [sx, sy]; b = @mask.bitmap
      b.fill_rect(0, 0, b.width, b.height, Color.black); b.clear_rect(sx, sy, @back.bitmap.width, @back.bitmap.height)
    end
    @mask.opacity = 255                                                         # (con Snake dentro, lo de fuera siempre en negro)
  end

  def hide
    [@back, @front, @lamp, @mask].each { |s| s.visible = false if s }
  end

  def dispose
    return if !@back
    @lamp.bitmap.dispose; @mask.bitmap.dispose
    [@back, @front, @lamp, @mask].each(&:dispose); @mvp.dispose
    @back = @front = @lamp = @mask = @mvp = @mask_at = nil
  end
end

# lo que se usa de cara aunque su casilla deje pasar (sin grafico, contaria como algo del suelo y [el A] no lo alcanzaria): el boton de
# fuera del ascensor (en las de reja, su casilla se pisa por dentro) y los catres (la fila de abajo, la de las patas, se pisa por detras)
class Game_Map                                                                  # (en el mapa, no en el personaje: los pisos de puentes.rb
  alias __mg_lift_passable passable? unless method_defined?(:__mg_lift_passable) || private_method_defined?(:__mg_lift_passable)   # rehacen el de este)
  def passable?(x, y, d, self_event = nil)
    nx = x + (d == 6 ? 1 : d == 4 ? -1 : 0); ny = y + (d == 2 ? 1 : d == 8 ? -1 : 0)
    return true if (MGElevator.behind?(x, y) && MGElevator.inside?(nx, ny)) || (MGElevator.inside?(x, y) && MGElevator.behind?(nx, ny))   # (detras de la pared de la cabina)
    __mg_lift_passable(x, y, d, self_event)
  end
end

class Game_Player                                                               # detras de esa pared, por debajo de las hojas de la puerta (en su
  alias __mg_lift_screen_z screen_z unless method_defined?(:__mg_lift_screen_z) || private_method_defined?(:__mg_lift_screen_z)   # fila: si no, el borde del
  def screen_z(height = 0) = MGElevator.behind?(@x, @y) ? __mg_lift_screen_z(height) - 2 : __mg_lift_screen_z(height)               # dibujo de Snake asomaba)
end

class Sprite_Character                                                          # y su dibujo no asoma por el hueco de la puerta abierta:
  alias __mg_lift_spr_update update unless method_defined?(:__mg_lift_spr_update) || private_method_defined?(:__mg_lift_spr_update)   # se recorta lo
  def update                                                                    #   que sobresale de su casilla hacia el hueco
    __mg_lift_spr_update
    return if @character != $game_player || !@charbitmap || @tile_id.to_i > 0
    c = MGElevator.behind?(@character.x, @character.y) && MGElevator.cabin
    keep = (@cw / 2) + (Game_Map::TILE_WIDTH / 2)
    if !c || keep >= @cw
      self.ox = @cw / 2 if @mg_lift_cut
      return @mg_lift_cut = nil
    end
    cut = @cw - keep
    @mg_lift_cut = true
    if @character.x == c[1] + 1                                                 # (la de la izquierda: el hueco, a su derecha)
      src_rect.width = keep; self.ox = @cw / 2
    else
      src_rect.x += cut; src_rect.width = keep; self.ox = (@cw / 2) - cut
    end
  end
end

class Game_Event
  FRONT_USE = ["Boton del ascensor", "Catre"]
  alias __mg_lift_over_trigger over_trigger? unless method_defined?(:__mg_lift_over_trigger) || private_method_defined?(:__mg_lift_over_trigger)
  def over_trigger? = FRONT_USE.include?(@event.name) ? false : __mg_lift_over_trigger
end

class Scene_Map
  alias __mg_lift_update_spritesets updateSpritesets unless method_defined?(:__mg_lift_update_spritesets) || private_method_defined?(:__mg_lift_update_spritesets)
  def updateSpritesets(*args)
    __mg_lift_update_spritesets(*args)
    MGElevator.update
  end
end
