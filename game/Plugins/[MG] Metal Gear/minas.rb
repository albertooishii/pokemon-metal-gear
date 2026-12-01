#===============================================================================
# Pokemon Metal Gear: los Voltorb enterrados (las minas Claymore del Canon de MGS1) y, entre ellos, objetos camuflados.
# Son eventos "Voltorb" (o "Electrode", uno) y "Objeto enterrado" (buried_voltorb / buried_item de tools/hangar_events.rb): parecen un objeto
# en el suelo, medio enterrado en la nieve (Poke Ball, como los Voltorb disfrazados de Pokemon), se pasa por encima y no se
# ven a simple vista.
#   - Con el Detector de minas los Voltorb (no los objetos) salen en el radar; con las Gafas termicas se ve todo.
#   - Con el boton A delante o encima: un Voltorb localizado (por lo uno o lo otro), combate; un objeto (con las gafas), se coge.
#   - Si se pisa andando, explota y dana al equipo; gateando se pasa por encima sin que pase nada.
#   - Los de las Claymore del Pasillo subterraneo vigilan ademas su cono (sus casillas, en el comentario "cono:x,y x,y..." de su pagina:
#     tools/hangar_events.rb buried_voltorb); quien entra en el andando, los hace explotar.
# Gafas termicas: se ponen y se quitan desde la mochila o con el boton Select (vision termica mientras se llevan: el mapa
# apagado y rojizo y lo que da calor, casi rojo).
#===============================================================================
module MGMines
  MINES = { "Voltorb" => [:VOLTORB, 15], "Electrode" => [:ELECTRODE, 16] }   # nombre del evento => especie y nivel
  HIT = 1.0 / 6                                                        # lo que quita al equipo una explosion
  module_function

  def detector? = $bag&.has?(:MINEDETECTOR)
  def goggles? = $PokemonGlobal&.mg_goggles && $bag.has?(:THERMALGOGGLES)
  def nvg? = $PokemonGlobal&.mg_nvg && $bag.has?(:NIGHTVISIONGOGGLES)          # gafas de vision nocturna puestas
  def buried = $game_map.events.each_value.select { |e| (MINES.key?(e.name) || e.name == "Objeto enterrado") && e.character_name != "" }
  def mines = buried.select { |e| MINES.key?(e.name) }
  def at(x, y, list = mines) = list.find { |e| e.x == x && e.y == y }
  def gone(m) = ($game_self_switches[[$game_map.map_id, m.id, "A"]] = true; $game_map.need_refresh = true)

  def cone(m)
    c = m.list&.find { |cmd| cmd.code == 108 && cmd.parameters[0].start_with?("cono:") } or return []
    c.parameters[0][5..].split.map { |xy| xy.split(",").map(&:to_i) }
  end

  # al acabar cada paso: encima de uno o en su cono, andando, explota
  def stepped
    p = $game_player
    m = at(p.x, p.y) || mines.find { |e| cone(e).include?([p.x, p.y]) } or return
    return if $game_player.mg_crouching?
    MGMoveAnim.play(:EXPLOSION, m.id, m.x, m.y)
    $game_screen.start_shake(7, 14, 12); pbMGHurtParty(HIT)
    gone(m)
    pbMessage(_INTL("¡Había un {1} enterrado y ha usado Explosión! Tu equipo ha sufrido daños.", m.name))
  end

  # boton A delante o encima: un Voltorb localizado, combate (salvo si se pierde, ya no esta); un objeto visto, se coge
  def try_use
    return if !Input.trigger?(Input::USE) || $game_player.moving? || $game_system.map_interpreter.running? ||
              $game_temp.message_window_showing || $game_temp.in_menu || $game_player.mg_boxed? ||
              $game_temp.mg_item_frame == Graphics.frame_count                 # (en la caja, o la pulsacion que la quita: nada)
    p = $game_player
    list = buried.select { |e| MINES.key?(e.name) ? detector? || goggles? : goggles? }
    m = at(p.x, p.y, list) || at(p.x + (p.direction == 6 ? 1 : p.direction == 4 ? -1 : 0), p.y + (p.direction == 2 ? 1 : p.direction == 8 ? -1 : 0), list)
    return if !m
    return m.start if !MINES.key?(m.name)
    pbMessage(_INTL("¡No era una Poké Ball! ¡Era un {1} enterrado!", m.name))
    gone(m) if [1, 3, 4, 5].include?(WildBattle.start_core(Pokemon.new(*MINES[m.name])))   # (ganado, huido, capturado o los dos
                                                                                               #   debilitados: ya no esta)
  end

  # visibles solo con las gafas; con ellas, la vision termica: el mapa apagado y rojizo, y lo que da calor (Snake, los
  # guardias, lo enterrado) casi rojo del todo (Sprite_Character, abajo)
  THERMAL = Tone.new(20, -75, -85, 190)
  NIGHT = Tone.new(-40, 70, -60, 255)                                  # vision nocturna: todo en verde, sin color
  HOT = Color.new(255, 60, 30, 175)
  def hot?(ch) = ch.is_a?(Game_Player) || (ch.is_a?(Game_Event) && (MINES.key?(ch.name) || %w[Objeto\ enterrado Ninja Wolf Inteleon\ de\ Wolf].include?(ch.name) || ch.mg_guard?))

  def update
    try_use
    on = goggles?
    buried.each { |m| m.opacity = on ? 255 : 0 }
    f = on ? THERMAL : nvg? ? NIGHT : nil
    return if !f
    t = $game_screen.tone                                              # (encima del tono de la pantalla: los fundidos siguen)
    Spriteset_Map.viewport.tone = Tone.new((t.red + f.red).clamp(-255, 255), (t.green + f.green).clamp(-255, 255),
                                           (t.blue + f.blue).clamp(-255, 255), [t.gray + f.gray, 255].min)
  end
end

class Sprite_Character
  alias __mg_thermal_update update unless method_defined?(:__mg_thermal_update) || private_method_defined?(:__mg_thermal_update)
  def update
    __mg_thermal_update
    hot = @character && MGMines.goggles? && MGMines.hot?(@character)
    if hot then self.color = MGMines::HOT; @mg_hot = true
    elsif @mg_hot then self.color = Color.new(0, 0, 0, 0); @mg_hot = false
    end
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_goggles                                            # gafas termicas puestas
  attr_accessor :mg_nvg                                                # gafas de vision nocturna puestas
  attr_accessor :mg_mask                                               # mascara de gas puesta (almacen.rb: MGO2)
  attr_accessor :mg_scarf                                              # el Pañuelo de Wolf puesto (los Mightyena: sigilo.rb, MGGuard.friend?)
  attr_accessor :mg_pal                                                # la Llave PAL en la mano (solo asi le afecta la temperatura: pal.rb)
end

EventHandlers.add(:on_player_step_taken, :mg_mines, proc { MGMines.stepped })

class Scene_Map
  alias __mg_mines_update_spritesets updateSpritesets unless method_defined?(:__mg_mines_update_spritesets) || private_method_defined?(:__mg_mines_update_spritesets)
  def updateSpritesets(*args)
    __mg_mines_update_spritesets(*args)
    MGMines.update
  end
end

# las gafas (termicas o de vision nocturna; unas u otras, no las dos) y la mascara de gas: se ponen y se quitan desde la mochila o con Select
def pbMGWear(attr, on_msg, off_msg, other = nil)
  g = $PokemonGlobal; on = !g.send(attr); g.send("#{attr}=", on); g.send("#{other}=", false) if other && on
  pbSEPlay("MGS item equip")
  pbMessage(on ? on_msg : off_msg)
  true
end
# se quita las gafas que lleve puestas (antes de un combate de jefe, p. ej. contra Mantis)
def pbMGTakeOffGoggles
  g = $PokemonGlobal; return if !g.mg_goggles && !g.mg_nvg
  g.mg_goggles = g.mg_nvg = false
  pbSEPlay("MGS item equip")                                     # (sin mensaje: basta el sonido)
end
[:THERMALGOGGLES, :NIGHTVISIONGOGGLES, :GASMASK].each { |it| ItemHandlers::UseFromBag.add(it, proc { |_item| next 2 }) }
ItemHandlers::UseInField.add(:THERMALGOGGLES, proc { |_item|
  next pbMGWear(:mg_goggles, _INTL("Snake se ha puesto las gafas térmicas."), _INTL("Snake se ha quitado las gafas térmicas."), :mg_nvg)
})
ItemHandlers::UseInField.add(:NIGHTVISIONGOGGLES, proc { |_item|
  next pbMGWear(:mg_nvg, _INTL("Snake se ha puesto las gafas de visión nocturna."), _INTL("Snake se ha quitado las gafas de visión nocturna."), :mg_goggles)
})
ItemHandlers::UseInField.add(:GASMASK, proc { |_item|
  next pbMGWear(:mg_mask, _INTL("Snake se ha puesto la máscara de gas."), _INTL("Snake se ha quitado la máscara de gas."))
})
%i[PALKEY PALKEY_COLD PALKEY_HOT].each do |it|                         # la Llave PAL: se saca y se guarda (MGS1: solo equipada cambia de forma)
  ItemHandlers::UseFromBag.add(it, proc { |_item| next 2 })
  ItemHandlers::UseInField.add(it, proc { |_item|
    next pbMGWear(:mg_pal, _INTL("Snake ha sacado la Llave PAL."), _INTL("Snake ha guardado la Llave PAL."))
  })
end
ItemHandlers::UseInField.add(:WOLFSCARF, proc { |_item|
  next pbMGWear(:mg_scarf, _INTL("Snake se ha puesto el pañuelo de Wolf."), _INTL("Snake se ha quitado el pañuelo de Wolf."))
})
