#===============================================================================
# Pokemon Metal Gear: combates contra un Pokemon dominante (como los de Alola), con el plugin [DBK] SOS Battles de Lucidious89: su aura
# (le sube las caracteristicas), no se puede huir ni capturarlo, y llama a sus aliados, que entran a mitad del combate (calls: su especie;
# llegan unos niveles por debajo). Con hp_level > 1 (los PS multiplicados del DBK) lleva la barra de jefe arriba (batalla_info.rb).
# Las llamadas de los salvajes de todo el juego siguen apagadas (el interruptor de su plugin, Settings::SOS_CALL_SWITCH, no se usa): solo
# hay llamadas aqui. Con partner ([tipo, version] de un entrenador), a tu lado (2 contra 1, y crece con los que llegan).
#   MGTotem.start(:LYCANROC, 27, form: 1, hp_level: 2, calls: :ROCKRUFF, partner: [:MERYLCUEVA, "Silverburgh"]) -> true si se gana (como WildBattle.start)
# El Lycanroc nocturno de la Cueva, que acosa a Meryl y a los cachorros: tools/cueva_events.rb
#===============================================================================
module MGTotem
  module_function

  def start(species, level, form: 0, hp_level: 2, calls: nil, partner: nil)
    pk = Pokemon.new(species, level); pk.form = form; pk.hp_level = hp_level; pk.shiny = false; pk.calc_stats; pk.heal
    pbRegisterPartner(*partner) if partner
    setBattleRule(partner ? "2v1" : "1v1")
    setBattleRule("totemBattle", true)                                  # (su aura: todas sus caracteristicas, +1)
    (setBattleRule("setSOSPokemon", calls); setBattleRule("addSOSPokemon", calls)) if calls
    WildBattle.start(pk)
  ensure
    pbDeregisterPartner if partner
  end
end
