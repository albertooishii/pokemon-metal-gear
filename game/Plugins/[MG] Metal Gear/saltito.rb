#===============================================================================
# Pokemon Metal Gear: saltito al hablar (como en Blanco/Negro), en las escenas con varios personajes o con alguno que aun no conocemos:
# cuando le toca hablar a uno (el que no hablaba en la frase anterior), da un pequeno salto en su sitio. Norma del autor: en una
# conversacion entre dos, sin saltitos; saltan solo los que la interrumpen (los guardias de una emboscada...): solo esos en el cast. En el evento, al empezar:
# script "MGTalkHop.cast('Ocelot' => 55, ...)" (Snake ya va solo; snake: false, sin el); se acaba sola al terminar el evento. En las escenas
# serias, sin el sonido del salto: MGTalkHop.cast({ ... }, quiet: true).
#===============================================================================
module MGTalkHop
  SE = ["Player jump", 60]
  module_function

  def cast(who = nil, snake: true, quiet: false) = (@cast = who && (snake ? { "Snake" => :player } : {}).merge(who); @quiet = quiet; @last = nil)

  def speak(text)
    return if !@cast || !$game_map
    name = text.to_s[/\A\s*([^:<\\]{1,24}):/, 1]&.strip or return
    return if name == @last
    @last = name
    ch = @cast[name] or return
    ch = ch == :player ? $game_player : $game_map.events[ch]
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
    MGTalkHop.cast if !$game_system.map_interpreter.running? && MGTalkHop.instance_variable_get(:@cast)   # (acabada la escena)
  end
end
