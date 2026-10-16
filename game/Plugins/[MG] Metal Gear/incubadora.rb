#===============================================================================
# Pokemon Metal Gear: la Incubadora (objeto clave, en un maletin de la sala de nivel 6 del B2): hasta seis Huevos que no ocupan sitio en
# el equipo y eclosionan al andar, como en Pokemon GO. Adaptado del plugin "Incubator" (Kyu, Clara, Turner, Bergium; referencias/incubadora/)
# a Essentials v21.1, en espanol y al estilo de Blanco/Negro: graficos de tools/incubadora.py (Graphics/UI/Incubadora/), el huevo de B/N
# del kit dentro de cada capsula (como en B/N, quieto y de vez en cuando un bote, mas a menudo cuanto menos le falta). Al conseguir un Huevo con la incubadora en la mochila, pregunta
# si se manda a ella (MGIncubator.offer); al eclosionar, si el Pokemon va al equipo o al PC.
#===============================================================================
module MGIncubator
  SLOTS = [[46, 46], [126, 46], [206, 46], [46, 158], [126, 158], [206, 158]]   # (esquina de cada hueco, de 72x104)
  UI = "Graphics/UI/Incubadora/"
  BASE, SHADOW = Color.new(248, 248, 248), Color.new(40, 72, 68)
  module_function

  def eggs = ($PokemonGlobal.mg_eggs ||= [nil] * 6)
  def has? = $bag.has?(:INCUBATOR)

  # un Huevo recien conseguido: si se tiene la incubadora y hay hueco, se ofrece mandarlo a ella (true si va)
  def offer(egg)
    return false if !has? || !eggs.include?(nil) || !pbConfirmMessage(_INTL("¿Quieres meter el Huevo en la Incubadora?"))
    eggs[eggs.index(nil)] = egg
    pbMessage(_INTL("Has metido el Huevo en la Incubadora."))
    true
  end

  def state(steps)
    return _INTL("Se oyen ruidos dentro. ¡Va a eclosionar muy pronto!") if steps < 1275
    return _INTL("Se mueve de vez en cuando. Puede que falte poco para que eclosione.") if steps < 2550
    return _INTL("¿Qué saldrá de este Huevo? Parece que aún le falta.") if steps < 10_200
    _INTL("Parece que este Huevo va a tardar mucho en eclosionar.")
  end

  # un paso: a cada Huevo le falta uno menos (dos con una habilidad que lo acelere en el equipo); al llegar a cero, eclosiona
  def step
    fast = $player.pokemon_party.any? { |pk| pk.ability&.has_flag?("FasterEggHatching") }
    eggs.each_with_index do |egg, i|
      next if !egg || egg.steps_to_hatch <= 0
      egg.steps_to_hatch -= fast ? 2 : 1
      next if egg.steps_to_hatch > 0
      egg.steps_to_hatch = 0
      eggs[i] = nil
      pbMessage(_INTL("¡Algo pasa en la Incubadora!"))
      pbHatch(egg)
      take(egg)
    end
  end

  # el Pokemon (o el Huevo sacado a mano) va al equipo o al PC
  def take(pk)
    if !$player.party_full? && pbConfirmMessage(_INTL("¿Quieres llevar a {1} en tu equipo?", pk.name))
      $player.party.push(pk)
    else
      pbStorePokemon(pk)
    end
  end

  def open = pbFadeOutIn(99_999) { Scene.new.main }

  class Scene
    def main
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 99_999
      @bg = Sprite.new(@vp); @bg.bitmap = RPG::Cache.load_bitmap(UI, "incubator_bg")
      @ov = Sprite.new(@vp); @ov.bitmap = Bitmap.new(Graphics.width, Graphics.height); @ov.z = 3; pbSetSystemFont(@ov.bitmap)
      @eggs = Array.new(6) { s = Sprite.new(@vp); s.z = 1; s }
      @caps = SLOTS.map { |x, y| s = Sprite.new(@vp); s.bitmap = RPG::Cache.load_bitmap(UI, "capsule"); s.z = 2; s.x = x + 36 - (s.bitmap.width / 2); s.y = y + 52 - (s.bitmap.height / 2); s }
      @sel = Sprite.new(@vp); @sel.bitmap = RPG::Cache.load_bitmap(UI, "selection"); @sel.z = 4
      @strip = RPG::Cache.load_bitmap(UI, "egg"); @frames = @strip.width / @strip.height
      @index = 0; @t0 = System.uptime
      refresh
      loop do
        Graphics.update; Input.update; animate
        if Input.trigger?(Input::RIGHT) && @index % 3 < 2 then @index += 1; pbPlayCursorSE; refresh
        elsif Input.trigger?(Input::LEFT) && @index % 3 > 0 then @index -= 1; pbPlayCursorSE; refresh
        elsif Input.trigger?(Input::DOWN) && @index < 3 then @index += 3; pbPlayCursorSE; refresh
        elsif Input.trigger?(Input::UP) && @index >= 3 then @index -= 3; pbPlayCursorSE; refresh
        elsif Input.trigger?(Input::USE) then use; refresh
        elsif Input.trigger?(Input::BACK) then pbPlayCloseMenuSE; break
        end
      end
    ensure
      [@bg, @ov, @sel, *@eggs, *@caps].each { |s| s&.bitmap&.dispose if s == @ov; s&.dispose }
      @vp&.dispose
    end

    def use
      egg = MGIncubator.eggs[@index]
      if egg
        return if !pbConfirmMessage(_INTL("¿Quieres sacar este Huevo de la Incubadora?"))
        MGIncubator.eggs[@index] = nil; MGIncubator.take(egg)
        return
      end
      choices = $player.party.each_index.select { |i| $player.party[i].egg? }
      return pbMessage(_INTL("No llevas ningún Huevo en el equipo.")) if choices.empty?
      return if !pbConfirmMessage(_INTL("Esta cápsula está vacía. ¿Quieres meter un Huevo?"))
      chosen = -1
      pbFadeOutIn do
        screen = PokemonPartyScreen.new(PokemonParty_Scene.new, $player.party)
        screen.pbStartScene(_INTL("Elige un Huevo."), false)
        chosen = screen.pbChoosePokemon
        screen.pbEndScene
      end
      return if chosen < 0
      return pbMessage(_INTL("Eso no es un Huevo.")) if !$player.party[chosen].egg?
      MGIncubator.eggs[@index] = $player.party.delete_at(chosen)
    end

    # como en Blanco/Negro: quieto, y de vez en cuando un bote (los 25 fotogramas seguidos), mas a menudo cuanto menos le falta
    FRAME = 0.04
    def gap(steps) = steps < 1275 ? rand(0.8..1.5) : steps < 2550 ? rand(2.0..3.5) : steps < 10_200 ? rand(4.0..6.0) : rand(6.0..9.0)

    def animate
      @hop ||= []; now = System.uptime
      MGIncubator.eggs.each_with_index do |egg, i|
        s = @eggs[i]; next s.visible = false if !egg
        @hop[i] ||= now + rand(0.3..gap(egg.steps_to_hatch))           # (cada uno a su ritmo)
        k = ((now - @hop[i]) / FRAME).to_i
        if k >= @frames then @hop[i] = now + gap(egg.steps_to_hatch); k = 0 end
        k = 0 if k < 0
        s.src_rect.set(k * @strip.height, 0, @strip.height, @strip.height)
      end
    end

    def refresh
      b = @ov.bitmap; b.clear
      w = b.text_size(GameData::Item.get(:INCUBATOR).name).width
      b.blt(24, 6, RPG::Cache.load_bitmap(UI, "namebar"), Rect.new(0, 0, w + 16, 36))
      b.blt(40 + w, 6, RPG::Cache.load_bitmap(UI, "namebarend"), Rect.new(0, 0, 16, 36))
      pos = [[GameData::Item.get(:INCUBATOR).name, 40, 12, :left, BASE, SHADOW]]
      MGIncubator.eggs.each_with_index do |egg, i|
        s = @eggs[i]; x, y = SLOTS[i]
        s.visible = !egg.nil?; next if !egg
        s.bitmap = @strip; s.x = x + 36 - 47 - 26; s.y = @caps[i].y + 32 - 61 - 26   # (el centro del huevo, en el de la cupula)
      end
      x, y = SLOTS[@index]; @sel.x = x - 2; @sel.y = y - 2
      egg = MGIncubator.eggs[@index]
      if egg
        steps = egg.steps_to_hatch; max = egg.species_data.hatch_steps
        drawFormattedTextEx(b, 302, 62, 150, MGIncubator.state(steps), BASE, SHADOW, 24)
        pos << [_INTL("Pasos: {1}", steps), 302, 192, :left, BASE, SHADOW]
        done = max - steps
        b.blt(300, 218, RPG::Cache.load_bitmap(UI, "incubator_meter_bg"), Rect.new(0, 0, 156, 28))
        zone = done <= max * 0.2 ? 2 : done <= max * 0.6 ? 1 : 0
        b.blt(304, 218, RPG::Cache.load_bitmap(UI, "incubator_meter"), Rect.new(0, zone * 26, [(done * 148 / max) / 2 * 2, 2].max, 26))
        pos << ["#{[done * 100 / max, 99].min}%", 392, 224, :right, BASE, SHADOW]
      else
        drawFormattedTextEx(b, 302, 62, 150, _INTL("Cápsula vacía. Pulsa el botón A para meter un Huevo."), BASE, SHADOW, 24)
      end
      pbDrawTextPositions(b, pos)
      animate
    end
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_eggs                                                 # los Huevos de la incubadora (6 huecos)
end

EventHandlers.add(:on_player_step_taken, :mg_incubator, proc { MGIncubator.step if $PokemonGlobal.mg_eggs&.any? })

ItemHandlers::UseFromBag.add(:INCUBATOR, proc { |_item| MGIncubator.open; next 1 })
ItemHandlers::UseInField.add(:INCUBATOR, proc { |_item| MGIncubator.open; next 1 })

# al conseguir un Huevo (pbGenerateEgg de Essentials), se ofrece meterlo en la incubadora
alias __mg_incubator_pbGenerateEgg pbGenerateEgg unless defined?(__mg_incubator_pbGenerateEgg)
def pbGenerateEgg(pkmn, text = "")
  if MGIncubator.has? && MGIncubator.eggs.include?(nil)
    egg = pkmn.is_a?(Pokemon) ? pkmn : Pokemon.new(pkmn, Settings::EGG_LEVEL)
    egg.name = _INTL("Huevo"); egg.steps_to_hatch = egg.species_data.hatch_steps; egg.obtain_text = text; egg.calc_stats
    return true if MGIncubator.offer(egg)
  end
  __mg_incubator_pbGenerateEgg(pkmn, text)
end
