#===============================================================================
# Pokemon Metal Gear: los errores de script en eventos (EventScriptError) tambien se
# guardan en game/mg_errores_eventos.log (la ventana emergente no deja registro).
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
