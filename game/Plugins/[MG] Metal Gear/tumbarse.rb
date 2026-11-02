#===============================================================================
# Pokemon Metal Gear: en vez de correr, Snake se tumba y repta (un toque a la tecla de correr lo alterna).
# Tumbado: avanza muy despacio, usa el sprite tumbado (RunCharset = snake_crouch), los
# guardias solo le detectan de cerca y puede meterse en huecos (terrain tag :Crawl),
# donde queda escondido.
#===============================================================================
GameData::TerrainTag.register({
  :id        => :Crawl,
  :id_number => 18
})

class Game_Player
  CROUCH_SPEED = 2    # reptar

  def mg_crouching? = (@mg_crouch == true)
  def mg_set_crouch(on)                                              # para escenas y acciones (sin las comprobaciones de la tecla)
    @mg_crouch = on; set_movement_type(moving? ? :walking : :walking_stopped)
  end

  # La tecla de correr alterna tumbado/de pie (un toque basta); bajo un hueco no puedes levantarte
  def mg_toggle_crouch
    return if @move_route_forcing || jumping? || $game_temp.in_menu || $game_temp.message_window_showing || pbMapInterpreterRunning?
    return if @mg_crouch && mg_under_something?
    return if respond_to?(:mg_boxed?) && mg_boxed?                   # dentro de la caja no se tumba
    return if MGPokeRun.active?                                      # (manejando a un Pokemon: con ese boton se vuelve con Snake)
    @mg_crouch = !@mg_crouch
    set_movement_type(moving? ? :walking : :walking_stopped)
  end

  alias __mg_crouch_set_movement_type set_movement_type unless method_defined?(:__mg_crouch_set_movement_type) || private_method_defined?(:__mg_crouch_set_movement_type)
  def set_movement_type(type)
    @mg_crouch = false if type == :jumping || @move_route_forcing && !mg_under_something?
    if @mg_crouch && [:walking, :running, :walking_stopped].include?(type)
      __mg_crouch_set_movement_type(:running)
      self.move_speed = CROUCH_SPEED if !@move_route_forcing
    else
      __mg_crouch_set_movement_type(type == :running ? :walking : type)
    end
  end

  alias __mg_crouch_update update unless method_defined?(:__mg_crouch_update) || private_method_defined?(:__mg_crouch_update)
  def update
    mg_toggle_crouch if Input.trigger?(Input::BACK) && $game_temp.mg_item_frame != Graphics.frame_count   # (si no la ha usado un objeto)
    @mg_tank_turn = !mg_tank? ? nil : Input.trigger?(Input::LEFT) ? 4 : Input.trigger?(Input::RIGHT) ? 6 : @mg_tank_turn   # (el giro, aunque se
    __mg_crouch_update                                                  #   pulse a mitad de un paso: se lee al acabarlo)
    mg_stand_after_crawl
  end

  # Al salir gateando de un sitio (conducto, hueco) a donde ya cabe de pie, Snake se levanta solo al pararse
  def mg_stand_after_crawl
    under = mg_under_something?
    @mg_stand_at = System.uptime + 0.35 if @mg_was_under && !under && mg_crouching?
    @mg_was_under = under
    return if !@mg_stand_at || moving? || System.uptime < @mg_stand_at
    @mg_stand_at = nil
    mg_set_crouch(false) if mg_crouching? && !under && !@move_route_forcing
  end

  CRAWL_MAPS = [82, 83, 87]                                              # conductos: siempre tumbado, no se puede levantar

  # Tumbado, control de tanque (como en MGS1), fuera de los conductos (alli, el Modo Intrusion): arriba gatea hacia delante, abajo hacia
  # atras sin dejar de mirar adelante, y la izquierda y la derecha le giran 90 grados en su casilla (a su izquierda o a su derecha; media
  # vuelta, dos veces)
  TANK_LEFT = { 8 => 4, 4 => 2, 2 => 6, 6 => 8 }                         # (visto desde arriba, contra las agujas del reloj)
  TANK_RIGHT = TANK_LEFT.invert
  def mg_tank? = mg_crouching? && !CRAWL_MAPS.include?($game_map&.map_id) && !(defined?(MGWolfDuel) && MGWolfDuel.active?)

  alias __mg_tank_update_command_new update_command_new unless method_defined?(:__mg_tank_update_command_new) || private_method_defined?(:__mg_tank_update_command_new)
  def update_command_new
    return __mg_tank_update_command_new if !mg_tank? || $PokemonGlobal.forced_movement?
    return if pbMapInterpreterRunning? || $game_temp.message_window_showing || $game_temp.in_mini_update || $game_temp.in_menu
    if (t = @mg_tank_turn)
      @mg_tank_turn = nil
      turn_generic((t == 4 ? TANK_LEFT : TANK_RIGHT)[@direction])
    elsif Input.press?(Input::UP) then move_forward
    elsif Input.press?(Input::DOWN) then move_backward
    end
  end
  def mg_under_something? = CRAWL_MAPS.include?($game_map&.map_id) || ($game_map.terrain_tag(x, y).id == :Crawl rescue false)

  # El sprite tumbado mide mas de 32 px y Essentials le suma 31 a la z: al entrar o salir de un hueco se dibujaba
  # encima del conducto hasta casi llegar. Mientras toque un hueco (casilla actual o de la que viene), sin ese extra.
  alias __mg_crouch_screen_z screen_z unless method_defined?(:__mg_crouch_screen_z) || private_method_defined?(:__mg_crouch_screen_z)
  def screen_z(height = 0)
    return __mg_crouch_screen_z(height) if !mg_crouching?
    rx = @real_x.to_f / Game_Map::REAL_RES_X; ry = @real_y.to_f / Game_Map::REAL_RES_Y
    crawl = [[rx.floor, ry.floor], [rx.ceil, ry.ceil]].any? { |cx, cy| ($game_map.terrain_tag(cx, cy).id == :Crawl rescue false) }
    __mg_crouch_screen_z(crawl ? 0 : height)
  end

  # A los huecos solo se entra tumbado (y dentro no puedes levantarte)
  alias __mg_crouch_passable? passable? unless method_defined?(:__mg_crouch_passable?) || private_method_defined?(:__mg_crouch_passable?)
  def passable?(x, y, d, strict = false)
    return false if !__mg_crouch_passable?(x, y, d, strict)
    nx = x + (d == 6 ? 1 : d == 4 ? -1 : 0); ny = y + (d == 2 ? 1 : d == 8 ? -1 : 0)
    return false if ($game_map.terrain_tag(nx, ny).id == :Crawl rescue false) && !mg_crouching?
    true
  end
end

# Los eventos (guardias) no caben por los huecos de reptar: ni patrullando ni persiguiendo
class Game_Event
  alias __mg_crouch_ev_passable? passable? unless method_defined?(:__mg_crouch_ev_passable?) || private_method_defined?(:__mg_crouch_ev_passable?)
  def passable?(x, y, d, strict = false)
    nx = x + (d == 6 ? 1 : d == 4 ? -1 : 0); ny = y + (d == 2 ? 1 : d == 8 ? -1 : 0)
    return false if !@through && MGGuard.no_go?(nx, ny)
    __mg_crouch_ev_passable?(x, y, d, strict)
  end
end

module MGGuard
  CROUCH_RANGE = 2
  class << self
    alias __mg_hidden_base player_hidden? unless method_defined?(:__mg_hidden_base) || private_method_defined?(:__mg_hidden_base)
    def player_hidden?
      return true if __mg_hidden_base
      $game_map.terrain_tag($game_player.x, $game_player.y).id == :Crawl
    rescue
      false
    end
    alias __mg_sees_base sees? unless method_defined?(:__mg_sees_base) || private_method_defined?(:__mg_sees_base)
    def sees?(ev, range, alert, **opts)
      range = [range, CROUCH_RANGE].min if $game_player.respond_to?(:mg_crouching?) && $game_player.mg_crouching?
      __mg_sees_base(ev, range, alert, **opts)
    end
  end
end

# En los conductos se va siempre tumbado (al llegar, aunque vengas de pie por una escena o al cargar partida)
EventHandlers.add(:on_enter_map, :mg_crawl_maps, proc { |_old|
  $game_player.mg_set_crouch(true) if Game_Player::CRAWL_MAPS.include?($game_map.map_id) && !$game_player.mg_crouching?
})

# Modo Intrusion (MGS1): en los conductos solo se avanza a lo largo del tubo. En un tramo horizontal, arriba y abajo
# no hacen nada (Snake no se gira hacia la pared), y al reves en los verticales. Si se puede girar hacia lo que
# tiene uso (rejillas, bocas): hay un evento en esa casilla.
class Game_Player
  def mg_intrusion_block?(dir)
    return false if !CRAWL_MAPS.include?($game_map&.map_id) || @move_route_forcing || pbMapInterpreterRunning?
    return false if can_move_in_direction?(dir)
    nx = @x + (dir == 6 ? 1 : dir == 4 ? -1 : 0); ny = @y + (dir == 2 ? 1 : dir == 8 ? -1 : 0)
    $game_map.events.values.none? { |e| e.x == nx && e.y == ny }
  end

  alias __mg_intrusion_turn_generic turn_generic unless method_defined?(:__mg_intrusion_turn_generic) || private_method_defined?(:__mg_intrusion_turn_generic)
  def turn_generic(dir, *args)
    return if mg_intrusion_block?(dir)
    __mg_intrusion_turn_generic(dir, *args)
  end

  alias __mg_intrusion_move_generic move_generic unless method_defined?(:__mg_intrusion_move_generic) || private_method_defined?(:__mg_intrusion_move_generic)
  def move_generic(dir, *args)
    return if mg_intrusion_block?(dir)                                 # ni gira ni choca
    __mg_intrusion_move_generic(dir, *args)
  end
end

# Un objeto usado en el mapa (prismaticos, gafas, caja...) se queda con la pulsacion que lo cierra: si se sale con el
# boton B, Snake no se tumba ademas (el mapa la leeria en ese mismo fotograma)
class Game_Temp
  attr_accessor :mg_item_frame
end

module ItemHandlers
  class << self
    alias __mg_crouch_use_in_field triggerUseInField unless method_defined?(:__mg_crouch_use_in_field)
    def triggerUseInField(item)
      __mg_crouch_use_in_field(item)
    ensure
      $game_temp.mg_item_frame = Graphics.frame_count if $game_temp
    end
  end
end
