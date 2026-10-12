#===============================================================================
# Pokemon Metal Gear: el suelo electrificado del laboratorio (almacen de cabezas nucleares B2, MGS1 cap. 8; docs/sotanos_almacen.md).
# Hasta que se apaga (interruptor SW_OFF: la llave de alto voltaje), no se puede pisar la rejilla: al hacerlo, una descarga hace
# vibrar la pantalla, paraliza a los Pokemon del equipo (salvo los de tipo Electrico o con el Electrizador, que la aguantan) y
# Snake da un paso atras, de vuelta a donde estaba. Las zonas son las rejillas de cada mapa (tools/blocks/almacen_b2_blocks.py).
#===============================================================================
module MGElectric
  SW_OFF = 144                                                           # la llave de alto voltaje destruida: el suelo ya no tiene corriente
  ZONES = { 95 => [[28, 17, 31, 47], [15, 48, 49, 52]] }                  # mapa => rectangulos [x0, y0, x1, y1] (el pasillo, el de abajo y el hueco bajo su muro)
  module_function

  def zones = ZONES[$game_map&.map_id]
  def on? = !zones.nil? && !$game_switches[SW_OFF]
  def inside?(x, y) = zones.any? { |x0, y0, x1, y1| x.between?(x0, x1) && y.between?(y0, y1) }
  def immune?(pk) = pk.hasType?(:ELECTRIC) || pk.hasItem?(:ELECTIRIZER)

  # al acabar cada paso
  def stepped
    return if @busy || !on? || !inside?($game_player.x, $game_player.y)
    @busy = true
    pbSEPlay("Battle damage super")
    $game_screen.start_shake(7, 14, 12); $game_screen.start_flash(Color.new(255, 235, 120, 190), 10)
    hit = $player.party.select { |pk| !pk.fainted? && pk.status == :NONE && !immune?(pk) }
    hit.each { |pk| pk.status = :PARALYSIS; pk.statusCount = 0 }
    pbMoveRoute($game_player, [PBMoveRoute::DIRECTION_FIX_ON, PBMoveRoute::BACKWARD, PBMoveRoute::DIRECTION_FIX_OFF], true)   # el paso atras, a donde estaba
    pbMessage(hit.empty? ? _INTL("¡El suelo está electrificado!") : _INTL("¡El suelo está electrificado! Una descarga recorre a tu equipo: tus Pokémon quedan paralizados."))
    pbMessage(_INTL("Snake: <fs=21>No puedo pasar por aquí mientras haya corriente...</fs>"))   # (para si: letra pequena)
  ensure
    @busy = false
  end
end
EventHandlers.add(:on_player_step_taken, :mg_electric, proc { MGElectric.stepped })
