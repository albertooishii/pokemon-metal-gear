#===============================================================================
# Pokemon Metal Gear: la Torre de comunicaciones A (MGS1, cap. 18 "Ascension"). La camara de la base ve a Snake al salir por la puerta 6
# (MGS1: al coger la cuerda) y salta la alarma, que se queda en rojo hasta el tejado (MGAlert.hold!; la planta baja y los pisos la comparten:
# MGAlert::GROUPS, sigilo.rb; su interruptor la vuelve a poner al cargar la partida y se apaga en el tejado), y todos los guardias saben
# donde esta en todo momento. Los eventos "Perseguidor(n)" (tools/torreA_events.rb), cada uno una vez: los del 0 salen en la planta baja, del
# pasillo de la entrada, nada mas saltar; y al llegar a cada piso subiendo, unos segundos despues, los de ese piso: uno sube detras de el por
# la misma escalera y, si son dos, el otro le sale por la salida del piso (si le pillan juntos, combate doble: combate_doble.rb).
#===============================================================================
module MGChase
  DELAY = 3.0                                                     # segundos hasta que suben detras
  ALARM_SW, BASE, MAPS, ROOF = 212, 101, [101, 102], 103          # (SW_TA_ALARM; la planta baja; ella y los pisos; el tejado)
  module_function

  def arrive(x, y, floor, ex, ey)                                 # (lo llaman las escaleras que suben al llegar: la casilla por donde se sale de
    @pending = MGAlert.phase == :alert ? [$game_map.map_id, [x, y], [ex, ey], floor, System.uptime + DELAY] : nil   #   ella y la salida del piso)
  end

  def wake(n)                                                     # los de ese grupo que aun no han salido (salen ahi donde estan sus eventos)
    map = $game_map.map_id
    group = $game_map.events.values.select { |e| e.name.include?("Perseguidor(#{n})") && !$game_self_switches[[map, e.id, "D"]] && !$game_self_switches[[map, e.id, "A"]] }
    return group if group.empty?
    group.each { |ev| $game_self_switches[[map, ev.id, "D"]] = true }
    $game_map.need_refresh = true; $game_map.refresh
    group
  end

  def alarm
    return if !$game_switches&.[](ALARM_SW) || !$game_map
    return $game_switches[ALARM_SW] = false if $game_map.map_id == ROOF
    return if !MAPS.include?($game_map.map_id)
    MGAlert.hold!(se: false, track: true) if MGAlert.phase == :normal
    wake(0) if $game_map.map_id == BASE
  end

  def update
    alarm
    return if !@pending || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    map, from, out, floor, t = @pending
    return @pending = nil if map != $game_map.map_id || MGAlert.phase == :normal
    return if System.uptime < t
    @pending = nil
    wake(floor).zip([from, out]).each { |ev, (x, y)| ev.moveto(x, y); ev.turn_down }
  end
end

class Scene_Map
  alias __mg_chase_update update unless method_defined?(:__mg_chase_update)
  def update
    __mg_chase_update
    MGChase.update
  end
end
