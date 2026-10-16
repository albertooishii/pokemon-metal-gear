#===============================================================================
# Pokemon Metal Gear: saltito al hablar (como en Blanco/Negro): en una conversacion, cuando le toca hablar a un personaje (el que no hablaba
# en la frase anterior), da un pequeno salto en su sitio. En el evento: script "MGTalkHop.cast('Meryl' => 46)" al empezar (Snake ya va
# solo) y script "MGTalkHop.cast" al acabar.
#===============================================================================
module MGTalkHop
  SE = ["Player jump", 60]
  module_function

  def cast(who = nil) = (@cast = who && { "Snake" => :player }.merge(who); @last = nil)

  def speak(text)
    return if !@cast || !$game_map
    name = text.to_s[/\A\s*([^:<\\]{1,14}):/, 1]&.strip or return
    return if name == @last
    @last = name
    ch = @cast[name] or return
    ch = ch == :player ? $game_player : $game_map.events[ch]
    return if !ch || ch.jumping? || ch.moving? || ch.character_name.to_s.empty?
    pbSEPlay(*SE)
    ch.jump(0, 0)
    loop { break if !ch.jumping?; Graphics.update; Input.update; pbUpdateSceneMap }
  end
end

alias __mg_hop_pbMessage pbMessage unless Object.private_method_defined?(:__mg_hop_pbMessage) || Object.method_defined?(:__mg_hop_pbMessage)
def pbMessage(message, *args, **kwargs, &block)
  MGTalkHop.speak(message)
  __mg_hop_pbMessage(message, *args, **kwargs, &block)
end
