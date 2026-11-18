#===============================================================================
# Pokemon Metal Gear: Pokemon salvajes solo en parte de un mapa (como una cueva, pero no en todo el mapa): ZONES dice las
# casillas donde salen; y en los mapas de VISIBLE, los salvajes se ven siempre por el mapa (plugin VOE). P. ej. la Armeria (B2): solo en los pasillos de la zona sur, la abandonada (no en la sala de Ocelot).
#===============================================================================
module MGWild
  ZONES = { 89 => ->(x, y) { !(x.between?(9, 30) && y.between?(3, 13)) && x < 38 },   # mapa => donde hay encuentros (Armeria: la zona sur,
            110 => ->(_x, _y) { !MGWolfHunt.active? },                        #   sin la sala de Ocelot: como la sala de un lider; el campo
            115 => ->(_x, _y) { $PokemonGlobal.bridge == 0 },                 #   nevado, no mientras se caza a Wolf; el alto horno, solo en
            118 => ->(_x, _y) { false },                                      #   el suelo, no en las pasarelas; el pozo del montacargas y su
            120 => ->(_x, _y) { false },                                      #   piso 3, nunca asi: sus cuervos llegan volando, MGCargo.crows;
            123 => ->(_x, y) { $game_switches[243] && y.between?(20, 29) } }  #   el laboratorio secreto, solo en la sala de investigacion: los Ditto,
                                                                             #   tras el del escaner, para no confundirlos con el que te sigue)
  def self.allowed?(x = $game_player.x, y = $game_player.y) = (z = ZONES[$game_map.map_id]).nil? || z.call(x, y)

  VISIBLE = [82, 83, 87, 98, 106, 108, 109, 115, 123, 124, 126]                   # (los conductos: Rattata, Ekans, Grimer, Zubat; la Cueva; los pisos, la planta
                                                                             #   baja y el pasillo de la Torre B; el alto horno; el laboratorio secreto; el Pasaje subterraneo y la base de REX)
  def self.visible? = VISIBLE.include?($game_map.map_id)

  FORMS = { 110 => { VULPIX: 1 } }                                           # mapa => especies que salen en otra forma (el campo nevado:
  #                                                                          Vulpix de Alola; Essentials solo da la regional a los huevos)
  DUST = [98]                                                                # (mapas donde los salvajes de tierra se ven como la nube de polvo de
end                                                                          #  las cuevas de B/N: Characters/polvo_cueva, tools/cueva_kit.py; los
                                                                             #  voladores, tal cual)
alias __mg_ow_sprite_filename ow_sprite_filename unless defined?(__mg_ow_sprite_filename)
def ow_sprite_filename(x, y, species, *rest)
  return "Graphics/Characters/polvo_cueva" if MGWild::DUST.include?($game_map.map_id) && !GameData::Species.get(species.to_sym).types.include?(:FLYING)
  __mg_ow_sprite_filename(x, y, species, *rest)
end

# fuera de sus zonas (ZONES), sin encuentros: ni al andar ni los que se ven por el mapa (VOE elige su casilla con otra comprobacion, la de
# la casilla: sin esto salian igual; los Ditto del laboratorio secreto antes de su puzle)
class PokemonEncounters
  alias __mg_zone_possible encounter_possible_here? unless method_defined?(:__mg_zone_possible)
  def encounter_possible_here? = MGWild.allowed? && __mg_zone_possible
  alias __mg_zone_possible_tile encounter_possible_here_on_tile? unless method_defined?(:__mg_zone_possible_tile)
  def encounter_possible_here_on_tile?(x, y) = MGWild.allowed?(x, y) && __mg_zone_possible_tile(x, y)
end

# fuera de esos mapas, los encuentros de siempre
alias __mg_voe_pbBattleOrSpawnOnStepTaken pbBattleOrSpawnOnStepTaken unless defined?(__mg_voe_pbBattleOrSpawnOnStepTaken)
def pbBattleOrSpawnOnStepTaken(repel_active) = !MGWild.visible? || __mg_voe_pbBattleOrSpawnOnStepTaken(repel_active)

# los que se ven por el mapa no salen dentro de la cabina de un ascensor (ascensor.rb: la planta baja de la Torre B) ni se meten en ella
alias __mg_voe_tile_possible pbTileIsPossible unless defined?(__mg_voe_tile_possible)
def pbTileIsPossible(x, y) = !MGElevator.inside?(x, y) && __mg_voe_tile_possible(x, y)

class Game_PokeEvent
  alias __mg_lift_passable passable? unless method_defined?(:__mg_lift_passable) || private_method_defined?(:__mg_lift_passable)
  def passable?(x, y, d, strict = false)
    return false if MGElevator.inside?(x + (d == 6 ? 1 : d == 4 ? -1 : 0), y + (d == 2 ? 1 : d == 8 ? -1 : 0))
    __mg_lift_passable(x, y, d, strict)
  end
end

# en su zona, en su forma (FORMS)
EventHandlers.add(:on_wild_pokemon_created, :mg_wild_forms,
  proc { |pkmn| (f = MGWild::FORMS.dig($game_map&.map_id, pkmn.species)) && (pkmn.form = f) })
