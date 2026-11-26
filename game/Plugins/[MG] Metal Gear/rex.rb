#===============================================================================
# Pokemon Metal Gear: el combate contra Metal Gear REX (MGS1, cap. 23). Un jefe maquina (jefe_maquina.rb): la especie REX de tools/pbs.rb,
# su sprite, tools/rex_combate.py; 3 de tus Pokemon contra el. Por su cuenta usa el canon de
# railes (Electrocanon), los misiles (Bomba Iman), los pisotones (Terremoto) y los canones de la cabina (Foco Resplandor).
# Las fases del guion: a media vida aparece Gray Fox y parte el radar; REX se queda ciego y Liquid abre la cabina para ver (MGS1: "sin el
# radar esta completamente ciego"), y desde ahi pega mas fuerte pero falla mas (Ataque y Ataque Especial +1, Precision -1). A un cuarto de vida,
# REX aplasta a Gray Fox (sus ultimas palabras, resumidas del guion). Sin ayudas: el texto cuenta lo que pasa, no que hacer.
#   MGRex.battle -> true si se gana (el evento de la batalla, con su escena: la sala del hangar, por hacer)
#===============================================================================
module MGRex
  LEVEL, HP_LEVEL = 46, 4
  BACKDROP = "hangar_rex"                                           # (el del hangar de la batalla, fondo 1 + base_hangar_1)
  module_function

  # la llegada al hangar (MGS1): REX sube en su plataforma desde la base con Snake a sus pies (la escena de la base lo deja en negro:
  # base_events.rb, ev 37). Del negro, temblando, REX (su evento) y Snake suben desde abajo, frenando, y al llegar arriba, el golpe
  def rise(id = 12, secs = 3.2, from = 160)
    who = [$game_map.events[id], $game_player].compact
    who.each { |c| c.y_offset = from }
    pbSEPlay("Elevator moving"); $game_screen.start_shake(2, 12, (secs * 40).round)
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), (secs * 16).round)
    MGLab.tween(secs) { |k| who.each { |c| c.y_offset = (from * ((1 - k)**2)).round } }
    who.each { |c| c.y_offset = 0 }
    pbSEStop; pbSEPlay("Elevator end"); $game_screen.start_shake(5, 14, 12); MGRumble.pulse(400, 0.9)
  end

  def battle
    MGMachineBoss.start(:REX, LEVEL, HP_LEVEL, backdrop: BACKDROP, bgm: "Combate jefe",
                        intro: _INTL("¡Liquid ataca con Metal Gear REX!"), script: :mg_rex) == 1
  end

  def liquid_battle(mew: false)
    saved_last = nil
    added_mew = nil
    if mew && !$player.party.any? { |p| p&.species == :MEW }
      added_mew = Pokemon.new(:MEW, 50)
      added_mew.learn_move(:PSYCHIC)
      added_mew.learn_move(:AURASPHERE)
      added_mew.learn_move(:SHADOWBALL)
      added_mew.learn_move(:DAZZLINGGLEAM)
      added_mew.calc_stats
      if $player.party.length < 6
        $player.party << added_mew
      else
        saved_last = $player.party[-1]
        $player.party[-1] = added_mew
      end
    end
    TrainerBattle.start(:LIQUID, "Liquid")
  ensure
    if added_mew
      $player.party.delete(added_mew)
      $player.party << saved_last if saved_last
    end
  end

  def say(battle, text) = battle.pbDisplayPaused(text)

  def midbattle(battle, trigger)
    rex = MGMachineBoss.boss(battle, :REX) or return
    st = MGMachineBoss.state(battle, :@mg_rex)
    case trigger
    when "RoundStartCommand_1_foe"
      battle.disablePokeBalls = true
    when "TurnStart_foe"
      return if rex.fainted?
      if !st[:fox_down] && st[:blind] && rex.hp <= rex.totalhp / 4         # (MGS1: REX arrincona a Gray Fox contra la pared y lo aplasta)
        st[:fox_down] = true
        say(battle, _INTL("¡Metal Gear REX arrincona a Gray Fox contra la pared y lo aplasta con su pata!"))
        say(battle, _INTL("Ninja: Snake... no somos herramientas de nadie. Luchamos... y vivimos a nuestra manera."))
        say(battle, _INTL("Ninja: Dile a Naomi... que se olvide de mí. Que viva su vida..."))
        say(battle, _INTL("Snake: ¡¡Fox!!"))
        return
      end
      return if st[:blind] || rex.hp > rex.totalhp / 2
      st[:blind] = true
      say(battle, _INTL("¡Un ninja salta desde el saliente del muro! ¡Es Gray Fox!"))
      say(battle, _INTL("Ninja: Snake, el radar es sus ojos. ¡Yo me encargo!"))
      battle.pbCommonAnimation("StatDown", rex)
      say(battle, _INTL("¡Gray Fox parte el radar de Metal Gear REX en pedazos!"))
      say(battle, _INTL("Sin el radar, REX está ciego: Liquid abre la cabina para ver con sus propios ojos."))
      rex.stages[:ATTACK] = [rex.stages[:ATTACK] + 1, 6].min
      rex.stages[:SPECIAL_ATTACK] = [rex.stages[:SPECIAL_ATTACK] + 1, 6].min
      rex.stages[:ACCURACY] = [rex.stages[:ACCURACY] - 1, -6].max
      say(battle, _INTL("¡REX pega más fuerte, pero ya no apunta tan bien!"))
    end
  end
end
MidbattleHandlers.add(:midbattle_scripts, :mg_rex, proc { |battle, _idx, _target, trigger| MGRex.midbattle(battle, trigger) })
