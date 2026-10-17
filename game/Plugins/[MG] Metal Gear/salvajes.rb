#===============================================================================
# Pokemon Metal Gear: Pokemon salvajes solo en parte de un mapa (como una cueva, pero no en todo el mapa): ZONES dice las
# casillas donde salen; y en los mapas de VISIBLE, los salvajes se ven siempre por el mapa (plugin VOE). P. ej. la Armeria (B2): solo en los pasillos de la zona sur, la abandonada (no en la sala de Ocelot).
#===============================================================================
module MGWild
  ZONES = { 89 => ->(x, y) { !(x.between?(9, 30) && y.between?(3, 13)) } }    # mapa => donde hay encuentros (Armeria: la zona sur,
                                                                              #   sin la sala de Ocelot: como la sala de un lider)
  def self.allowed? = (z = ZONES[$game_map.map_id]).nil? || z.call($game_player.x, $game_player.y)

  VISIBLE = [82, 83, 87]                                                     # (los conductos: Rattata, Ekans, Grimer, Zubat)
  def self.visible? = VISIBLE.include?($game_map.map_id)
end

# fuera de esos mapas (o con la opcion quitada), los encuentros de siempre
alias __mg_voe_pbBattleOrSpawnOnStepTaken pbBattleOrSpawnOnStepTaken unless defined?(__mg_voe_pbBattleOrSpawnOnStepTaken)
def pbBattleOrSpawnOnStepTaken(repel_active) = !MGWild.visible? || __mg_voe_pbBattleOrSpawnOnStepTaken(repel_active)
