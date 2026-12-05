#===============================================================================
# Pokemon Metal Gear: Pokemon salvajes solo en parte de un mapa (como una cueva, pero no en todo el mapa): ZONES dice las
# casillas donde salen; y en los mapas de VISIBLE, los salvajes se ven siempre por el mapa (plugin VOE). P. ej. la Armeria (B2): solo en los pasillos de la zona sur, la abandonada (no en la sala de Ocelot).
#===============================================================================
module MGWild
  ZONES = { 89 => ->(x, y) { !(x.between?(9, 30) && y.between?(3, 13)) && x < 38 },   # mapa => donde hay encuentros (Armeria: la zona sur,
            95 => ->(x, y) { $game_switches[MGElectric::SW_OFF] && MGElectric.inside?(x, y) },   # sin la sala de Ocelot: como la sala de un lider; el
            110 => ->(_x, _y) { !MGWolfHunt.active? },                        #   almacen B2, en el pasillo electrificado, cuando se corta la corriente:
            115 => ->(_x, _y) { $PokemonGlobal.bridge == 0 },                 #   en vez de sus torretas, electrico.rb; el campo nevado, no mientras
            118 => ->(_x, _y) { false },                                      #   se caza a Wolf; el alto horno, solo en el suelo, no en las pasarelas;
            120 => ->(_x, _y) { false },                                      #   el pozo del montacargas y su piso 3, nunca asi: sus cuervos llegan
            123 => ->(_x, y) { $game_switches[250] && y.between?(20, 29) } }  #   volando, MGCargo.crows; el laboratorio secreto, solo en la sala de
                                                                             #   investigacion: los Ditto, cuando se escapan de sus tanques, tras lo de Mew)
  def self.allowed?(x = $game_player.x, y = $game_player.y) = (z = ZONES[$game_map.map_id]).nil? || z.call(x, y)

  VISIBLE = [82, 83, 87, 89, 95, 98, 106, 108, 109, 115, 123, 124, 126, 141]                   # (los conductos: Rattata, Ekans, Grimer, Zubat; la Armeria Sur, la de las interferencias; el pasillo electrificado del
                                                                             #   almacen B2; la Cueva; los pisos, la planta baja y el pasillo de la Torre B; el alto horno; el laboratorio secreto; el Pasaje subterraneo y la base de REX; los Ditto del crater de la isla Akun)
  # en el posjuego, sin soldados, los interiores con salvajes tambien los muestran por el mapa, repartidos por toda la sala y nunca
  # pegados unos a otros ni a Snake (el autor); los exteriores, como siempre
  POST_SW, SPREAD = 264, 3                                             # (el juego, acabado; las casillas minimas de separacion)
  POST_SKIP = [117, 118, 119, 120, 121, 123, 137, 138, 139, 140, 141]  # (como estan: el montacargas, con sus cuervos; el laboratorio secreto,
  #                                                                      con sus Ditto; y la isla Akun; el autor)
  def self.post_interior?
    return false if !$game_switches || !$game_switches[POST_SW] || POST_SKIP.include?($game_map.map_id)
    return false if GameData::MapMetadata.try_get($game_map.map_id)&.outdoor_map
    !!$PokemonEncounters && ($PokemonEncounters.has_land_encounters? || $PokemonEncounters.has_cave_encounters?)
  end
  def self.visible? = VISIBLE.include?($game_map.map_id) || post_interior?
  def self.spread_tile                                                 # (una casilla al azar de la sala, lejos de Snake y de los demas)
    20.times do
      x, y = rand($game_map.width), rand($game_map.height)
      next if (x - $game_player.x).abs + (y - $game_player.y).abs < SPREAD
      next if $game_map.events.values.any? { |e| e.is_a?(Game_PokeEvent) && (e.x - x).abs + (e.y - y).abs < SPREAD }
      return [x, y] if pbTileIsPossible(x, y)
    end
    nil
  end

  MUK_FORM = proc { MGWild.stage >= 10 ? [0, 1].sample : 0 }               # (en el posjuego, los dos Muk)
  FORMS = { 110 => { VULPIX: 1, NINETALES: 1, SANDSHREW: 1, SANDSLASH: 1 },   # mapa => especies que salen en otra forma (el campo nevado: los
            124 => { GRIMER: 1, MUK: MUK_FORM },                             #   de Alola; Essentials solo da la regional a los huevos; el Pasaje y
            126 => { GRIMER: 1, MUK: MUK_FORM } }                            #   la base de REX: Grimer de Alola y, en el posjuego, Muk de las dos)

  # los salvajes, por etapas de la historia (el autor, docs/diseno_pendiente.md, seccion 3): cada zona sale al llegar con sus especies y gana
  # alguna tras los jefes siguientes; en el posjuego, todas las de su tema, a nivel 50-60. La etapa = los jefes vencidos (estos interruptores:
  # Ocelot, el tanque, el Ninja, Mantis, Wolf en el Pasillo, el Hind, Wolf en el campo nevado, Raven, Liquid y el posjuego) = la version de
  # encuentros de Essentials; sus tablas, tools/pbs.rb ([mapa,etapa]); cada mapa usa la mas alta que ya tenga desbloqueada (abajo)
  STAGE_SWITCHES = [131, 133, 169, 172, 187, 227, 230, 236, 262, 264]
  def self.stage = STAGE_SWITCHES.count { |sw| $game_switches && $game_switches[sw] }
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
  def encounter_possible_here? = (!MGCamo.on? || MGWild.visible?) && MGWild.allowed? && __mg_zone_possible   # (el camuflaje optico, como un
  #   repelente: quita los que no se ven, los de la hierba alta; los que se ven por el mapa, no: el autor; objetos.rb)
  alias __mg_zone_possible_tile encounter_possible_here_on_tile? unless method_defined?(:__mg_zone_possible_tile)
  def encounter_possible_here_on_tile?(x, y) = (!MGCamo.on? || MGWild.visible?) && MGWild.allowed?(x, y) && __mg_zone_possible_tile(x, y)
end

# donde aparecen: en los interiores del posjuego, por toda la sala (MGWild.spread_tile); en los demas, cerca de Snake, como siempre
alias __mg_spread_choose_tile pbChooseTileOnStepTaken unless defined?(__mg_spread_choose_tile)
def pbChooseTileOnStepTaken = MGWild.post_interior? ? MGWild.spread_tile : __mg_spread_choose_tile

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
  proc { |pkmn| (f = MGWild::FORMS.dig($game_map&.map_id, pkmn.species)) && (pkmn.form = (f.is_a?(Proc) ? f.call : f)) })

# la etapa de la historia, como version de encuentros (al montar los de cada mapa), y la tabla mas alta ya desbloqueada de ese mapa
class PokemonEncounters
  alias __mg_stage_setup setup unless method_defined?(:__mg_stage_setup)
  def setup(map_id)
    $PokemonGlobal.encounter_version = MGWild.stage if $PokemonGlobal
    __mg_stage_setup(map_id)
  end
end
module GameData
  class Encounter
    class << self
      alias __mg_stage_get get unless method_defined?(:__mg_stage_get)
      def get(map_id, map_version = 0)
        v = map_version.to_i
        v -= 1 while v > 0 && !self::DATA.has_key?(:"#{map_id}_#{v}")
        __mg_stage_get(map_id, v)
      end
    end
  end
end
