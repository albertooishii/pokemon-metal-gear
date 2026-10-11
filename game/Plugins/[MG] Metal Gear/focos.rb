#===============================================================================
# Pokemon Metal Gear: focos (eventos llamados "Foco" o "Foco(an,al)", con el tamano del haz en casillas). El haz se dibuja bajo los personajes
# (fusion aditiva en la pagina del evento). Si Snake pisa el haz sin estar escondido, todos
# los guardias del mapa pasan a ALERTA.
#===============================================================================
class Game_Event
  def mg_searchlight? = @event.name.start_with?("Foco")
  def mg_light_size = (@event.name[/\AFoco\((\d+),(\d+)\)/] ? [$1.to_i, $2.to_i] : [3, 2])

  # con un mensaje en pantalla (p. ej. al coger la chaff del centro de la H) los focos se paran: no ven a nadie, asi que
  # tampoco se mueven. En las llamadas del codec, no (siguen su barrido de fondo), salvo la del Coronel al recoger el
  # primer equipo, que es parte de recogerlo
  alias __mg_foco_update update unless method_defined?(:__mg_foco_update) || private_method_defined?(:__mg_foco_update)
  def update
    return if mg_searchlight? && (MGReady.calling? || ($game_temp.message_window_showing && !MGCodec.active?))
    __mg_foco_update
  end

  alias __mg_foco_screen_z screen_z unless method_defined?(:__mg_foco_screen_z) || private_method_defined?(:__mg_foco_screen_z)
  def screen_z(height = 0)
    return 1 if mg_searchlight?                                # sobre el suelo, bajo los personajes
    __mg_foco_screen_z(height)
  end
end

module MGSearchlight
  module_function

  # El haz es una elipse de an x al casillas apoyada (centrada abajo) en la casilla del evento
  def lit?(ev)
    w, h = ev.mg_light_size
    cx = ev.x + 0.5; cy = ev.y + 1 - (h / 2.0)
    dx = ($game_player.x + 0.5 - cx) / (w / 2.0); dy = ($game_player.y + 0.5 - cy) / (h / 2.0)
    (dx * dx) + (dy * dy) <= 1
  end

  def update
    return if !$game_map || $game_system.map_interpreter.running? || $game_player.move_route_forcing
    return if MGGuard.player_hidden?
    return if !$game_map.events.each_value.any? { |e| e.mg_searchlight? && e.character_name != "" && lit?(e) }
    MGAlert.guards.each { |g| g.mg_guard_alert if [:patrol, :search, :return].include?(g.mg_guard_state) }
  end
end

class Scene_Map
  alias __mg_foco_update_spritesets updateSpritesets unless method_defined?(:__mg_foco_update_spritesets) || private_method_defined?(:__mg_foco_update_spritesets)
  def updateSpritesets(*args)
    __mg_foco_update_spritesets(*args)
    MGSearchlight.update
  end
end
