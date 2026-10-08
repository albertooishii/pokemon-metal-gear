#===============================================================================
# Pokemon Metal Gear: efectos de sonido de MGS1 (PS1) en lugar de algunos de Essentials.
#   Usar un objeto que cura (raciones...) -> "MGS item used"
#   Asignar un objeto a un boton o darselo a un Pokemon -> "MGS item equip"
#===============================================================================
module MGSounds
  REPLACE = { "Use item in party" => "MGS item used" }
end

alias __mg_sounds_pbSEPlay pbSEPlay unless Object.private_method_defined?(:__mg_sounds_pbSEPlay) || Object.method_defined?(:__mg_sounds_pbSEPlay)
def pbSEPlay(param, volume = nil, pitch = nil)
  param = MGSounds::REPLACE[param] || param if param.is_a?(String)
  __mg_sounds_pbSEPlay(param, volume, pitch)
end

class PokemonBag
  alias __mg_sounds_register register unless method_defined?(:__mg_sounds_register) || private_method_defined?(:__mg_sounds_register)
  def register(item)
    pbSEPlay("MGS item equip") if !registered?(item)
    __mg_sounds_register(item)
  end
end

alias __mg_sounds_pbGiveItemToPokemon pbGiveItemToPokemon unless Object.private_method_defined?(:__mg_sounds_pbGiveItemToPokemon) || Object.method_defined?(:__mg_sounds_pbGiveItemToPokemon)
def pbGiveItemToPokemon(item, pkmn, *args)
  ret = __mg_sounds_pbGiveItemToPokemon(item, pkmn, *args)
  pbSEPlay("MGS item equip") if ret
  ret
end
