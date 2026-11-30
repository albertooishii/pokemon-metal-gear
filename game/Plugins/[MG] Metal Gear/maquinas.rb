#===============================================================================
# Las dos maquinas de Otacon en la salita de su laboratorio (el autor; el dibujo, tools/maquinas_lab.py; los eventos, tools/lab_events.rb;
# Otacon las explica en su escena del laboratorio): se usan mirando hacia ellas desde la casilla de delante, y funcionan solas.
#   - MGFossil.use: revive un fosil de la mochila (los de Galar, de dos en dos, como en Espada y Escudo) en su Pokemon, a nivel LEVEL.
#   - MGForms.use: cambia la forma de un Pokemon del equipo entre las de adorno (Rotom, Vivillon, Furfrou...) y entre la normal y las
#     regionales (Alola, Galar, Hisui, Paldea). Nunca las de combate ni las de leyenda.
#===============================================================================
module MGFossil
  FOSSILS = { HELIXFOSSIL: :OMANYTE, DOMEFOSSIL: :KABUTO, OLDAMBER: :AERODACTYL, ROOTFOSSIL: :LILEEP, CLAWFOSSIL: :ANORITH,
              SKULLFOSSIL: :CRANIDOS, ARMORFOSSIL: :SHIELDON, COVERFOSSIL: :TIRTOUGA, PLUMEFOSSIL: :ARCHEN, JAWFOSSIL: :TYRUNT,
              SAILFOSSIL: :AMAURA }
  HALVES = { %i[FOSSILIZEDBIRD FOSSILIZEDDRAKE] => :DRACOZOLT, %i[FOSSILIZEDBIRD FOSSILIZEDDINO] => :ARCTOZOLT,
             %i[FOSSILIZEDFISH FOSSILIZEDDRAKE] => :DRACOVISH, %i[FOSSILIZEDFISH FOSSILIZEDDINO] => :ARCTOVISH }
  LEVEL = 20
  module_function

  def choices = FOSSILS.filter_map { |it, sp| [[it], sp] if $bag.has?(it) } + HALVES.filter_map { |its, sp| [its, sp] if its.all? { |i| $bag.has?(i) } }

  def use
    return if $game_player.direction != 8
    opts = choices
    return pbMessage(_INTL("La máquina de revivir fósiles de Otacon. No tienes ningún fósil.")) if opts.empty?
    names = opts.map { |its, _| its.map { |i| GameData::Item.get(i).name }.join(" + ") }
    c = pbMessage(_INTL("La máquina de revivir fósiles de Otacon. ¿Cuál metes?"), names + [_INTL("Nada")], opts.length + 1)
    return if c < 0 || c >= opts.length
    its, sp = opts[c]
    return pbMessage(_INTL("No te queda sitio para más Pokémon.")) if pbBoxesFull?
    its.each { |i| $bag.remove(i) }
    pbSEPlay("PC access")
    pbMessage(_INTL("La máquina zumba y el líquido del cilindro burbujea...\\wt[20] ¡El fósil ha vuelto a la vida!"))
    $stats.revived_fossil_count += 1
    pbAddPokemon(sp, LEVEL)
  end
end

module MGForms
  REGIONAL = /Alolan|Galarian|Hisuian|Paldean/
  COSMETIC = %i[UNOWN BURMY SHELLOS GASTRODON ROTOM BASCULIN DEERLING SAWSBUCK VIVILLON FLABEBE FLOETTE FLORGES FURFROU ORICORIO
                ALCREMIE TOXTRICITY SQUAWKABILLY TATSUGIRI DUDUNSPARCE MAUSHOLD]
  SKIP = /Mega|Gigantamax|Gigamax|Eternal|Primal|Zen|Busted|Crowned|Origin|Therian|Totem|Partner|Starter|Cap/   # (las de combate y las
  module_function                                                                                                #   de leyenda)

  def forms(pkmn)                                                        # [forma, su nombre] a las que puede pasar (la suya incluida)
    all = []
    GameData::Species.each { |d| all << d if d.species == pkmn.species && !d.real_form_name.to_s[SKIP] }
    regional = all.any? { |d| d.real_form_name.to_s[REGIONAL] }
    return [] if !COSMETIC.include?(pkmn.species) && !regional
    all.select! { |d| d.form == 0 || d.real_form_name.to_s[REGIONAL] } if !COSMETIC.include?(pkmn.species)
    all.map { |d| [d.form, d.form == 0 && d.form_name.to_s.empty? ? _INTL("Normal") : d.form_name] }
  end

  def use
    return if $game_player.direction != 8
    pbMessage(_INTL("La máquina de formas de Otacon. ¿A qué Pokémon le cambias la forma?"))
    pbChoosePokemon(1, 2, proc { |pk| !pk.egg? && forms(pk).length > 1 })
    return if pbGet(1) < 0
    pkmn = $player.party[pbGet(1)]
    opts = forms(pkmn).reject { |f, _| f == pkmn.form }
    c = pbMessage(_INTL("¿Qué forma quieres para {1}?", pkmn.name), opts.map(&:last) + [_INTL("Nada")], opts.length + 1)
    return if c < 0 || c >= opts.length
    pbSEPlay("PC access")
    pkmn.form = opts[c][0]; pkmn.calc_stats
    $player.pokedex.register(pkmn)
    pbMessage(_INTL("El escáner barre a {1}... ¡Ha cambiado de forma!", pkmn.name))
  end
end
