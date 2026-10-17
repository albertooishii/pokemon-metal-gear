#===============================================================================
# Pokemon Metal Gear: Pokemon salvajes solo en parte de un mapa (como una cueva, pero no en todo el mapa): ZONES dice las
# casillas donde salen; y en los mapas de VISIBLE, los salvajes se ven por el mapa (plugin VOE) si la opcion "Ver salvajes" esta puesta. P. ej. la Armeria (B2): solo en los pasillos de la zona sur, la abandonada (no en la sala de Ocelot).
#===============================================================================
module MGWild
  ZONES = { 89 => ->(x, y) { !(x.between?(9, 30) && y.between?(3, 13)) } }    # mapa => donde hay encuentros (Armeria: la zona sur,
                                                                              #   sin la sala de Ocelot: como la sala de un lider)
  def self.allowed? = (z = ZONES[$game_map.map_id]).nil? || z.call($game_player.x, $game_player.y)

  VISIBLE = [82, 83, 87]                                                     # (los conductos: Rattata, Ekans, Grimer, Zubat)
  def self.visible? = VISIBLE.include?($game_map.map_id) && $PokemonSystem.mg_see_wild != 1
end

# fuera de esos mapas (o con la opcion quitada), los encuentros de siempre
alias __mg_voe_pbBattleOrSpawnOnStepTaken pbBattleOrSpawnOnStepTaken unless defined?(__mg_voe_pbBattleOrSpawnOnStepTaken)
def pbBattleOrSpawnOnStepTaken(repel_active) = !MGWild.visible? || __mg_voe_pbBattleOrSpawnOnStepTaken(repel_active)

class PokemonSystem
  attr_writer :mg_see_wild                                                   # 0: se ven (de serie), 1: no
  def mg_see_wild = @mg_see_wild || 0
end

MenuHandlers.add(:options_menu, :mg_see_wild, {
  "name"        => _INTL("Ver salvajes"),
  "order"       => 41,
  "type"        => EnumOption,
  "parameters"  => [_INTL("Sí"), _INTL("No")],
  "description" => _INTL("Si se ven los Pokémon salvajes por el mapa (en algunos lugares) o salen de golpe, como siempre."),
  "get_proc"    => proc { next $PokemonSystem.mg_see_wild },
  "set_proc"    => proc { |value, _scene| $PokemonSystem.mg_see_wild = value }
})

class PokemonEncounters
  alias __mg_wild_possible encounter_possible_here? unless method_defined?(:__mg_wild_possible) || private_method_defined?(:__mg_wild_possible)
  def encounter_possible_here?
    MGWild.allowed? && __mg_wild_possible
  end
end
