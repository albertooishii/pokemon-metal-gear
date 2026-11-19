#===============================================================================
# Pokemon Metal Gear: el laboratorio secreto de Mew (mapa 123; sus eventos, tools/lab_secreto_events.rb; docs/diseno_pendiente.md, sec. 4).
#   MGLab.code?   -> la consola del tanque de Mew pide el codigo (cuatro cifras): true si es el bueno, 1972 (el ano de Les Enfants
#                    Terribles, del diario 3)
#   MGLab.battle  -> el combate con Mew (nivel 50, con su musica: Combate legendario), una sola vez: lo atrape, lo derrote o huya, su interruptor (SW_MEW: el tanque, vacio
#                    para siempre; el autor); si pierde, lo de siempre de Essentials
#   MGLab.mewtwo? -> Mewtwo en el equipo (la puerta de las megapiedras)
#   MGLab.scan(ev)  -> el escaner genetico lee a ev: una franja de luz verde que le recorre de arriba abajo y vuelve, y el, tenido de verde
#   MGLab.teleport(ev, out) -> ev se teletransporta (Mew, o el Ditto que lo copia): parpadea cada vez mas deprisa hasta desaparecer
#                    (out: true) o hasta quedarse (false), con un destello y el sonido del ataque Teletransporte
#   MGLab.transform(ev, graphic) -> ev se transforma (como el ataque Transformacion): se ilumina de blanco temblando, cambia de grafico y se
#                    apaga, con su sonido (Mew en su tanque: de Liquid a Mew, a Snake y otra vez a Mew)
#   MGLab.drain(tx, ty) -> el tanque de la casilla tx, ty (su base) se vacia: el liquido sale por la base en vapor (MGPuffs), con su sonido
#   MGLab.shatter(tx, ty) -> el cristal de un tanque (centrado en la casilla tx, ty: su base) salta en pedazos: trozos de cristal que salen
#                    disparados, caen al suelo rebotando y se apagan (la vision: Mewtwo rompe el suyo)
#   MGLab.throw_ball(from, to, ball) -> from lanza una Poke Ball (la de los combates: Graphics/Battle animations/ball_<ball>) a to: vuela en
#                    arco girando, se abre con un destello y se lo traga, cae, se mueve tres veces y queda cerrada (la vision de Mew)
#===============================================================================
module MGLab
  CODE, SW_MEW = 1972, 245
  TANK_PERSON_DY = 16                                                   # (las personas en un tanque, cuanto mas abajo que un Pokemon)
  module_function

  def code?
    params = ChooseNumberParams.new
    params.setRange(0, 9999); params.setMaxDigits(4); params.setDefaultValue(0); params.setCancelValue(-1)
    pbMessageChooseNumber(_INTL("Introduzca el código del tanque."), params) == CODE
  end

  def battle
    setBattleRule("battleBGM", "Combate legendario")                    # (MGS2, "Secret Boss": el autor)
    out = WildBattle.start(:MEW, 50)
    return if [2, 5].include?(out)                                      # (perdido o empate: nada)
    $game_switches[SW_MEW] = true; $game_map.need_refresh = true
  end

  def mewtwo? = $player.party.any? { |pk| pk.isSpecies?(:MEWTWO) }

  # (un viewport sobre el mapa y la vineta, bajo los textos; la animacion, fotograma a fotograma: k de 0 a 1 en secs)
  def overlay = (vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 151; vp)
  def tween(secs)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      yield k
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
  end
  def pause(secs) = tween(secs) { |_k| }

  def scan(ev)
    vp = overlay; beam = Sprite.new(vp); glow = Sprite.new(vp)
    beam.bitmap = Bitmap.new(44, 2); beam.bitmap.fill_rect(0, 0, 44, 2, Color.new(150, 255, 180, 230))
    glow.bitmap = Bitmap.new(52, 10)
    5.times { |i| glow.bitmap.fill_rect(i, i, 52 - (2 * i), 10 - (2 * i), Color.new(90, 230, 140, 26)) }
    [beam, glow].each { |sp| sp.blend_type = 1; sp.ox = sp.bitmap.width / 2; sp.oy = sp.bitmap.height / 2 }
    pbSEPlay("PC access")
    top, bot = ev.screen_y - 58, ev.screen_y - 6
    [[top, bot], [bot, top]].each do |a, b|
      tween(0.8) do |k|
        y = a + ((b - a) * k)
        beam.x = glow.x = ev.screen_x; beam.y = glow.y = y
        ev.mg_color = Color.new(90, 230, 140, 70 + (60 * Math.sin(k * Math::PI)))
      end
    end
    ev.mg_color = nil
    [beam, glow].each { |sp| sp.bitmap.dispose; sp.dispose }; vp.dispose
  end

  def teleport(ev, out = true)
    pbSEPlay("Anim/PRSFX- Teleport", 80); $game_screen.start_flash(Color.new(235, 210, 255, 110), 8)
    tween(0.6) do |k|
      t = out ? k : 1 - k                                               # (lo que lleva ido)
      on = ((k * (8 + (k * 22))).floor % 2).zero?                       # (parpadeo, cada vez mas rapido)
      ev.opacity = on ? 255 * (1 - t) : 60 * (1 - t)
    end
    ev.opacity = out ? 0 : 255
  end

  def transform(ev, graphic)
    pbSEPlay("Anim/PRSFX- Transform", 80)
    x0 = ev.x_offset.to_i
    tween(0.4) { |k| ev.mg_color = Color.new(255, 255, 255, 230 * k); ev.x_offset = x0 + rand(-2..2) }
    ev.instance_variable_set(:@character_name, graphic)
    tween(0.4) { |k| ev.mg_color = Color.new(255, 255, 255, 230 * (1 - k)); ev.x_offset = x0 + (k < 0.6 ? rand(-1..1) : 0) }
    ev.mg_color = nil; ev.x_offset = x0
  end

  def drain(tx, ty, secs = 1.6)
    pbSEPlay("Anim/PRSFX- Bubblebeam", 70, 70); pbSEPlay("Door exit", 60)
    $game_screen.start_shake(2, 10, (secs * 40).round)
    nxt = 0
    tween(secs) do |_k|
      next if System.uptime < nxt
      nxt = System.uptime + 0.08
      [-1, 1].each do |side|                                            # (por los dos lados de la base, hacia fuera)
        MGPuffs.add((tx * 32) + 16 + (side * 40) + rand(-4..4), (ty * 32) + 24 + rand(-4..4), rise: 18, life: 1.4, drift: side * 36,
                    color: Color.new(200, 236, 232, 150))
      end
    end
  end

  def shatter(tx, ty, n = 34)
    vp = overlay; cx, cy = MGMoveAnim.tile_screen(tx, ty)
    cy -= 80                                                            # (a media altura del cristal: tres casillas sobre su base)
    shards = Array.new(n) do
      sp = Sprite.new(vp); w, h = rand(2..5), rand(2..4)
      sp.bitmap = Bitmap.new(w, h); sp.bitmap.fill_rect(0, 0, w, h, Color.new(185, 220, 232)); sp.bitmap.fill_rect(0, 0, w, 1, Color.new(235, 250, 255))
      sp.bitmap.fill_rect(0, h - 1, w, 1, Color.new(95, 130, 148)) if h > 2
      sp.ox, sp.oy = w / 2, h / 2
      a = rand * Math::PI * 2; v = 60 + rand(140)
      { sp: sp, x: cx + rand(-14..14), y: cy + rand(-20..20), vx: Math.cos(a) * v, vy: (Math.sin(a) * v) - 120, spin: rand(-720..720),
        floor: cy + 80 + rand(0..40) }                                  # (caen por el suelo de delante del tanque)
    end
    pbSEPlay("Battle damage super"); $game_screen.start_flash(Color.new(220, 245, 255, 200), 8); $game_screen.start_shake(5, 25, 16)
    last = System.uptime
    tween(1.3) do |k|
      dt = System.uptime - last; last = System.uptime
      shards.each do |s|
        s[:vy] += 520 * dt; s[:x] += s[:vx] * dt; s[:y] += s[:vy] * dt
        if s[:y] >= s[:floor] && s[:vy] > 0                             # (rebota en el suelo, cada vez menos)
          s[:y] = s[:floor]; s[:vy] *= -0.35; s[:vx] *= 0.6; s[:spin] *= 0.5
        end
        sp = s[:sp]; sp.x = s[:x]; sp.y = s[:y]; sp.angle += s[:spin] * dt
        sp.opacity = 255 * [1, (1 - k) * 3].min                          # (se apagan al final)
      end
    end
    shards.each { |s| s[:sp].bitmap.dispose; s[:sp].dispose }; vp.dispose
  end

  def throw_ball(from, to, ball = "MASTERBALL")
    closed = RPG::Cache.load_bitmap("Graphics/Battle animations/", "ball_#{ball}")
    opened = RPG::Cache.load_bitmap("Graphics/Battle animations/", "ball_#{ball}_open")
    vp = overlay; s = Sprite.new(vp); s.bitmap = closed; s.src_rect.set(0, 0, 32, 64); s.ox = 16; s.oy = 32; s.zoom_x = s.zoom_y = 0.75
    sx, sy = from.screen_x, from.screen_y - 40
    tx, ty = to.screen_x, to.screen_y - 30
    pbSEPlay("Battle throw")
    tween(0.7) do |k|                                                   # en arco, girando
      s.x = sx + ((tx - sx) * k); s.y = sy + ((ty - sy) * k) - (70 * Math.sin(k * Math::PI))
      s.src_rect.x = ((k * 20).to_i % 8) * 32
    end
    s.bitmap = opened; s.src_rect.set(0, 0, 32, 64)                    # se abre: un destello, y se lo traga
    pbSEPlay("Battle recall"); $game_screen.start_flash(Color.new(255, 255, 255, 220), 12)
    tween(0.35) { |k| to.opacity = 255 * (1 - k) }
    to.instance_variable_set(:@character_name, ""); to.opacity = 255
    pause(0.2)
    s.bitmap = closed; s.src_rect.set(0, 0, 32, 64)
    gy = to.screen_y - 10
    tween(0.3) { |k| s.y = ty + ((gy - ty) * k * k) }                    # cae al suelo
    pbSEPlay("Battle ball drop")
    tween(0.15) { |k| s.y = gy - (8 * Math.sin(k * Math::PI)) }           # (un botecito)
    pause(0.4)
    3.times do                                                          # tres sacudidas
      pbSEPlay("Battle ball shake")
      tween(0.45) { |k| s.angle = 22 * Math.sin(k * Math::PI * 2) }
      s.angle = 0; pause(0.35)
    end
    pbSEPlay("Battle catch click")
    tween(0.25) { |k| s.color = Color.new(0, 0, 0, 110 * Math.sin(k * Math::PI)) }   # (atrapado: se oscurece un instante)
    pause(0.8)
    tween(0.4) { |k| s.opacity = 255 * (1 - k) }
    s.dispose; vp.dispose
  end
end

# lo que flota en un tanque del laboratorio (eventos "Tanque", con offset): si es una persona (Liquid, Snake: lo que copia Mew), mas abajo que un
# Pokemon, para que no se salga por arriba del cristal (el autor)
class Game_Event
  alias __mg_tank_screen_y screen_y unless method_defined?(:__mg_tank_screen_y)
  def screen_y
    y = __mg_tank_screen_y
    n = @character_name.to_s
    y += MGLab::TANK_PERSON_DY if !n.empty? && !n.start_with?("Followers/") && @event.name.start_with?("Tanque")
    y
  end
end

