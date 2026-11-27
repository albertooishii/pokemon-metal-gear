#===============================================================================
# Pokemon Metal Gear: combates contra un Pokemon dominante (como los de Alola), con el plugin [DBK] SOS Battles de Lucidious89: su aura
# (le sube las caracteristicas), no se puede huir ni capturarlo, y llama a sus aliados, que entran a mitad del combate (calls: su especie;
# llegan unos niveles por debajo). Con hp_level > 1 (los PS multiplicados del DBK) lleva la barra de jefe arriba (batalla_info.rb).
# Las llamadas de los salvajes de todo el juego siguen apagadas (el interruptor de su plugin, Settings::SOS_CALL_SWITCH, no se usa): solo
# hay llamadas aqui. Con partner ([tipo, version] de un entrenador), a tu lado (2 contra 1, y crece con los que llegan).
#   MGTotem.start(:LYCANROC, 27, form: 1, hp_level: 2, calls: :ROCKRUFF, partner: [:MERYLCUEVA, "Silverburgh"]) -> true si se gana (como WildBattle.start)
# El Lycanroc nocturno de la Cueva, que acosa a Meryl y a los cachorros: tools/cueva_events.rb
# En combate, el dominante sale mas grande (como en Sol y Luna): x1,5, sobre su sprite a x2 -> cada pixel de su arte, un bloque entero de
# 3x3 (nitido, sin emborronar), creciendo hacia arriba desde sus pies; su sombra le sigue sola (Animated Pokemon System), y sin su plataforma (el autor)
#===============================================================================
module MGTotem
  ZOOM = 1.5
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

class Battle::Scene::BattlerSprite
  def mg_totem? = @battler.respond_to?(:totemBattler) && @battler.totemBattler && !@substitute
  alias __mg_totem_pbSetPosition pbSetPosition unless method_defined?(:__mg_totem_pbSetPosition)
  def pbSetPosition
    __mg_totem_pbSetPosition
    self.zoom_x = self.zoom_y = MGTotem::ZOOM if mg_totem?
  end
  alias __mg_totem_update update unless method_defined?(:__mg_totem_update)
  def update(*args)                                                    # (y en cada fotograma: la entrada del combate le pone el zoom a 1)
    __mg_totem_update(*args)
    self.zoom_x = self.zoom_y = MGTotem::ZOOM if mg_totem?
  end
end

class Battle::Scene
  alias __mg_totem_pbCreateBackdropSprites pbCreateBackdropSprites unless method_defined?(:__mg_totem_pbCreateBackdropSprites)
  def pbCreateBackdropSprites                                          # (el dominante, sin plataforma)
    __mg_totem_pbCreateBackdropSprites
    @sprites["base_1"].visible = false if @battle.respond_to?(:totemBattle) && @battle.totemBattle && @sprites["base_1"]
  end
end

