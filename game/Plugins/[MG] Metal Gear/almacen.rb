#===============================================================================
# Pokemon Metal Gear: salas con gas, sin armas (el almacen de cabezas nucleares 1F, MGS1 cap. 8; docs/almacen_1f.md).
#   - Sin armas: las nanomaquinas de Snake no le dejan usar la granada aturdidora (la chaff si): MGNuke.weapons_ok?.
#   - En alerta, la persiana de la entrada se cierra y la sala se llena de gas, que envenena a los Pokemon (MGGas); al
#     volver a la normalidad, se abre y el gas se va.
# Datos (las casillas de la persiana, abierta y cerrada): Data/mg_gas.rxdata (tools/almacen.rb).
#===============================================================================
module MGGas
  TONE = Tone.new(-40, 10, -60, 90)                                    # el gas, verde apagado
  module_function

  # envenena al equipo (salvo los de tipo Veneno y Acero) y lo dice: what, lo que ha pasado
  def poison!(what)
    hit = $player.party.select { |pk| !pk.fainted? && pk.status == :NONE && !pk.hasType?(:POISON) && !pk.hasType?(:STEEL) }
    hit.each { |pk| pk.status = :POISON; pk.statusCount = 0 }
    pbMessage(hit.empty? ? _INTL("{1} Por suerte, a tus Pokémon no les ha afectado.", what) : _INTL("{1} Tus Pokémon han sido envenenados.", what))
  end
end

module MGNuke
  module_function

  def data = (@data ||= (File.exist?("Data/mg_gas.rxdata") ? load_data("Data/mg_gas.rxdata") : {}))
  def conf = $game_map && data[$game_map.map_id]

  def weapons_ok?
    return true if !conf
    pbMessage(_INTL("Snake: <fs=21>Las nanomáquinas no me dejan usar armas aquí...</fs>"))   # (para si: letra pequena)
    false
  end

  # en alerta (o evasion), la persiana cerrada y el gas; en cuanto vuelve la normalidad, abierta y sin gas
  def update
    c = conf
    on = !c.nil? && MGAlert.phase != :normal
    if on != !!@gas
      @gas = on
      MGTiles.swap(on ? c[:closed] : c[:open]) if c
      $game_screen.start_tone_change(on ? MGGas::TONE : Tone.new(0, 0, 0, 0), 30)
      if on
        p = $game_player                                                 # (si estaba debajo, sale al pasillo)
        p.moveto(p.x, c[:shutter].map(&:last).max + 1) if c[:shutter].include?([p.x, p.y])
        @pending = true
      end
    end
    return if !@pending || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    @pending = false
    pbSEPlay("MGS alert")
    MGGas.poison!(_INTL("¡La persiana se cierra y la sala se llena de gas!"))
  end
end

# Bajo la persiana, tumbado, Snake no se gira a los lados (asomaria por el muro): se desliza mirando arriba o abajo
class Game_Player
  alias __mg_nuke_turn_generic turn_generic unless method_defined?(:__mg_nuke_turn_generic)
  def turn_generic(dir, *args)
    return if [4, 6].include?(dir) && (c = MGNuke.conf) && c[:shutter].include?([x, y])
    __mg_nuke_turn_generic(dir, *args)
  end
end

class Scene_Map
  alias __mg_nuke_update update unless method_defined?(:__mg_nuke_update) || private_method_defined?(:__mg_nuke_update)
  def update(*args)
    MGNuke.update
    __mg_nuke_update(*args)
  end
end

# B2 (el laboratorio): pasada la puerta del gas, todo con un filtro verde amarillento (el gas); las camaras estancas, y lo que hay detras de la
# de Hal, limpias. CLEAN: mapa => rectangulos [x0, y0, x1, y1] sin gas (tools/blocks/almacen_b2_blocks.py)
module MGGasB2
  CLEAN = { 95 => [[24, 0, 35, 16], [34, 17, 54, 22], [47, 23, 54, 46]] }
  TONE = Tone.new(25, 71, -25, 160)                                   # verde amarillento, como el gas del laboratorio de MGS1 (referencias/mgs1_b2_filtro_gas.webp)
  module_function

  def update
    c = $game_map && CLEAN[$game_map.map_id]
    on = !!c && c.none? { |x0, y0, x1, y1| $game_player.x.between?(x0, x1) && $game_player.y.between?(y0, y1) }
    return if on == @on
    first = @on.nil?; @on = on
    $game_screen.start_tone_change(on ? TONE : Tone.new(0, 0, 0, 0), first ? 0 : 20) if on || !first
  end
end
EventHandlers.add(:on_player_step_taken, :mg_gas_b2, proc { MGGasB2.update })
EventHandlers.add(:on_enter_map, :mg_gas_b2, proc { |_old| MGGasB2.update })
