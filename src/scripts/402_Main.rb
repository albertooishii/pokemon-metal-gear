class Scene_DebugIntro
  def main
    Graphics.transition(0)
    sscene = PokemonLoad_Scene.new
    sscreen = PokemonLoadScreen.new(sscene)
    sscreen.pbStartLoadScreen
    Graphics.freeze
  end
end

def pbCallTitle
  return Scene_DebugIntro.new if $DEBUG
  return Scene_Intro.new
end

def mainFunction
  if $DEBUG
    pbCriticalCode { mainFunctionDebug }
  else
    mainFunctionDebug
  end
  return 1
end

def mainFunctionDebug
  begin
    MessageTypes.load_default_messages if FileTest.exist?("Data/messages_core.dat")
    PluginManager.runPlugins
    $mg_plugins_run = true   # (al reiniciar con F12 se vuelven a cargar: PluginManager protege sus alias)
    Compiler.main
    Game.initialize
    Game.set_up_system
    exit if ENV["MG_COMPILE"]   # solo compilar PBS (Compiler.main ya ha corrido); los textos: ruby tools/compile_text.rb
    if ENV["MG_TEST"]           # prueba sin intervencion: ejecuta un script y guarda la traza de cualquier error
      begin
        eval(File.read(ENV["MG_TEST"]))
      rescue Exception => e
        bt = e.backtrace || []
        File.write("mg_test.log", "#{e.class}: #{e.message[0, 300]}\n" + (bt.first(25) + ["..."] + bt.last(10)).join("\n"))
      end
      exit
    end
    if ENV["MG_EXTRACT"] # temporal
      Translator.extract_text("spanish", true, false)
      Translator.extract_text("spanish", false, false)
      exit
    end
    Graphics.update
    Graphics.freeze
    $scene = pbCallTitle
    $scene.main until $scene.nil?
    Graphics.transition
  rescue Hangup
    pbPrintException($!) if !$DEBUG
    pbEmergencySave
    raise
  end
end

loop do
  retval = mainFunction
  case retval
  when 0   # failed
    loop do
      Graphics.update
    end
  when 1   # ended successfully
    break
  end
end
