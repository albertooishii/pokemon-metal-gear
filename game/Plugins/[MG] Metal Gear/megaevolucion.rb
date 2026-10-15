#===============================================================================
# Pokemon Metal Gear: la megaevolucion. ArmsTech la investigaba como arma junto a Metal Gear; Otacon le da a Snake el aro prototipo
# (MEGARING) y la megapiedra de su inicial (una de las tres; en su charla del laboratorio, tools/lab_events.rb). El resto de megapiedras,
# en la tienda de Johnny (tienda.rb), tras esa charla. Los legendarios y singulares no se venden.
#===============================================================================
module MGMega
  STARTER_STONES = { LUCARIONITE: %i[RIOLU LUCARIO], TYRANITARITE: %i[LARVITAR PUPITAR TYRANITAR], CHANDELURITE: %i[LITWICK LAMPENT CHANDELURE] }
  NOT_SOLD = %i[MEWTWONITEX MEWTWONITEY LATIASITE LATIOSITE DIANCITE ZYGARDITE HEATRANITE DARKRANITE ZERAORITE MAGEARNITE]
  module_function

  # el inicial: el que se eligio en el submarino (intro); en partidas de antes, el de su familia que se recibio a nivel 5
  def starter_stone
    sp = $PokemonGlobal.mg_starter
    if !sp
      pbEachPokemon do |pk, _box|
        next if pk.obtain_level != 5 || !STARTER_STONES.values.flatten.include?(pk.species)
        sp = pk.species; break
      end
    end
    STARTER_STONES.find { |_, fam| fam.include?(sp) }&.first || :LUCARIONITE
  end

  # todas las megapiedras que vende Johnny (las del juego, menos las de legendarios y singulares)
  def shop_stones = GameData::Item.keys.select { |k| GameData::Item.get(k).is_mega_stone? && !NOT_SOLD.include?(k) }
end

class PokemonGlobalMetadata
  attr_accessor :mg_starter                                           # especie del inicial elegido (tools/intro.rb)
end
