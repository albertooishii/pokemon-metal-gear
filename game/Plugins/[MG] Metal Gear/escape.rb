#===============================================================================
# Pokemon Metal Gear: huida en Jeep por el tunel (MGS1, cap. 26) y creditos finales.
#   - MGEscape.start(liquid_ev_id, sw_won): minijuego vertical Norte -> Sur sobre el mapa 132 con
#     bucle infinito sin costuras en dos fases (tramo abierto y mediana central alternada) hasta
#     derrotar al Jeep de Liquid y salir por la boca del amanecer.
#   - MGCredits.play(meryl_ending): creditos finales y paso al posjuego (SW_GAME_CLEARED = 264).
#===============================================================================
module MGEscape
  SW_DONE = 265
  SW_CLEARED = 264
  ROAD_X_MIN, ROAD_X_MAX = 11.8, 17.2
  PINCH_Y = 57..63
  CP1_Y, CP2_Y = 22.0, 36.0
  LOOP_A = [42.0, 54.0]
  LOOP_B = [65.0, 77.0]
  MEDIAN_RANGES = [65.0..70.9, 77.0..82.9]
  EXIT_Y = 92.5

  module_function

  def active? = !!@running
  def last_result = @last_result

  def set_subpixel(ch, tx, ty, dir = nil)
    rx = (tx * Game_Map::REAL_RES_X).round
    ry = (ty * Game_Map::REAL_RES_Y).round
    ch.instance_variable_set(:@real_x, rx)
    ch.instance_variable_set(:@real_y, ry)
    ch.instance_variable_set(:@x, tx.round)
    ch.instance_variable_set(:@y, ty.round)
    ch.direction = dir if dir
  end

  def center_camera_on(tx, ty)
    sx = (tx * Game_Map::REAL_RES_X) - (Graphics.width / 2 - 16) * Game_Map::X_SUBPIXELS
    sy = (ty * Game_Map::REAL_RES_Y) - (Graphics.height / 2 - 16) * Game_Map::Y_SUBPIXELS
    max_x = [$game_map.width * Game_Map::REAL_RES_X - Graphics.width * Game_Map::X_SUBPIXELS, 0].max
    max_y = [$game_map.height * Game_Map::REAL_RES_Y - Graphics.height * Game_Map::Y_SUBPIXELS, 0].max
    $game_map.display_x = sx.round.clamp(0, max_x)
    $game_map.display_y = sy.round.clamp(0, max_y)
  end

  def draw_tracer(bmp, x0, y0, x1, y1, color)
    steps = [((x1 - x0).abs + (y1 - y0).abs) / 4, 2].max.to_i
    (0..steps).each do |i|
      t = i.to_f / steps
      bx = (x0 + (x1 - x0) * t).round
      by = (y0 + (y1 - y0) * t).round
      bmp.fill_rect(bx - 1, by - 1, 3, 4, color)
    end
  end

  def screen_pos(tx, ty)
    [
      ((tx * Game_Map::REAL_RES_X) - $game_map.display_x) / Game_Map::X_SUBPIXELS + 16,
      ((ty * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS + 16
    ]
  end

  def start(liquid_ev_id, partner_ev_id = nil, bot: nil)
    @running = true
    p = $game_player
    liq = $game_map.events[liquid_ev_id]
    old_char = p.character_name
    old_step = p.instance_variable_get(:@step_anime)
    old_walk = p.walk_anime
    old_through = p.through

    pbMessage(_INTL("Huida por el túnel: usa la cruceta (izquierda y derecha) para cambiar de carril y el botón A para disparar hacia los controles y el Jeep de Liquid.")) unless bot

    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 95_000
    fx = Sprite.new(vp); fx.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    bars = MGBars.new

    loop_won = false
    @last_result = nil
    loop do
      # Preparar o reintentar desde el arranque del tunel
      px, py = 13.0, 12.5
      lx, ly = 16.0, 9.5
      jeep_hp = 100.0
      cp_hp = [4, 5]
      liq_hp = [8.0, 10.0]
      phase = :cp1 # :cp1 -> :cp2 -> :loop_a -> :pinch -> :loop_b -> :dawn
      hurt_cd = 0.0
      shot_cd = 0.0
      liq_cd = 0.0
      bullets = []   # [x, y, vx, vy, friendly]
      flashes = []   # [x0, y0, x1, y1, ttl, color]

      p.character_name = "$jeep"; p.instance_variable_set(:@step_anime, true); p.walk_anime = false; p.through = true
      $game_map.events[partner_ev_id]&.erase if partner_ev_id
      liq.character_name = "$jeep"; liq.instance_variable_set(:@step_anime, true); liq.walk_anime = false; liq.through = true
      liq.opacity = 255
      set_subpixel(p, px, py, 2)
      set_subpixel(liq, lx, ly - 8, 2) # oculto arriba hasta entrar Liquid en fase loop_a
      center_camera_on(px, py)

      last_t = System.uptime
      ret = :won
      loop do
        Graphics.update; Input.update
        now = System.uptime
        dt = bot ? 0.03 : [(now - last_t), 0.05].min
        last_t = now
        hurt_cd = [hurt_cd - dt, 0.0].max
        shot_cd = [shot_cd - dt, 0.0].max
        liq_cd = [liq_cd - dt, 0.0].max

        # Direccion lateral del jugador (o del bot en pruebas)
        steer, shoot = 0, false
        if bot
          steer, shoot = bot.call(px: px, py: py, lx: lx, ly: ly, phase: phase)
        else
          steer -= 1 if Input.press?(Input::LEFT)
          steer += 1 if Input.press?(Input::RIGHT)
          shoot = Input.trigger?(Input::USE) || Input.press?(Input::USE)
        end
        px += steer * 5.2 * dt
        px = px.clamp(ROAD_X_MIN, ROAD_X_MAX)
        p_dir = steer < 0 ? 4 : steer > 0 ? 6 : 2

        # Velocidad hacia el Sur
        speed = phase == :dawn ? 7.5 : 6.0
        py += speed * dt

        # Colisiones con controles y obstaculos de la calzada
        if phase == :cp1 && py >= CP1_Y - 1.5
          if cp_hp[0] > 0
            py = CP1_Y - 1.6
            if hurt_cd <= 0
              jeep_hp -= 12; hurt_cd = 0.55; pbSEPlay("Battle damage normal")
              $game_screen.start_shake(3, 12, 10)
            end
          else
            phase = :cp2
          end
        elsif phase == :cp2 && py >= CP2_Y - 1.5
          if cp_hp[1] > 0
            py = CP2_Y - 1.6
            if hurt_cd <= 0
              jeep_hp -= 12; hurt_cd = 0.55; pbSEPlay("Battle damage normal")
              $game_screen.start_shake(3, 12, 10)
            end
          else
            phase = :loop_a
            lx, ly = (px < 14.5 ? 16.2 : 12.8), py - 3.6
            pbSEPlay("MGS alert")
          end
        end

        # Estrechamiento rocoso (57..63) y mediana central (65..70, 77..82)
        if PINCH_Y.include?(py.round) && px > 14.2
          px = 14.2
          if hurt_cd <= 0
            jeep_hp -= 12; hurt_cd = 0.5; pbSEPlay("Battle damage normal"); $game_screen.start_shake(3, 12, 10)
          end
        end
        if MEDIAN_RANGES.any? { |r| r.include?(py) } && px.between?(13.7, 15.3)
          px = px < 14.5 ? 13.7 : 15.3
          if hurt_cd <= 0
            jeep_hp -= 14; hurt_cd = 0.55; pbSEPlay("Battle damage normal"); $game_screen.start_shake(3, 12, 10)
          end
        end

        # Bucles infinitos sin costuras en fase loop_a (42..54) y loop_b (65..77)
        if phase == :loop_a
          if py >= LOOP_A[1]
            if liq_hp[0] > 0
              py -= 12.0; ly -= 12.0
              bullets.each { |b| b[1] -= 12.0 }
            else
              phase = :pinch
            end
          end
        elsif phase == :pinch && py >= 64.5
          phase = :loop_b
        elsif phase == :loop_b
          if py >= LOOP_B[1]
            if liq_hp[1] > 0
              py -= 12.0; ly -= 12.0
              bullets.each { |b| b[1] -= 12.0 }
            else
              phase = :dawn
            end
          end
        end

        # IA de Liquid en los bucles y tramo final
        if [:loop_a, :pinch, :loop_b].include?(phase)
          target_lx = 14.5 + Math.sin(now * 1.9) * 2.2
          target_lx = 13.0 if PINCH_Y.include?(ly.round)
          if MEDIAN_RANGES.any? { |r| r.include?(ly) } && target_lx.between?(13.6, 15.4)
            target_lx = lx < 14.5 ? 12.8 : 16.2
          end
          dlx = target_lx - lx
          lx += dlx.clamp(-4.2 * dt, 4.2 * dt)
          ly = py - 3.3
          l_dir = dlx < -0.15 ? 4 : dlx > 0.15 ? 6 : 2
          set_subpixel(liq, lx, ly, l_dir)

          if liq_cd <= 0
            liq_cd = phase == :loop_b ? 0.85 : 1.1
            bullets << [lx, ly + 0.8, (px - lx) * 0.35, speed + 7.5, false]
            pbSEPlay("MGS disparo", 65, 90)
          end
        elsif phase == :dawn
          ly = py - 2.6
          set_subpixel(liq, lx, ly, 2)
        end

        # Disparo del jugador con Boton A
        if shoot && shot_cd <= 0
          shot_cd = 0.16
          pbSEPlay("MGS disparo", 75, 115)
          if phase == :cp1 || phase == :cp2
            idx = phase == :cp1 ? 0 : 1
            ty_cp = phase == :cp1 ? CP1_Y : CP2_Y
            flashes << [px, py, px, ty_cp, 0.08, Color.new(255, 230, 140)]
            if cp_hp[idx] > 0 && py >= ty_cp - 8.5
              cp_hp[idx] -= 1
              if cp_hp[idx] <= 0
                pbSEPlay("Explosion", 85); $game_screen.start_flash(Color.new(255, 220, 160, 180), 8)
                $game_screen.start_shake(5, 16, 14)
              end
            end
          elsif [:loop_a, :pinch, :loop_b].include?(phase)
            flashes << [px, py - 0.5, px, ly, 0.08, Color.new(255, 230, 140)]
            if (px - lx).abs <= 1.2
              if phase == :loop_a && liq_hp[0] > 0
                liq_hp[0] = [liq_hp[0] - 1.0, 0.0].max
                pbSEPlay("Battle damage normal", 75, 120)
              elsif phase == :loop_b && liq_hp[1] > 0
                liq_hp[1] = [liq_hp[1] - 1.0, 0.0].max
                pbSEPlay("Battle damage normal", 75, 120)
              end
            end
          end
        end

        # Proyectiles enemigos
        bullets.each do |b|
          b[0] += b[2] * dt; b[1] += b[3] * dt
          if !b[4] && (b[0] - px).abs < 0.75 && (b[1] - py).abs < 0.75
            b[4] = :hit
            if hurt_cd <= 0
              jeep_hp -= 8; hurt_cd = 0.5
              pbSEPlay("Battle damage normal", 80); $game_screen.start_shake(3, 12, 8)
            end
          end
        end
        bullets.reject! { |b| b[4] == :hit || b[1] > py + 8.0 }

        # Posicion jugador, camara y HUD
        set_subpixel(p, px, py, p_dir)
        center_camera_on(px, py)
        pbUpdateSceneMap

        fx.bitmap.clear
        flashes.each do |f|
          f[4] -= dt
          x0, y0 = screen_pos(f[0], f[1]); x1, y1 = screen_pos(f[2], f[3])
          draw_tracer(fx.bitmap, x0, y0, x1, y1, f[5])
        end
        flashes.reject! { |f| f[4] <= 0 }
        bullets.each do |b|
          bx, by = screen_pos(b[0], b[1])
          fx.bitmap.fill_rect(bx - 3, by - 4, 6, 8, Color.new(255, 120, 70))
          fx.bitmap.fill_rect(bx - 1, by - 2, 2, 4, Color.new(255, 240, 200))
        end

        liq_total = (liq_hp[0] + liq_hp[1]) / 18.0
        bars.show([[_INTL("JEEP"), jeep_hp / 100.0], [_INTL("LIQUID"), liq_total, 180, MGBars::BOSS]])

        if jeep_hp <= 0
          ret = :lost
          break
        end
        break if phase == :dawn && py >= EXIT_Y
      end

      fx.bitmap.clear
      if ret == :lost
        bars.hide
        pbSEPlay("Explosion", 90); $game_screen.start_flash(Color.new(255, 140, 80, 220), 14)
        @last_result = { won: false, hp: jeep_hp }
        break if bot
        pbMessage(_INTL("El Jeep ha quedado destrozado... ¡Inténtalo de nuevo!"))
        next
      end

      @last_result = { won: true, hp: jeep_hp }
      loop_won = true
      break
    end

    bars.hide
    fx.bitmap.dispose; fx.dispose; vp.dispose
    if !bot && loop_won
      pbSEPlay("Explosion", 90)
      $game_screen.start_shake(6, 20, 25)
      MGFade.fade_out(white: true, secs: 0.45)
    end
    p.character_name = old_char; p.instance_variable_set(:@step_anime, old_step); p.walk_anime = old_walk; p.through = old_through
    liq.erase
    $game_switches[SW_DONE] = true if loop_won
    loop_won
  ensure
    @running = false
  end
end

module MGCredits
  module_function

  def play(meryl_ending)
    bgm = meryl_ending ? "Muelle" : "Muelle"
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_999
    bg = Sprite.new(vp); bg.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    bg.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.new(8, 12, 18))

    txt = Sprite.new(vp)
    lines = [
      "POKÉMON METAL GEAR",
      "",
      meryl_ending ? "Final A — Meryl Silverburgh" : "Final B — Hal «Otacon» Emmerich (Philanthropy)",
      "",
      "Basado en Metal Gear Solid (Konami, 1998)",
      "sobre Pokémon Essentials v21.1",
      "",
      "Autor y dirección: Alberto",
      "Diseño de mapas, sistemas y guion en español",
      "",
      "Reparto principal",
      "Solid Snake — Liquid Snake",
      "Meryl Silverburgh — Roy Campbell",
      "Hal «Otacon» Emmerich — Naomi Hunter",
      "Mei Ling — Nastasha Romanenko",
      "Revolver Ocelot — Gray Fox",
      "Psycho Mantis — Sniper Wolf — Vulcan Raven",
      "",
      "«Los humanos pueden elegir el tipo de vida",
      "que desean vivir. Vive, Snake.»",
      "",
      "¡Gracias por jugar a Pokémon Metal Gear!",
      "El posjuego ya está desbloqueado."
    ]
    h = [lines.size * 28 + 80, Graphics.height + 120].max
    bmp = Bitmap.new(Graphics.width, h)
    pbSetSystemFont(bmp)
    lines.each_with_index do |line, i|
      bmp.font.size = i == 0 ? 30 : 22
      bmp.font.color = i == 0 ? Color.new(120, 220, 170) : Color.new(228, 236, 240)
      bmp.draw_text(16, 40 + i * 28, Graphics.width - 32, 28, _INTL(line), 1)
    end
    txt.bitmap = bmp
    txt.y = Graphics.height

    total_h = h + Graphics.height
    t0 = System.uptime
    dur = 18.0
    loop do
      Graphics.update; Input.update
      el = System.uptime - t0
      break if el >= dur || Input.trigger?(Input::USE) || Input.trigger?(Input::BACK)
      txt.y = (Graphics.height - (total_h * (el / dur))).round
    end
    MGFade.fade_out(white: false, secs: 0.4)
    $game_switches[MGEscape::SW_CLEARED] = true
    pbHealAll
    bmp.dispose; txt.dispose; bg.bitmap.dispose; bg.dispose; vp.dispose
  end
end
