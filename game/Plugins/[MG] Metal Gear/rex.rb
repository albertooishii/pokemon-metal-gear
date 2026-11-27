#===============================================================================
# Pokemon Metal Gear: el combate contra Metal Gear REX (MGS1, cap. 23). Un jefe maquina (jefe_maquina.rb): la especie REX de tools/pbs.rb,
# su sprite, tools/rex_combate.py; 3 de tus Pokemon contra el. Por su cuenta usa el canon de
# railes (Electrocanon), los misiles (Bomba Iman), los pisotones (Terremoto) y los canones de la cabina (Foco Resplandor).
# Antes del combate, en el mapa, Gray Fox pelea solo contra REX y muere aplastado (fox_*, vulcan, laser, stomp: la escena del hangar,
# tools/hangar_rex.rb); despues, tus tres Pokemon contra REX, sin fases (nadie le rompe el radar: el autor). Sin ayudas.
#   MGRex.battle -> true si se gana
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

  # REX se pone en marcha en la base (mapa 128, el nivel de arriba, visto desde encima), con Snake ya en su cabeza: sube hacia la camara
  # por encima de las pasarelas, todo temblando, hasta el blanco (y en el hangar, rise). Su dibujo es el de las baldosas, entero
  # (rex_arriba, de base_blocks.py), con Snake encima; crece desde (cx, cy), en px del mapa
  def rise_base(cx, cy, secs = 3.2)
    pl = $game_player
    src = RPG::Cache.picture("rex_arriba"); comp = Bitmap.new(src.width, src.height); comp.blt(0, 0, src, src.rect)
    sb = RPG::Cache.character(pl.character_name, 0); sw, sh = sb.width / 4, sb.height / 4
    comp.blt((pl.x * 32) + 16 - (sw / 2), ((pl.y + 1) * 32) - sh, sb, Rect.new(0, sh * ((pl.direction / 2) - 1), sw, sh))
    up = Sprite.new(Spriteset_Map.viewport).tap { |s| s.bitmap = comp; s.z = 900; s.ox, s.oy = cx, cy; s.opacity = 0 }
    place = -> { up.x = cx - ($game_map.display_x / Game_Map::X_SUBPIXELS); up.y = cy - ($game_map.display_y / Game_Map::Y_SUBPIXELS) }
    place.call; pl.transparent = true
    $game_screen.start_shake(5, 18, (secs * 40).round); MGRumble.pulse((secs * 1000).round, 0.8)
    white = false
    MGLab.tween(secs) do |k|
      up.opacity = [k * 4, 1].min * 255                                  # (lo hondo se ilumina al salir del pozo)
      up.zoom_x = up.zoom_y = 1 + (0.9 * k * k)                          # (despacio y cada vez mas deprisa: pasa por encima de todo)
      (white = true; $game_screen.start_tone_change(Tone.new(255, 255, 255, 0), (secs * 16).round)) if !white && k > 0.6
      place.call
    end
    pbWait(0.3); up.dispose; comp.dispose; pl.transparent = false
  end

  # la pelea de Gray Fox contra REX (MGS1, cap. 24), antes de tu combate: el Ninja (el evento FOX) salta de aqui para alla intentando
  # cortarlo, con los sonidos de su minijuego (ninja.rb), y REX le dispara: rafagas del Vulcan (polvo y traqueteo) y el laser (destello
  # rojo). Al final REX lo aplasta con la pata: sin dibujo nuevo, REX se alza y pisa con temblor y destello, y el Ninja desaparece debajo
  FOX = 13
  def fox = $game_map.events[FOX]

  def fox_leap(x, y, top: false)                                       # salto hasta (x, y); top: por encima de REX (sobre su cuerpo)
    e = fox; e.through = true; e.instance_variable_set(:@always_on_top, top)
    pbSEPlay("Player jump"); e.jump(x - e.x, y - e.y); t0 = System.uptime
    (Graphics.update; Input.update; pbUpdateSceneMap) while e.jumping? && System.uptime - t0 < 3
    (e.instance_variable_set(:@jump_timer, nil); e.moveto(x, y)) if e.jumping?   # (por si el motor no lo actualiza: aterriza igual)
    pbSEPlay("Player fall")
  end

  def fox_slash = (pbSEPlay("Vs sword"); $game_screen.start_flash(Color.new(255, 255, 255, 140), 6); pbWait(0.25))

  def vulcan(x, y, n = 8)                                              # una rafaga del Vulcan: impactos alrededor de (x, y)
    n.times do
      MGPuffs.add((x * 32) + rand(-40..56), (y * 32) + rand(-24..40), rise: 14, life: 0.9, drift: rand(-10..10), color: Color.new(170, 170, 160, 190))
      pbSEPlay("PRSFX- Barrage", 70, rand(110..130)); $game_screen.start_shake(2, 20, 4); pbWait(0.07)
    end
  end

  def laser(x, y) = (pbSEPlay("PRSFX- Hyperspace Fury1", 80); $game_screen.start_flash(Color.new(255, 60, 40, 180), 10); vulcan(x, y, 3))

  def stomp(crush: false)                                              # REX se alza y pisa; crush: el Ninja, debajo
    r = $game_map.events[12]
    MGLab.tween(0.5) { |k| r.y_offset = -(14 * Math.sin(k * Math::PI / 2)).round }
    MGLab.tween(0.12) { |k| r.y_offset = -(14 * (1 - k)).round }; r.y_offset = 0
    pbSEPlay("PRSFX- Earthquake", 90); $game_screen.start_shake(9, 20, 16); MGRumble.pulse(500, 1.0)
    (fox.transparent = true; $game_screen.start_flash(Color.new(255, 255, 255, 220), 12)) if crush
    pbWait(0.4)
  end

  def blow_up                                                          # vencido: estalla por varios sitios (y luego, su sprite destrozado)
    6.times do |i|
      x, y = rand(10..22), rand(8..16)
      pbSEPlay("Explosion", 90, rand(85..110)); $game_screen.start_flash(Color.new(255, 220, 160, 170), 8); $game_screen.start_shake(6, 18, 10)
      8.times { MGPuffs.add((x * 32) + rand(-30..30), (y * 32) + rand(-20..20), rise: 30, life: 1.6, drift: rand(-16..16), color: Color.new(90, 86, 80, 200)) }
      pbWait(i.even? ? 0.35 : 0.5)
    end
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
    MGMachineBoss.boss(battle, :REX) or return
    battle.disablePokeBalls = true if trigger == "RoundStartCommand_1_foe"
  end
end
MidbattleHandlers.add(:midbattle_scripts, :mg_rex, proc { |battle, _idx, _target, trigger| MGRex.midbattle(battle, trigger) })
