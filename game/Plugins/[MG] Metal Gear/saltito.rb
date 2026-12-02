#===============================================================================
# Pokemon Metal Gear: saltito al hablar (como en Blanco/Negro). Norma del autor: en una conversacion entre dos, sin saltitos; salta solo
# quien la interrumpe, y una vez por interrupcion. Automatico: interrumpe quien habla tras haber hablado otros dos desde su ultima frase
# (o desde el principio, si aun no habia hablado; y si ya habia hablado, tras al menos REST frases de ellos): los dos primeros empiezan la
# charla y no saltan; mientras dos se turnan, nadie salta; el que llega, o vuelve tras un rato, si. En el evento, al empezar, quienes pueden
# saltar: script "MGTalkHop.cast('Ocelot' => 55, ...)" (Snake ya va solo; snake: false, sin el; quien habla con dos nombres, con el mismo
# evento: 'Voz' y 'Liquid' son el mismo, y no interrumpe al pasar de uno a otro); en las escenas serias, sin el sonido del
# salto: MGTalkHop.cast({ ... }, quiet: true). Quien irrumpe en la escena sin que nadie hablase aun (el soldado de una emboscada), a mano:
# script "MGTalkHop.hop(id)" antes de su frase. Si alguien se va y empieza otra conversacion (Liquid sale y Wolf le habla a Snake), en
# la escena: script "MGTalkHop.new_talk" (si no, quien vuelve a hablar contaria como que interrumpe). Todo se acaba solo al terminar el
# evento.
#===============================================================================
module MGTalkHop
  SE = ["Player jump", 60]
  REST = 5                                                             # (frases de otros dos para que quien ya hablo vuelva a interrumpir)
  module_function

  # quien puede saltar: cast("Ocelot" => 5, ...) (un hash sin llaves con nombres de texto: Ruby lo pasa como argumentos con nombre, por eso
  # tambien **names; si no, «unknown keywords» y la escena se para: la del Muelle)
  def cast(who = nil, snake: true, quiet: false, **names)
    who = (who || {}).merge(names) if !names.empty?
    @cast = who && (snake ? { "Snake" => :player } : {}).merge(who); @quiet = quiet
  end
  def reset = (@cast = @lines = nil)
  def new_talk = (@lines = nil)                                        # (otra conversacion: lo dicho antes ya no cuenta)

  def speak(text)
    name = text.to_s[/\A\s*([^:<\\]{1,24}):/, 1]&.strip or return
    who = @cast&.[](name) || name                                      # (por personaje: el mismo con otro nombre es el mismo)
    @lines ||= []; last = @lines.rindex(who)
    since = last ? @lines[(last + 1)..] : @lines                       # (lo que han dicho los demas desde su ultima frase)
    cut_in = since.uniq.size >= 2 && (!last || since.size >= REST); @lines << who
    return if !cut_in || !@cast || !$game_map
    ch = @cast[name] or return
    hop(ch == :player ? $game_player : ch)
  end

  def hop(ch)                                                          # (un personaje, o el id de su evento)
    ch = $game_map.events[ch] if ch.is_a?(Integer)
    return if !ch || ch.jumping? || ch.moving? || ch.character_name.to_s.empty? || ch.transparent   # (p. ej. fuera de un recuerdo)
    pbSEPlay(*SE) if !@quiet
    ch.jump(0, 0)
    loop { break if !ch.jumping?; Graphics.update; Input.update; pbUpdateSceneMap }
  end
end

alias __mg_hop_pbMessage pbMessage unless Object.private_method_defined?(:__mg_hop_pbMessage) || Object.method_defined?(:__mg_hop_pbMessage)
def pbMessage(message, *args, **kwargs, &block)
  MGTalkHop.speak(message)
  __mg_hop_pbMessage(message, *args, **kwargs, &block)
end

class Scene_Map
  alias __mg_hop_update_spritesets updateSpritesets unless method_defined?(:__mg_hop_update_spritesets) || private_method_defined?(:__mg_hop_update_spritesets)
  def updateSpritesets(*args)
    __mg_hop_update_spritesets(*args)
    return if $game_system.map_interpreter.running?
    MGTalkHop.reset if MGTalkHop.instance_variable_get(:@cast) || MGTalkHop.instance_variable_get(:@lines)   # (acabada la escena)
  end
end

# quien va casi transparente (los soldados con camuflaje optico del ascensor de la Torre B) no levanta polvo al caer del saltito: se veria el
# polvo entero bajo alguien que casi no se ve
class Game_Event
  alias __mg_hop_update_move update_move unless method_defined?(:__mg_hop_update_move) || private_method_defined?(:__mg_hop_update_move)
  def update_move
    return __mg_hop_update_move if @opacity >= 255 || @transparent || !jumping?
    @transparent = true                                                # (el polvo de Essentials no sale si es transparente; solo mientras cae)
    begin
      __mg_hop_update_move
    ensure
      @transparent = false
    end
  end
end
