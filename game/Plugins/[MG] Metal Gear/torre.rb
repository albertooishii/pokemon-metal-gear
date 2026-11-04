#===============================================================================
# Pokemon Metal Gear: la Torre de comunicaciones A (MGS1, cap. 18 "Ascension"). Al coger la cuerda, la camara de la base ve a Snake y
# salta la alarma: entran soldados por el pasillo de la llegada y la unica salida es subir. La planta baja y los pisos comparten la
# alerta (MGAlert::GROUPS, sigilo.rb) y, mientras dure, al llegar a un piso, unos segundos despues sube detras uno de los que le
# persiguen por la misma escalera (los eventos "Perseguidor" del mapa de los pisos, cada uno una vez; tools/torreA_events.rb).
#===============================================================================
module MGChase
  DELAY = 3.0                                                     # segundos hasta que aparece el que sube detras
  module_function

  def arrive(x, y)                                                # (lo llaman las escaleras al llegar: la casilla por donde se sale de ella)
    @pending = MGAlert.phase == :alert ? [$game_map.map_id, x, y, System.uptime + DELAY] : nil
  end

  def update
    return if !@pending || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    map, x, y, t = @pending
    return @pending = nil if map != $game_map.map_id || MGAlert.phase == :normal
    return if System.uptime < t
    @pending = nil
    ev = $game_map.events.values.find do |e|
      e.name[/Perseguidor/] && !$game_self_switches[[map, e.id, "D"]] && !$game_self_switches[[map, e.id, "A"]]
    end
    return if !ev
    $game_self_switches[[map, ev.id, "D"]] = true; $game_map.need_refresh = true; $game_map.refresh
    ev.moveto(x, y); ev.turn_down
    MGAlert.alert!; ev.mg_guard_alert                             # (sube corriendo y va a por el)
  end
end

class Scene_Map
  alias __mg_chase_update update unless method_defined?(:__mg_chase_update)
  def update
    __mg_chase_update
    MGChase.update
  end
end
