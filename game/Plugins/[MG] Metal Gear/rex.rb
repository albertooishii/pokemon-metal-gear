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

  # la llegada al hangar (MGS1): REX sube en su plataforma desde la base, con Snake a sus pies (la escena de la base lo deja en blanco:
  # base_events.rb, ev 37). Mientras sube, en el sitio de la plataforma, su foso (Pictures/rex_foso), y de el sube la plataforma con REX y
  # Snake encima (Pictures/rex_plataforma, de tools/rex_plataforma.py, con sus dos sprites), acercandose y saliendo de la sombra, como el
  # montacargas del piso 1 (MGCargo.first_arrival), todo temblando y sin sonido. Al llegar, el golpe; y Snake baja de la plataforma a su sitio (una casilla mas abajo)
  PLAT_PX = [8 * 32 - 1, 9 * 32 - 1]                                 # (la esquina de la imagen de la plataforma en el mapa, en px)
  def rise(id = 12, secs = 5.0)
    rex, pl = $game_map.events[id], $game_player
    MGCam.look(pl.x, rex.y - 1, 0.01)                                  # (la camara, a la plataforma)
    plat = RPG::Cache.picture("rex_plataforma")
    rb = RPG::Cache.character(rex.character_name, 0); rw, rh = rb.width / 4, rb.height / 4
    sb = RPG::Cache.character(pl.character_name, 0); sw, sh = sb.width / 4, sb.height / 4
    parts = [[plat, plat.rect, *PLAT_PX],                                                   # (la plataforma, REX de frente y Snake de
             [rb, Rect.new(0, 0, rw, rh), (rex.x * 32) + 16 - (rw / 2), ((rex.y + 1) * 32) - rh],   #   espaldas a la camara, mirando a REX,
             [sb, Rect.new(0, sh * 3, sw, sh), (pl.x * 32) + 16 - (sw / 2), (pl.y * 32) - sh]]      #   en la fila de abajo de la plataforma)
    bx, by = parts.map { |_, _, x, _| x }.min, parts.map { |_, _, _, y| y }.min
    bw = parts.map { |_, r, x, _| x + r.width }.max - bx; bh = parts.map { |_, r, _, y| y + r.height }.max - by
    comp = Bitmap.new(bw, bh); parts.each { |b, r, x, y| comp.blt(x - bx, y - by, b, r) }
    vp = Spriteset_Map.viewport
    cx, cy = PLAT_PX[0] + (plat.width / 2), PLAT_PX[1] + (plat.height / 2)                  # (crece desde el centro de la plataforma)
    pit = Sprite.new(vp).tap { |s| s.bitmap = RPG::Cache.picture("rex_foso"); s.z = 1 }
    up = Sprite.new(vp).tap { |s| s.bitmap = comp; s.z = 2; s.ox = cx - bx; s.oy = cy - by }
    place = lambda do
      ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
      pit.x, pit.y = PLAT_PX[0] - ox, PLAT_PX[1] - oy; up.x, up.y = cx - ox, cy - oy
    end
    rex.opacity = 0; pl.transparent = true; place.call
    $game_screen.start_shake(4, 16, (secs * 40).round); MGRumble.pulse((secs * 1000).round, 0.6)   # (todo temblando, sin sonido: el autor)
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), (secs * 12).round)               # (del blanco)
    MGLab.tween(secs) do |k|
      e = k * k * (3 - (2 * k))                                                            # (despacio desde el fondo, y frena al llegar)
      up.zoom_x = up.zoom_y = 0.35 + (0.65 * e)                                           # (desde muy abajo: al principio, ni se ve)
      t = -255 * (1 - e); up.tone = Tone.new(t, t, t * 0.9, 0)
      place.call
    end
    up.dispose; pit.dispose; comp.dispose
    rex.opacity = 255; pl.transparent = false
    $game_screen.start_shake(5, 14, 12); MGRumble.pulse(400, 0.9)                           # (llega: el ultimo golpe, solo temblor)
    pl.y_offset = -32; pl.turn_down; pbWait(0.4)                                              # (y Snake baja de la plataforma)
    pl.instance_variable_set(:@step_anime, true)
    MGLab.tween(0.3) { |k| pl.y_offset = (-32 * (1 - k)).round }
    pl.instance_variable_set(:@step_anime, false); pl.y_offset = 0; pl.turn_up
    MGCam.back(1.0)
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
