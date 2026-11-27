#===============================================================================
# Pokemon Metal Gear: combates contra un Pokemon dominante (como los de Alola), con el plugin [DBK] SOS Battles de Lucidious89: su aura
# (le sube las caracteristicas), no se puede huir ni capturarlo, y llama a sus aliados, que entran a mitad del combate (calls: su especie;
# llegan unos niveles por debajo). Con hp_level > 1 (los PS multiplicados del DBK) lleva la barra de jefe arriba (batalla_info.rb).
# Las llamadas de los salvajes de todo el juego siguen apagadas (el interruptor de su plugin, Settings::SOS_CALL_SWITCH, no se usa): solo
# hay llamadas aqui. Con partner ([tipo, version] de un entrenador), a tu lado (2 contra 1, y crece con los que llegan).
#   MGTotem.start(:LYCANROC, 27, form: 1, hp_level: 2, calls: :ROCKRUFF, partner: [:MERYLCUEVA, "Silverburgh"]) -> true si se gana (como WildBattle.start)
# El Lycanroc nocturno de la Cueva, que acosa a Meryl y a los cachorros: tools/cueva_events.rb
# En combate, el dominante sale mas grande (como en Sol y Luna) y sin su plataforma (el autor): MGBattleLook, abajo
#===============================================================================
module MGTotem
  module_function

  def start(species, level, form: 0, hp_level: 2, calls: nil, partner: nil)
    pk = Pokemon.new(species, level); pk.form = form; pk.hp_level = hp_level; pk.shiny = false; pk.calc_stats; pk.heal
    pbRegisterPartner(*partner) if partner
    setBattleRule(partner ? "2v1" : "1v1")
    setBattleRule("totemBattle", true)                                  # (su aura: todas sus caracteristicas, +1)
    (setBattleRule("setSOSPokemon", calls); setBattleRule("addSOSPokemon", calls)) if calls
    MGBattleLook.during(zoom: 1.5, hide_bases: [1]) { WildBattle.start(pk) }
  ensure
    pbDeregisterPartner if partner
  end
end

#===============================================================================
# El aspecto de un combate de jefe (los dominantes, MGTotem; los jefes maquina, MGMachineBoss en jefe_maquina.rb), solo mientras dura:
# - zoom: el jefe rival, mas grande (x1,5 sobre su sprite a x2: cada pixel de su arte, un bloque entero de 3x3, nitido), creciendo hacia
#   arriba desde sus pies; su sombra le sigue sola (Animated Pokemon System). Los que llama un dominante, no
# - hide_bases: las plataformas que se quitan (0, la tuya; 1, la del rival)
#===============================================================================
module MGBattleLook
  module_function

  def during(zoom: 1.0, hide_bases: [])
    @zoom, @hide = zoom, hide_bases
    yield
  ensure
    @zoom = @hide = nil
  end
  def zoom = @zoom
  def hide_bases = @hide || []
end

class Battle::Scene::BattlerSprite
  def mg_zoom                                                          # (el jefe: el dominante, o el unico rival del jefe maquina)
    z = MGBattleLook.zoom
    return nil if !z || z == 1 || @substitute || !@battler || !@battler.opposes?(0)
    totem = @battler.respond_to?(:totemBattler) && @battler.totemBattler
    (totem || !(@battler.battle.respond_to?(:totemBattle) && @battler.battle.totemBattle)) ? z : nil
  end
  alias __mg_look_pbSetPosition pbSetPosition unless method_defined?(:__mg_look_pbSetPosition)
  def pbSetPosition
    __mg_look_pbSetPosition
    (z = mg_zoom) && (self.zoom_x = self.zoom_y = z)
  end
  alias __mg_look_update update unless method_defined?(:__mg_look_update)
  def update(*args)                                                    # (y en cada fotograma: la entrada del combate le pone el zoom a 1)
    __mg_look_update(*args)
    (z = mg_zoom) && (self.zoom_x = self.zoom_y = z)
  end
end

class Battle::Scene
  alias __mg_look_pbCreateBackdropSprites pbCreateBackdropSprites unless method_defined?(:__mg_look_pbCreateBackdropSprites)
  def pbCreateBackdropSprites
    __mg_look_pbCreateBackdropSprites
    MGBattleLook.hide_bases.each { |side| @sprites["base_#{side}"]&.visible = false }
  end
end
