#===============================================================================
# Pokemon Metal Gear: el laboratorio secreto de Mew (mapa 123; sus eventos, tools/lab_secreto_events.rb; docs/diseno_pendiente.md, sec. 4).
#   MGLab.code?   -> la consola del tanque de Mew pide el codigo (cuatro cifras): true si es el bueno, 1972 (el ano de Les Enfants
#                    Terribles, del diario 3)
#   MGLab.battle  -> el combate con Mew (nivel 50, sin huida): si se atrapa, su interruptor (SW_MEW: el tanque, vacio); si se le
#                    debilita sin atraparlo, vuelve a su tanque (se puede volver a intentar)
#   MGLab.mewtwo? -> Mewtwo en el equipo (la puerta de las megapiedras)
#===============================================================================
module MGLab
  CODE, SW_MEW = 1972, 245
  module_function

  def code?
    params = ChooseNumberParams.new
    params.setRange(0, 9999); params.setMaxDigits(4); params.setDefaultValue(0); params.setCancelValue(-1)
    pbMessageChooseNumber(_INTL("Introduzca el código del tanque."), params) == CODE
  end

  def battle
    setBattleRule("cannotRun")
    return if WildBattle.start(:MEW, 50) != 4
    $game_switches[SW_MEW] = true; $game_map.need_refresh = true
  end

  def mewtwo? = $player.party.any? { |pk| pk.isSpecies?(:MEWTWO) }
end
