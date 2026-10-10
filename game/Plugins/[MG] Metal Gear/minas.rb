#===============================================================================
# Pokemon Metal Gear: los Voltorb enterrados (las minas Claymore del Canon de MGS1) y, entre ellos, objetos camuflados.
# Son eventos "Voltorb" y "Objeto enterrado" (buried_voltorb / buried_item de tools/hangar_events.rb): parecen un objeto
# en el suelo, medio enterrado en la nieve (Poke Ball, como los Voltorb disfrazados de Pokemon), se pasa por encima y no se
# ven a simple vista.
#   - Con el Detector de minas los Voltorb (no los objetos) salen en el radar; con las Gafas termicas se ve todo.
#   - Con el boton A delante o encima: un Voltorb localizado (por lo uno o lo otro), combate; un objeto (con las gafas), se coge.
#   - Si se pisa andando, explota y dana al equipo; gateando se pasa por encima sin que pase nada.
# Gafas termicas: se ponen y se quitan desde la mochila o con el boton Select (tinte rojizo mientras se llevan).
#===============================================================================
module MGMines
  LEVEL = 15
  HIT = 1.0 / 6                                                        # lo que quita al equipo una explosion
  module_function

  def detector? = $bag&.has?(:MINEDETECTOR)
  def goggles? = $PokemonGlobal&.mg_goggles && $bag.has?(:THERMALGOGGLES)
  def buried = $game_map.events.each_value.select { |e| ["Voltorb", "Objeto enterrado"].include?(e.name) && e.character_name != "" }
  def mines = buried.select { |e| e.name == "Voltorb" }
  def at(x, y, list = mines) = list.find { |e| e.x == x && e.y == y }
  def gone(m) = ($game_self_switches[[$game_map.map_id, m.id, "A"]] = true; $game_map.need_refresh = true)

  # al acabar cada paso: encima de uno, andando, explota
  def stepped
    m = at($game_player.x, $game_player.y) or return
    return if $game_player.mg_crouching?
    MGMoveAnim.play(:EXPLOSION, m.id, m.x, m.y)
    $game_screen.start_shake(7, 14, 12); pbMGHurtParty(HIT)
    gone(m)
    pbMessage(_INTL("¡Había un Voltorb enterrado y ha usado Explosión! Tu equipo ha sufrido daños."))
  end

  # boton A delante o encima: un Voltorb localizado, combate (salvo si se pierde, ya no esta); un objeto visto, se coge
  def try_use
    return if !Input.trigger?(Input::USE) || $game_player.moving? || $game_system.map_interpreter.running? ||
              $game_temp.message_window_showing || $game_temp.in_menu
    p = $game_player
    list = buried.select { |e| e.name == "Voltorb" ? detector? || goggles? : goggles? }
    m = at(p.x, p.y, list) || at(p.x + (p.direction == 6 ? 1 : p.direction == 4 ? -1 : 0), p.y + (p.direction == 2 ? 1 : p.direction == 8 ? -1 : 0), list)
    return if !m
    return m.start if m.name != "Voltorb"
    pbMessage(_INTL("¡Esta Poké Ball es un Voltorb enterrado!"))
    gone(m) if [1, 3, 4, 5].include?(WildBattle.start_core(Pokemon.new(:VOLTORB, LEVEL)))   # (ganado, huido, capturado o los dos
                                                                                               #   debilitados: ya no esta)
  end

  # visibles solo con las gafas; con ellas, el tinte rojizo de la vision termica
  def update
    try_use
    on = goggles?
    buried.each { |m| m.opacity = on ? 255 : 0 }
    if on && !@tint
      @tint = Sprite.new(Viewport.new(0, 0, Graphics.width, Graphics.height)); @tint.viewport.z = 5000
      @tint.bitmap = Bitmap.new(Graphics.width, Graphics.height); @tint.bitmap.fill_rect(@tint.bitmap.rect, Color.new(200, 50, 30, 45))
    elsif !on && @tint
      @tint.bitmap.dispose; @tint.viewport.dispose; @tint.dispose; @tint = nil
    end
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_goggles                                            # gafas termicas puestas
end

EventHandlers.add(:on_player_step_taken, :mg_mines, proc { MGMines.stepped })

class Scene_Map
  alias __mg_mines_update_spritesets updateSpritesets unless method_defined?(:__mg_mines_update_spritesets) || private_method_defined?(:__mg_mines_update_spritesets)
  def updateSpritesets(*args)
    __mg_mines_update_spritesets(*args)
    MGMines.update
  end
end

ItemHandlers::UseFromBag.add(:THERMALGOGGLES, proc { |_item| next 2 })
ItemHandlers::UseInField.add(:THERMALGOGGLES, proc { |_item|
  $PokemonGlobal.mg_goggles = !$PokemonGlobal.mg_goggles
  pbSEPlay("MGS item equip")
  pbMessage($PokemonGlobal.mg_goggles ? _INTL("Snake se ha puesto las gafas térmicas.") : _INTL("Snake se ha quitado las gafas térmicas."))
  next true
})
