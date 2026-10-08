#===============================================================================
# Pokemon Metal Gear: Pokemon salvajes solo en parte de un mapa (como una cueva, pero no en todo el mapa): ZONES dice las
# casillas donde salen. P. ej. la Armeria (B2): solo en los pasillos de la zona sur, la abandonada (no en la sala de Ocelot).
#===============================================================================
module MGWild
  ZONES = { 89 => ->(x, y) { !(x.between?(9, 30) && y.between?(3, 13)) } }    # mapa => donde hay encuentros (Armeria: la zona sur,
                                                                              #   sin la sala de Ocelot: como la sala de un lider)
  def self.allowed? = (z = ZONES[$game_map.map_id]).nil? || z.call($game_player.x, $game_player.y)
end

class PokemonEncounters
  alias __mg_wild_possible encounter_possible_here? unless method_defined?(:__mg_wild_possible) || private_method_defined?(:__mg_wild_possible)
  def encounter_possible_here?
    MGWild.allowed? && __mg_wild_possible
  end
end
