#===============================================================================
# Pokemon Metal Gear: registro de errores (la ventana emergente de mkxp-z no deja rastro).
#   - Los errores de script en eventos (EventScriptError) van a game/mg_errores_eventos.log.
#   - Cualquier otro error que corte el juego en el mapa o en un combate (que cuelga de Scene_Map#main), a game/mg_errores.log,
#     con su traza, el mapa y la posicion de Snake. El error sigue su camino: sale la ventana de siempre.
#===============================================================================
class Interpreter
  alias __mg_log_execute_script execute_script unless method_defined?(:__mg_log_execute_script) || private_method_defined?(:__mg_log_execute_script)
  def execute_script(script)
    __mg_log_execute_script(script)
  rescue EventScriptError => e
    File.open("mg_errores_eventos.log", "a") { |f| f.puts("[#{Time.now}]", e.event_message, "=" * 40) } rescue nil
    raise
  end
end

class Scene_Map
  alias __mg_log_main main unless method_defined?(:__mg_log_main) || private_method_defined?(:__mg_log_main)
  def main
    __mg_log_main
  rescue Exception => e
    if !e.is_a?(SystemExit) && !e.is_a?(EventScriptError) && e.class.name.to_s !~ /Reset/   # (los de eventos ya se han guardado)
      where = $game_map ? "mapa #{$game_map.map_id} en #{$game_player&.x},#{$game_player&.y}" : "sin mapa"
      File.open("mg_errores.log", "a") do |f|
        f.puts("[#{Time.now}] #{e.class}: #{e.message}", where, *(e.backtrace || []).first(25), "=" * 40)
      end rescue nil
    end
    raise
  end
end
