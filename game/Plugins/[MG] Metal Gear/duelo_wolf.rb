#===============================================================================
# Pokemon Metal Gear: el duelo de francotiradores con Sniper Wolf en el Pasillo subterraneo (MGS1, cap. 14), sin combate.
# Con un Pokemon que pueda disparar tan lejos (que lleve el Telescopio o tenga Francotirador), al borde de la carretera (la fila de
# debajo de su rejilla, hasta el saliente, mire a donde mire: MGAction, "A Enviar a ..."), Snake lo envia (su animacion, la de las
# MO): sale en la rejilla, en medio de la carretera, y Snake va andando a cubrirse tras el muro (MGWolf::COVER, mirando hacia abajo).
# Se maneja al Pokemon (MGPokeRun, como en el suelo electrificado; por la carretera hasta su final): con A saca la mira y con B vuelve
# con Snake. Con la mira (en primera persona: la camara va con ella por la pasarela de la torre; la cruceta la mueve, con el pulso)
# A dispara (Disparo Certero) y B la quita. Los avisos de los botones, abajo (MGHint); arriba, su vida y la de Wolf (MGBars).
# Wolf, con su Inteleon al lado, se esconde tras las columnas de la pasarela (se ve su vaho, como en MGS1), se asoma (a veces los dos,
# a veces solo uno; a veces aun no), apunta (el destello de su mira; unas veces enseguida y otras no, y a veces amaga y se cambia de
# sitio sin disparar, o vuelve a apuntar tras disparar) y dispara el que se ve: al Pokemon enviado (como a Snake, todo el equipo pierde
# 1/6: MGPokeRun.hurt) y, si el cae (o ya estaba debilitado: puede ir asi, como con las MO), vuelve con Snake; sin nadie en pie, GAME OVER
# (al continuar, otra vez). Fuera de la mira, Wolf vigila la carretera como siempre (MGWolf), y al Pokemon enviado tambien le dispara.
# Al principio, tras disparar se va a otra columna a la vista; desde el primer impacto, a escondidas (solo el vaho la delata).
# Seis impactos: se acaba. El final es el evento "Duelo" (tools/pasillo_events.rb): su interruptor B; G: GAME OVER.
#===============================================================================
module MGWolfDuel
  MAP, SCENE_EV, WOLF_EV, INTELEON_EV = 99, 26, 21, 25
  PILLARS = [8, 13, 19]               # columnas de la pasarela (tools/blocks/pasillo_blocks.py PILLARS, sin la de la esquina)
  ROW = 5                             # la fila de delante de la pasarela (2F)
  AREA = [0, 0, 27, 12]               # lo que se puede mirar (casillas)
  R = 168                             # radio de la mira (px)
  SPEED = 170                         # px por segundo de la mira con la cruceta
  HIDE = 1.0..3.8                     # segundos escondida (al azar, como todo lo de Wolf: nunca igual)
  AIM = 0.4..1.6                      # al asomarse, lo que tarda en apuntar: a veces dispara enseguida
  GLINT = 0.45                        # el destello de su mira, justo antes del disparo
  LINGER = 0.2..0.8                   # lo que se queda tras disparar
  FEINT = 0.2                         # a veces se vuelve a esconder sin disparar y se cambia de sitio
  AGAIN = 0.15                        # a veces, tras disparar, vuelve a apuntar desde ahi
  MOVE = 0.2                          # y a veces, escondida, se va a otra columna sin asomarse
  RELOAD = 1.1                        # entre disparos de Snake
  BREATH = 1.3                        # cada cuanto se le ve el vaho
  HIT = 1.0 / 6
  MAX_HITS = 6
  PEEKS = { both: 4, pokemon: 3, wolf: 2, none: 2 }  # al asomarse (pesos): los dos, solo el Inteleon, solo Wolf o ninguno (siguen escondidos un
  #                                     rato mas y salen despues); dispara el que se ve (la mira, la de Wolf si se la ve)
  SEND_X, SEND_Y = 9..21, 37          # la fila de debajo de la rejilla del borde de la carretera, hasta el saliente: desde ella, mire a donde
  #                                     mire, se envia al Pokemon...
  OUT = [13, 36]                      # ...que sale en esa rejilla, en medio de la carretera
  SHOT_SE = "Anim/PRSFX- Hydro Pump"  # (el de Disparo Certero: el de tu Pokemon; los de Wolf, su estampido, como fuera de la mira: wolf.rb)
  module_function

  def now = System.uptime
  def ss(ch, v = nil) = v.nil? ? $game_self_switches[[MAP, SCENE_EV, ch]] : ($game_self_switches[[MAP, SCENE_EV, ch]] = v)
  def here? = $game_map&.map_id == MAP
  def active? = @on && here?                                               # (con la mira)
  def scope? = !@scope.nil?                                               # (la mira en pantalla: el radar se quita)
  def wolf = $game_map.events[WOLF_EV]
  def inteleon = $game_map.events[INTELEON_EV]
  def pair = [wolf, inteleon]

  # el Pokemon que dispara: el primero que lleva el Telescopio o que tiene Francotirador (aunque este debilitado, como con las MO; antes, uno en pie)
  def shooter = $player.party.select { |pk| !pk.egg? && (pk.item_id == :ZOOMLENS || pk.hasAbility?(:SNIPER)) }.min_by { |pk| pk.fainted? ? 1 : 0 }

  # justo debajo del borde de la carretera, con alguien que pueda disparar tan lejos: se le puede enviar (sale ahi mismo)
  def send_spot?
    p = $game_player
    return false if !here? || !$game_switches[MGWolf::SW_SCOPE] || $game_switches[MGWolf::SW_DUEL] || MGPokeRun.active? || @on
    p.y == SEND_Y && SEND_X.cover?(p.x) && shooter ? true : false
  end
  def sending? = @sending
  def send
    pk = shooter or return
    @sending = true
    pbHiddenMoveAnimation(pk)                                              # (como una MO de Pokemon, igual que en el suelo electrificado)
    MGPokeRun.start(pk, MGWolf::COVER + [2], at: OUT)                     # (sale en medio de la carretera; Snake va andando a cubrirse tras el
    $game_player.turn_up                                                   #   muro y se queda mirando hacia abajo)
  ensure
    @sending = false
  end

  # los botones: al borde, A envia al Pokemon (el aviso, sobre Snake: MGAction); manejandole, A saca la mira y B vuelve con Snake; con
  # la mira, A dispara (tick) y B la quita. Sus avisos, abajo
  def buttons
    return MGHint.show(nil) if $game_system.map_interpreter.running? || $game_temp.message_window_showing || $game_temp.in_menu || MGCodec.busy?
    if active?
      MGHint.show([["boton_a", _INTL("Disparar")], ["boton_b", _INTL("Volver")]])
      (stop; close) if Input.trigger?(Input::BACK)
    elsif MGPokeRun.active?
      MGHint.show([["boton_a", _INTL("Apuntar")], ["boton_b", _INTL("Volver con Snake")]])
      return if $game_player.moving?
      if Input.trigger?(Input::USE) then start
      elsif Input.trigger?(Input::BACK) then MGPokeRun.finish
      end
    else
      MGHint.show(nil)
      send if send_spot? && !$game_player.moving? && Input.trigger?(Input::USE)
    end
  end

  #-----------------------------------------------------------------------------
  # Wolf y su Inteleon en la pasarela: junto a la columna x, por su lado side (-1 izquierda, 1 derecha)
  def place(x, side)
    wolf.moveto(x + side, ROW); inteleon.moveto(x + (2 * side), ROW)
    pair.each { |e| e.through = true; e.turn_down; e.transparent = false }
  end
  def hidden(v) = pair.each { |e| e.transparent = v }

  #-----------------------------------------------------------------------------
  def start                                                               # (la mira, con un fundido; sus impactos siguen hasta salir del mapa)
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 6); pbWait(0.3)
    first = @hits.nil?
    @on = true; @hits ||= 0; @last_shot = now; @t = nil; @glint = @fired = false; @fx = []
    @ax = (13 * 32) + 16; @ay = (ROW * 32) - 8                            # (la mira empieza en la columna del centro)
    hide_at(first ? 13 : nil)
    build; aim(0); draw
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 6)
  end

  def stop = (@on = false)

  # escondida tras una columna (otra, al azar, salvo la primera vez)
  def hide_at(x = nil)
    @pillar = x || (PILLARS - [@pillar]).sample
    @side = [-1, 1].sample
    wolf.moveto(@pillar, ROW); inteleon.moveto(@pillar, ROW); hidden(true)
    @state = :hide; @until = now + rand(HIDE); @breath = now + 0.4
  end

  def peek
    who = PEEKS.flat_map { |k, n| [k] * n }.sample
    return @until = now + rand(0.8..1.6) if who == :none                   # (ninguno: aun no; salen despues)
    place(@pillar, @side)
    wolf.transparent = true if who == :pokemon; inteleon.transparent = true if who == :wolf
    @state = :peek; @t0 = now; aim_shot
    @feint_at = rand < FEINT ? now + rand(0.3..(@glint_at - now).clamp(0.3, 1.2)) : nil
  end
  def aim_shot = (@fire_at = now + rand(AIM) + GLINT; @glint_at = @fire_at - GLINT; @linger = rand(LINGER))
  def gunner = [wolf, inteleon].find { |e| !e.transparent }                # (el que dispara: el que se ve, Wolf antes que su Inteleon)
  # cada cuanto dispara (lo de esconderse, apuntar y el destello): tambien fuera de la mira, al Pokemon enviado (MGWolf)
  def shot_gap = rand(HIDE) + rand(AIM) + GLINT

  # tras disparar: a la vista hasta otra columna (al principio) o a escondidas (desde el primer impacto)
  def leave
    return hide_at if @hits > 0
    @pillar = (PILLARS - [@pillar]).min_by { |x| (x - @pillar).abs }
    @side = [-1, 1].sample
    pair.each { |e| e.move_speed = 5 }
    @state = :run
  end

  def hurt
    @hits += 1
    pbSEPlay("Battle damage super"); Pokemon.play_cry(:INTELEON)
    @state = :hurt; @until = now + 0.6
  end

  #-----------------------------------------------------------------------------
  def update
    return if @busy
    @busy = true
    begin
      (stop; dispose; @hits = nil) if !here? && (@on || @hits)            # (se ha ido del mapa: al volver, el duelo de nuevo)
      $game_switches[MGWolf::SW_STARTED] = true if here? && $game_switches[MGWolf::SW_SCOPE]   # (para las llamadas de antes del duelo: pausa.rb)
      tick if active?
      buttons if here?
      bars
      draw
    ensure
      @busy = false
    end
  end

  def tick
    return if pbMapInterpreterRunning? || $game_temp.in_menu || $game_temp.message_window_showing
    dt = (now - (@t || now)).clamp(0.0, 0.1); @t = now
    aim(dt)
    fire if Input.trigger?(Input::USE) && now - @last_shot >= RELOAD
    return if !@on
    case @state
    when :hide
      if now >= @breath                                                    # el vaho, por el lado por el que va a salir
        @breath = now + BREATH
        puff(((@pillar * 32) + 16) + (@side * 12), (ROW * 32) - 12, Color.new(240, 244, 248, 150), -14)
      end
      (rand < MOVE ? hide_at : peek) if now >= @until
    when :peek
      @glint = now >= @glint_at && now < @fire_at
      if @feint_at && now >= @feint_at && !@fired                          # (amaga: se esconde y se cambia de sitio sin disparar)
        @feint_at = nil; @glint = false; hidden(true); leave
      elsif now >= @fire_at && !@fired
        @fired = true; wolf_fire
      elsif @fired && now >= @fire_at + @linger
        @fired = false
        rand < AGAIN ? aim_shot : leave                                    # (o vuelve a apuntar desde ahi)
      end
    when :run
      x = @pillar
      pair.each { |e| (e.x < x ? e.move_right : e.move_left) if e.x != x && !e.moving? }
      hide_at(@pillar) if pair.all? { |e| e.x == x && !e.moving? }
    when :hurt
      pair.each { |e| e.transparent = (now * 16).to_i.even? }
      next_after_hurt if now >= @until
    end
  end

  def next_after_hurt
    @glint = false; @fired = false
    return finish if @hits >= MAX_HITS
    hide_at
  end

  # la vida, como en MGS1 (barras.rb): mientras esta fuera el Pokemon, los PS del equipo (los disparos le dan a todos) y la de Wolf (WOLF,
  # lo que le queda de sus impactos)
  def bars
    @bars ||= MGBars.new
    pk = here? && MGPokeRun.pokemon
    return @bars.hide if !pk
    @bars.show([["PS", MGBars.party_life], ["WOLF", 1 - ((@hits || 0).to_f / MAX_HITS), 180, MGBars::BOSS]])
  end

  # la mira: la cruceta la mueve; la camara la sigue (centrada, salvo en los bordes del mapa)
  def aim(dt)
    d = Input.dir8
    dx = [1, 4, 7].include?(d) ? -1 : ([3, 6, 9].include?(d) ? 1 : 0)
    dy = [1, 2, 3].include?(d) ? 1 : ([7, 8, 9].include?(d) ? -1 : 0)
    @ax = (@ax + (dx * SPEED * dt)).clamp((AREA[0] * 32) + 16, (AREA[2] * 32) + 16)
    @ay = (@ay + (dy * SPEED * dt)).clamp((AREA[1] * 32) + 16, (AREA[3] * 32) + 16)
    m = $game_map
    max_x = ((m.width * 32) - Graphics.width) * Game_Map::X_SUBPIXELS
    max_y = ((m.height * 32) - Graphics.height) * Game_Map::Y_SUBPIXELS
    m.display_x = ((@ax - (Graphics.width / 2)) * Game_Map::X_SUBPIXELS).round.clamp(0, max_x)
    m.display_y = ((@ay - (Graphics.height / 2)) * Game_Map::Y_SUBPIXELS).round.clamp(0, max_y)
  end
  def sway                                                                 # el pulso
    t = now
    [(Math.sin(t * 1.7) * 5) + (Math.sin(t * 4.3) * 2), (Math.sin((t * 1.3) + 1) * 4) + (Math.cos(t * 3.1) * 2)]
  end
  def reticle                                                              # (en pantalla)
    sx, sy = sway; m = $game_map
    [(@ax - (m.display_x / Game_Map::X_SUBPIXELS)) + sx, (@ay - (m.display_y / Game_Map::Y_SUBPIXELS)) + sy]
  end

  # el disparo de Snake: el proyectil sube hasta la mira; da a quien este a la vista ahi (de cintura para arriba: la barandilla
  # le tapa el resto)
  def fire
    @last_shot = now
    px, py = reticle
    pbSEPlay(SHOT_SE, 80)
    tracer(px, py)
    target = @state != :hide && pair.find { |e| !e.transparent && (px - e.screen_x).abs <= 15 && py.between?(e.screen_y - 58, e.screen_y - 18) }
    if target && @state != :hurt
      hurt
    else
      pbSEPlay("Battle damage weak", 60)
      m = $game_map
      puff(px + (m.display_x / Game_Map::X_SUBPIXELS), py + (m.display_y / Game_Map::Y_SUBPIXELS), Color.new(170, 176, 182, 200), -6)
    end
  end

  # el disparo de Wolf (o de su Inteleon): al Pokemon enviado
  def wolf_fire
    pbSEPlay("MGS disparo", 90)
    puff(((gunner || inteleon).real_x / Game_Map::X_SUBPIXELS) + 16, (ROW * 32) + 2, Color.new(255, 255, 255, 230), 0)   # (el fogonazo)
    $game_screen.start_shake(5, 14, 10)
    hit(MGPokeRun.pokemon)
  end

  # un disparo de Wolf al Pokemon enviado: solo a el, y puede caer (para seguir, hay que equipar el Telescopio a otro): vuelve con Snake;
  # si no queda nadie en pie, GAME OVER (la pagina G). Tambien los que le dan en la carretera, sin la mira (MGWolf)
  def hit(pk)
    return if !MGPokeRun.hurt(HIT, pk)
    if $player.able_pokemon_count == 0
      stop; dispose; @hits = nil; ss("G", true); $game_map.need_refresh = true
    else
      (stop; close) if @on
      MGPokeRun.finish
    end
  end

  def finish                                                              # (sus impactos se quedan: su barra, vacia, hasta recoger al Pokemon)
    @on = false; hidden(true); ss("B", true)
    $game_map.need_refresh = true
  end

  # al final (la escena): se quita la mira y la camara vuelve con Snake
  def close
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 8); pbWait(0.4)
    dispose
    $game_player.center($game_player.x, $game_player.y)
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 8); pbWait(0.4)
  end

  #-----------------------------------------------------------------------------
  # La mira (un circulo con su reticula; lo de fuera, negro); los efectos (vaho, fogonazo, polvo,
  # proyectil, destello), en la capa del mapa, bajo la mira
  # el dibujo de la mira: el doble de la pantalla, con el centro en (ancho, alto) (para moverla sin que se vea su borde); tambien la del
  # primer disparo de Wolf en el campo nevado (wolf_campo.rb)
  def scope_bitmap
    w, h = Graphics.width, Graphics.height
    b = Bitmap.new(w * 2, h * 2); cx, cy = w, h; black = Color.new(6, 8, 10); rim = Color.new(28, 32, 36); line = Color.new(12, 16, 20, 220)
    (0...(h * 2)).step(2) do |y|                                           # (de dos en dos: pixeles de arte)
      d = (y + 1 - cy).abs
      if d >= R
        b.fill_rect(0, y, w * 2, 2, black)
      else
        half = ((Math.sqrt((R * R) - (d * d)) / 2).floor * 2)
        b.fill_rect(0, y, cx - half, 2, black); b.fill_rect(cx + half, y, (w * 2) - cx - half, 2, black)
        b.fill_rect(cx - half, y, 4, 2, rim); b.fill_rect(cx + half - 4, y, 4, 2, rim)
      end
    end
    b.fill_rect(cx - R, cy - 1, R - 10, 2, line); b.fill_rect(cx + 10, cy - 1, R - 10, 2, line)   # la reticula, con hueco en medio
    b.fill_rect(cx - 1, cy - R, 2, R - 10, line); b.fill_rect(cx - 1, cy + 10, 2, R - 10, line)
    [-1, 1].each { |s| [36, 72].each { |k| b.fill_rect(cx + (s * k) - 1, cy - 6, 2, 12, line); b.fill_rect(cx - 6, cy + (s * k) - 1, 12, 2, line) } }
    b.fill_rect(cx - 1, cy - 1, 2, 2, Color.new(200, 40, 30))             # (el punto rojo del centro)
    b
  end

  def build
    dispose
    w, h = Graphics.width, Graphics.height
    @vp = Viewport.new(0, 0, w, h); @vp.z = 5060
    @scope = Sprite.new(@vp); @scope.bitmap = scope_bitmap
    mv = Spriteset_Map.viewport
    @trace = Sprite.new(mv); @trace.bitmap = Bitmap.new(w, h); @trace.z = 3000
    @star = Sprite.new(mv); @star.bitmap = Bitmap.new(22, 22); @star.ox = @star.oy = 11; @star.z = 3001
    s = @star.bitmap; wc = Color.new(255, 255, 255); hc = Color.new(255, 248, 210, 150)
    s.fill_rect(10, 0, 2, 22, hc); s.fill_rect(0, 10, 22, 2, hc); s.fill_rect(10, 4, 2, 14, wc); s.fill_rect(4, 10, 14, 2, wc); s.fill_rect(8, 8, 6, 6, wc)
  end

  def tracer(px, py)                                                       # el proyectil: de abajo (Snake) hasta la mira
    b = @trace.bitmap; b.clear
    x0, y0 = Graphics.width / 2, Graphics.height; n = 40
    (0..n).each do |i|
      k = i / n.to_f; x = x0 + ((px - x0) * k); y = y0 + ((py - y0) * k)
      b.fill_rect(x.round - 2, y.round - 2, 4, 4, Color.new(150, 205, 255, 120 + (100 * k).round)); b.fill_rect(x.round - 1, y.round - 1, 2, 2, Color.new(240, 250, 255))
    end
    @trace.opacity = 255
  end

  def puff(mx, my, color, rise)                                            # nube pequena (vaho, polvo, fogonazo) en el mapa (px)
    bmp = Bitmap.new(14, 10)
    bmp.fill_rect(2, 2, 10, 6, color); bmp.fill_rect(4, 0, 6, 10, color); bmp.fill_rect(0, 4, 14, 2, color)
    s = Sprite.new(Spriteset_Map.viewport); s.bitmap = bmp; s.ox = 7; s.oy = 5; s.z = 3000
    @fx << [s, mx, my, rise, now]
  end

  def draw
    return if !@scope
    w, h = Graphics.width, Graphics.height
    px, py = reticle
    @scope.x = px.round - w; @scope.y = py.round - h
    @trace.opacity -= 40 if @trace.opacity > 0
    m = $game_map; ox = m.display_x / Game_Map::X_SUBPIXELS; oy = m.display_y / Game_Map::Y_SUBPIXELS
    @fx.reject! do |s, mx, my, rise, t0|
      k = (now - t0) / 1.0
      if k >= 1 then s.bitmap.dispose; s.dispose; next true end
      s.x = mx - ox; s.y = my - oy + (rise * k); s.zoom_x = s.zoom_y = 1 + k; s.opacity = 255 * (1 - k)
      false
    end
    w_ = gunner
    @star.visible = @on && @glint && w_ && (now * 14).to_i.even?          # el destello de su mira (o del Inteleon, si solo se ve el), parpadeando
    if @star.visible
      @star.x = w_.screen_x + (@side || 1) * 4; @star.y = w_.screen_y - 34
    end
  end

  def dispose
    (@fx || []).each { |s, *| s.bitmap.dispose; s.dispose }; @fx = []
    [@scope, @trace, @star].each { |s| next if !s; s.bitmap&.dispose; s.dispose }
    @vp&.dispose
    @scope = @trace = @star = @vp = nil
  end
end

# en pleno duelo Snake no se mueve (la cruceta mueve la mira)
class Game_Player
  alias __mg_duel_update_command_new update_command_new unless method_defined?(:__mg_duel_update_command_new) || private_method_defined?(:__mg_duel_update_command_new)
  def update_command_new
    return if MGWolfDuel.active?
    __mg_duel_update_command_new
  end
end

class Scene_Map
  alias __mg_duel_update_spritesets updateSpritesets unless method_defined?(:__mg_duel_update_spritesets) || private_method_defined?(:__mg_duel_update_spritesets)
  def updateSpritesets(*args)
    __mg_duel_update_spritesets(*args)
    MGWolfDuel.update
  end
end
