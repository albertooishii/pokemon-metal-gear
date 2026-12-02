#===============================================================================
# Pokemon Metal Gear: el Kit de cria (objeto clave :INCUBATOR, en un maletin de la sala de nivel 6 del B2): hasta seis Huevos que no ocupan
# sitio en el equipo y eclosionan al andar, como en Pokemon GO, y una guarderia portatil para dos Pokemon (la de Essentials,
# $PokemonGlobal.day_care, que ya cuenta los pasos: si se llevan bien, dejan Huevos, que van a una capsula libre). Adaptado del plugin "Incubator" (Kyu, Clara, Turner, Bergium; referencias/incubadora/)
# a Essentials v21.1, en espanol y al estilo de Blanco/Negro: graficos de tools/incubadora.py (Graphics/UI/Incubadora/), el huevo de B/N
# del kit dentro de cada capsula (como en B/N, quieto y de vez en cuando un bote, mas a menudo cuanto menos le falta). Al conseguir un Huevo con la incubadora en la mochila, pregunta
# si se manda a ella (MGIncubator.offer); al eclosionar, si el Pokemon va al equipo o al PC.
#===============================================================================
module MGIncubator
  FOUND_CALL = ["Naomi: Snake, ¿eso que acabas de coger es un Kit de cría?",   # (al encontrarlo, en su maletin del B2: tools/almacen_b2_events.rb)
                "Snake: Eso pone en la caja.",
                "Naomi: Lleva seis cápsulas para Huevos: no ocupan sitio en tu equipo y eclosionan mientras caminas. Y una guardería portátil para dos Pokémon.",
                "Naomi: Si esos dos se llevan bien, acabarán dejando un Huevo. Y el Pokémon que nazca heredará cosas de sus padres... hasta movimientos.",
                "Snake: ¿Genes otra vez?",
                "Naomi: Siempre son los genes, Snake. Pero lo que haga cada uno con lo que hereda... eso ya es cosa suya.",
                "Campbell: Úselo con cabeza, Snake. Lo tiene en la mochila."]
  SLOTS = [[46, 46], [126, 46], [206, 46], [46, 158], [126, 158], [206, 158]]   # (esquina de cada hueco, de 72x104)
  UI = "Graphics/UI/Incubadora/"
  DAYCARE = [[24, 284], [292, 284]]                                       # (esquina de cada panel de la guarderia, de 196x88)
  BASE, SHADOW = Color.new(248, 248, 248), Color.new(40, 72, 68)
  module_function

  def day_care = $PokemonGlobal.day_care
  def found_call = (MGCodec.call(:campbell, "140.85"); FOUND_CALL.each { |l| pbMessage(_INTL(l)) }; MGCodec.close)

  # el Huevo que han dejado los de la guarderia: a una capsula libre o, si no hay, al equipo o al PC
  def collect_egg
    egg = day_care.generate_egg
    day_care.reset_egg_counters
    $PokemonGlobal.mg_egg_told = false
    return take(egg) if !eggs.include?(nil)
    eggs[eggs.index(nil)] = egg
    pbMessage(_INTL("Has metido el Huevo en una cápsula."))
  end

  def compat_text
    a, b = day_care.slots.map(&:pokemon)
    [_INTL("{1} y {2} prefieren jugar con otros Pokémon.", a.name, b.name), _INTL("{1} y {2} no se llevan muy bien.", a.name, b.name),
     _INTL("{1} y {2} se llevan bien.", a.name, b.name), _INTL("{1} y {2} se llevan muy bien.", a.name, b.name)][day_care.get_compatibility]
  end

  # un Pokemon del equipo, elegido en la pantalla del equipo (-1 si no)
  def choose_party(prompt)
    chosen = -1
    pbFadeOutIn do
      screen = PokemonPartyScreen.new(PokemonParty_Scene.new, $player.party)
      screen.pbStartScene(prompt, false)
      chosen = screen.pbChoosePokemon
      screen.pbEndScene
    end
    chosen
  end

  def eggs = ($PokemonGlobal.mg_eggs ||= [nil] * 6)
  def has? = $bag.has?(:INCUBATOR)

  # un Huevo recien conseguido: si se tiene la incubadora y hay hueco, se ofrece mandarlo a ella (true si va)
  def offer(egg)
    return false if !has? || !eggs.include?(nil) || !pbConfirmMessage(_INTL("¿Quieres meter el Huevo en el Kit de cría?"))
    eggs[eggs.index(nil)] = egg
    pbMessage(_INTL("Has metido el Huevo en el Kit de cría."))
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
      pbMessage(_INTL("¡Algo pasa en el Kit de cría!"))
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
      @dsel = Sprite.new(@vp); @dsel.bitmap = RPG::Cache.load_bitmap(UI, "daycare_sel"); @dsel.z = 4
      @degg = Sprite.new(@vp); @degg.bitmap = RPG::Cache.load_bitmap(UI, "egg_small"); @degg.z = 2
      @degg.x = (Graphics.width - @degg.bitmap.width) / 2; @degg.y = 328 - (@degg.bitmap.height / 2)
      @icons = DAYCARE.map { |x, y| s = PokemonIconSprite.new(nil, @vp); s.x = x + 6; s.y = y + 12; s.z = 2; s }
      @strip = RPG::Cache.load_bitmap(UI, "egg"); @frames = @strip.width / @strip.height
      @index = 0
      refresh
      loop do
        Graphics.update; Input.update; animate
        dir = [Input::RIGHT, Input::LEFT, Input::DOWN, Input::UP].find { |d| Input.trigger?(d) }
        if dir && (to = move(dir)) then @index = to; pbPlayCursorSE; refresh
        elsif Input.trigger?(Input::USE) then use; refresh
        elsif Input.trigger?(Input::BACK) then pbPlayCloseMenuSE; break
        end
      end
    ensure
      [@bg, @ov, @sel, @dsel, @degg, *@icons, *@eggs, *@caps].each { |s| s&.bitmap&.dispose if s == @ov; s&.dispose }
      @vp&.dispose
    end

    # el cursor: 0-5 las capsulas (dos filas de tres), 6 y 7 los paneles de la guarderia, debajo
    def move(dir)
      i = @index
      return { Input::RIGHT => (i == 6 ? 7 : nil), Input::LEFT => (i == 7 ? 6 : nil), Input::UP => (i == 6 ? 3 : 4) }[dir] if i >= 6
      case dir
      when Input::RIGHT then i % 3 < 2 ? i + 1 : nil
      when Input::LEFT  then i % 3 > 0 ? i - 1 : nil
      when Input::DOWN  then i < 3 ? i + 3 : (i == 3 ? 6 : 7)
      when Input::UP    then i >= 3 ? i - 3 : nil
      end
    end

    def use
      return use_daycare(@index - 6) if @index >= 6
      egg = MGIncubator.eggs[@index]
      if egg
        return if !pbConfirmMessage(_INTL("¿Quieres sacar este Huevo de la cápsula?"))
        MGIncubator.eggs[@index] = nil; MGIncubator.take(egg)
        return
      end
      choices = $player.party.each_index.select { |i| $player.party[i].egg? }
      return pbMessage(_INTL("No llevas ningún Huevo en el equipo.")) if choices.empty?
      return if !pbConfirmMessage(_INTL("Esta cápsula está vacía. ¿Quieres meter un Huevo?"))
      chosen = MGIncubator.choose_party(_INTL("Elige un Huevo."))
      return if chosen < 0
      return pbMessage(_INTL("Eso no es un Huevo.")) if !$player.party[chosen].egg?
      MGIncubator.eggs[@index] = $player.party.delete_at(chosen)
    end

    def use_daycare(i)
      dc = MGIncubator.day_care; slot = dc[i]
      return MGIncubator.collect_egg if dc.egg_generated && pbConfirmMessage(_INTL("¡Han dejado un Huevo! ¿Quieres cogerlo?"))
      if slot.filled?
        pk = slot.pokemon
        return if !pbConfirmMessage(_INTL("¿Quieres sacar a {1} del Kit de cría?", pk.name))
        slot.reset; dc.reset_egg_counters; $PokemonGlobal.mg_egg_told = false
        return MGIncubator.take(pk)
      end
      return if !pbConfirmMessage(_INTL("¿Quieres dejar aquí un Pokémon?"))
      chosen = MGIncubator.choose_party(_INTL("Elige un Pokémon."))
      return if chosen < 0
      pk = $player.party[chosen]
      return pbMessage(_INTL("Los Huevos van en las cápsulas.")) if pk.egg?
      return pbMessage(_INTL("Es tu último Pokémon en condiciones de luchar.")) if pk.able? && $player.able_pokemon_count <= 1
      slot.deposit($player.party.delete_at(chosen)); dc.reset_egg_counters; $PokemonGlobal.mg_egg_told = false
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
      @icons.each(&:update)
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
      dc = MGIncubator.day_care
      DAYCARE.each_with_index do |(x, y), i|                           # (la guarderia: cada Pokemon con su nombre, nivel y sexo)
        pk = dc[i].pokemon; @icons[i].pokemon = pk
        next pos << [_INTL("Vacío"), x + 98, y + 32, :center, BASE, SHADOW] if !pk
        pos << [pk.name, x + 74, y + 18, :left, BASE, SHADOW] << [_INTL("Nv. {1}", pk.level), x + 74, y + 48, :left, BASE, SHADOW]
        pos << ["♂", x + 172, y + 18, :left, Color.new(140, 190, 230), SHADOW] if pk.male?
        pos << ["♀", x + 172, y + 18, :left, Color.new(230, 150, 170), SHADOW] if pk.female?
      end
      @degg.visible = dc.egg_generated
      @sel.visible = @index < 6; @dsel.visible = @index >= 6
      if @index >= 6
        x, y = DAYCARE[@index - 6]; @dsel.x = x - 4; @dsel.y = y - 4
        text = if dc.egg_generated then MGKeys.text(_INTL("¡Han dejado un Huevo! Pulsa [el A] para cogerlo."))
               elsif dc.count == 2 then MGIncubator.compat_text
               elsif dc[@index - 6].filled? then _INTL("{1} está solo. Deja otro Pokémon para que tenga compañía.", dc[@index - 6].pokemon.name)
               else MGKeys.text(_INTL("Hueco vacío. Pulsa [el A] para dejar un Pokémon."))
               end
        drawFormattedTextEx(b, 302, 62, 150, text, BASE, SHADOW, 24)
        return pbDrawTextPositions(b, pos)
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
        drawFormattedTextEx(b, 302, 62, 150, MGKeys.text(_INTL("Cápsula vacía. Pulsa [el A] para meter un Huevo.")), BASE, SHADOW, 24)
      end
      pbDrawTextPositions(b, pos)
      animate
    end
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_eggs                                                 # los Huevos del Kit de cria (6 capsulas)
  attr_accessor :mg_egg_told                                             # ya se ha avisado del Huevo de la guarderia
end

EventHandlers.add(:on_player_step_taken, :mg_incubator, proc { MGIncubator.step if $PokemonGlobal.mg_eggs&.any? })
# la guarderia del kit ha dejado un Huevo (Essentials lo decide al andar): se avisa una vez, fuera de las escenas
EventHandlers.add(:on_player_step_taken, :mg_kit_egg,
  proc {
    next if !MGIncubator.day_care.egg_generated || $PokemonGlobal.mg_egg_told || $game_system.map_interpreter.running? || $game_player.move_route_forcing
    $PokemonGlobal.mg_egg_told = true
    pbMessage(_INTL("¡Han dejado un Huevo en el Kit de cría!"))
  }
)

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
