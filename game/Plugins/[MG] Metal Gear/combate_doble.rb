#===============================================================================
# Pokemon Metal Gear: combate doble contra dos guardias.
# Si al alcanzarte un guardia (que lleve un solo Pokemon) hay otro persiguiendote pegado a ti (a 2 casillas; en una alarma en la que van todos
# a por ti, MGAlert.track?, a 6 y en la misma sala: los de la Torre A llegan cada uno por un lado) y llevas 2+ Pokemon que puedan luchar, el
# segundo se une: se apunta como "entrenador en espera" de Essentials y
# TrainerBattle.start monta el 2 contra 2 (y marca tambien al segundo como derrotado si ganas).
# El evento del guardia llama a pbMGGuardPartner justo antes de TrainerBattle.start.
#===============================================================================
def pbMGGuardPartner
  return if $game_temp.waiting_trainer || !pbCanDoubleBattle?
  me = pbMapInterpreter.get_self
  foe = lambda do |ev|                                          # [tipo, nombre] del TrainerBattle.start de su pagina
    args = nil
    ev.list&.each { |c| c.parameters.each { |p| args ||= p[/TrainerBattle\.start\((.*)\)/, 1] if p.is_a?(String) } }
    args&.scan(/:(\w+),\s*"([^"]+)"/)&.first
  end
  mine = foe.call(me)                                           # de momento, si el que te ve ya lleva 2+ Pokemon, pelea solo
  return if mine && GameData::Trainer.try_get(mine[0].to_sym, mine[1])&.pokemon&.length.to_i >= 2
  reach = MGAlert.track? ? 6 : 2
  partner = $game_map.events.values.find do |g|
    g.id != me.id && g.mg_guard? && g.mg_guard_active? && g.mg_guard_state == :alert &&
      !$game_self_switches[[$game_map.map_id, g.id, "A"]] &&
      (g.x - $game_player.x).abs + (g.y - $game_player.y).abs <= reach && MGRoomMask.room(g.x, g.y) == MGRoomMask.room
  end
  return if !partner
  type, name = foe.call(partner)
  return if !type
  partner.turn_toward_player; pbSEPlay("MGS alert")
  $scene.spriteset($game_map.map_id)&.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, partner.x, partner.y, true, 3)
  pbMessage(_INTL("\\b¡Refuerzos! ¡Lo tenemos!"))
  $game_temp.waiting_trainer = [TrainerBattle.generate_foes(type.to_sym, name)[0][0], partner.id]
  MGTags.partner = partner                                     # (su placa, al ganar: tienda.rb)
end
