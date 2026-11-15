#===============================================================================
# Pokemon Metal Gear: Psycho Mantis (MGS1, cap. 12; docs/mantis.md).
#
# El puerto del mando (MGPort). En MGS1 Mantis lee el mando del puerto 1 y esquiva todo; cambiandolo al 2 ya no puede (la Master
# Collection lo hace con un menu). Aqui, mientras dura su encuentro (su minijuego y su combate), en el puerto 1 Mantis te desconfigura
# la cruceta (arriba es abajo, izquierda es derecha) y, en el combate, sus Pokemon esquivan tus ataques. El puerto 2: la opcion "Puerto
# del mando" de las Opciones (vale para el mando, el teclado y JoiPlay), el boton Select en el menu del combate o, como en el PC, mover
# con W A S D (una segunda cruceta que no puede leer). Al vencerle vuelve solo al puerto 1.
#
# El minijuego (MGMantis), con la musica "Duel", en tres fases como en MGS1:
#   1. Invisible (con las gafas termicas se le ve), va de un sitio a otro de la sala y lanza los objetos contra Snake: su sombra marca donde
#      caen; si Snake sigue ahi, sus Pokemon pierden vida. Pegado a el, boton A: un golpe. La granada aturdidora lo deja quieto y visible.
#   2. Levanta a Meryl como una marioneta y la lanza contra Snake: pegado a ella, boton A, se la noquea (si llega a el, le ataca).
#   3. "¡Sáltate la tapa de los sesos!": Meryl se pone la Poke Ball en la sien; hay que llegar a ella (boton A) antes de que acabe la
#      cuenta atras. Si no, vuelve a empezar la fase.
# Cada golpe le quita vida a su equipo para el combate. La escena es el evento "Escena de Mantis" (tools/comandante_events.rb): MGMantis.start
# al acabar su presentacion; al terminar, su interruptor B (el combate).
#===============================================================================
class PokemonSystem
  attr_writer :mg_port
  def mg_port = @mg_port || 1
end

class Game_Temp
  attr_accessor :mg_mantis                                            # su encuentro: el minijuego y el combate (te lee el mando)
  attr_accessor :mg_meryl_codec                                       # el codec de antes del combate contra Meryl (sus llamadas: pausa.rb)
  attr_accessor :mg_other_pad                                         # ha usado el otro mando contra Mantis (lo dice al final, tirado)
end

module MGPort
  INV = { 2 => 8, 8 => 2, 4 => 6, 6 => 4 }                            # (la cruceta desconfigurada)
  WASD = { 8 => :W, 2 => :S, 4 => :A, 6 => :D }
  BLOCK = [Input::JUMPUP, Input::JUMPDOWN, Input::SPECIAL, Input::AUX1, Input::AUX2, Input::ACTION]   # (lo que hacen W A S D normalmente)
  module_function

  def mantis? = $game_temp&.mg_mantis
  def read? = mantis? && $PokemonSystem.mg_port == 1 && !@wasd && !@off   # (Mantis te lee el mando; off: un rato que lo suelta, MGMantisFx)
  class << self; attr_accessor :off; end
  def start = (@wasd = false; @off = false; $game_temp.mg_mantis = true)
  def stop = ($game_temp.mg_mantis = false; @off = false; $PokemonSystem.mg_port = 1)
  def toggle = ($PokemonSystem.mg_port = 3 - $PokemonSystem.mg_port)
  def ex?(sym, k) = Input.respond_to?(sym) && Input.send(sym, k)
  def wasd_dir(sym = :pressex?) = WASD.find { |_, k| ex?(sym, k) }&.first
  def wasd! = (@wasd = true)
  def wasd_held? = WASD.values.any? { |k| ex?(:pressex?, k) }
end

MenuHandlers.add(:options_menu, :mg_port, {
  "name"        => _INTL("Puerto del mando"),
  "order"       => 95,
  "type"        => EnumOption,
  "parameters"  => [_INTL("1"), _INTL("2")],
  "description" => _INTL("El puerto en el que está conectado el mando."),
  "get_proc"    => proc { next $PokemonSystem.mg_port - 1 },
  "set_proc"    => proc { |value, _scene| $PokemonSystem.mg_port = value + 1 }
})

module Input
  class << self
    alias __mg_port_dir4 dir4
    def dir4
      return __mg_port_dir4 if !MGPort.mantis?
      w = MGPort.wasd_dir
      return (MGPort.wasd!; w) if w
      d = __mg_port_dir4
      (MGPort.read? && d != 0) ? MGPort::INV[d] : d
    end

    alias __mg_port_dir8 dir8
    def dir8
      return __mg_port_dir8 if !MGPort.mantis?
      d = dir4
      return d if d != 0 || !MGPort.read?
      { 1 => 9, 3 => 7, 7 => 3, 9 => 1 }.fetch(__mg_port_dir8, 0)
    end

    %i[trigger? repeat? press?].each do |m|
      orig = :"__mg_port_#{m.to_s.chop}"                                   # (al reiniciar con F12, el de antes: PluginManager no protege
      alias_method orig, m unless method_defined?(orig) || private_method_defined?(orig)   #   los alias de nombre calculado)
      define_method(m) do |button|
        return send(orig, button) if !MGPort.mantis?
        return false if MGPort::BLOCK.include?(button) && MGPort.wasd_held?   # (W A S D solo mueven)
        if MGPort::INV.key?(button)
          k = MGPort::WASD[button]
          if MGPort.ex?(m == :press? ? :pressex? : m == :repeat? ? :repeatex? : :triggerex?, k)
            MGPort.wasd!; return true
          end
          return send(orig, MGPort.read? ? MGPort::INV[button] : button)
        end
        send(orig, button)
      end
    end
  end
end

#-------------------------------------------------------------------------------
# El combate: en el puerto 1 te lee el mando (los menus del combate, al reves); Select, en el menu de combate, cambia de puerto (como el
# menu de la Master Collection), y WASD tambien sirve
#-------------------------------------------------------------------------------
class Battle
  def mg_mantis? = trainerBattle? && @opponent&.any? { |t| t.trainer_type == :PSYCHOMANTIS }
end

# (Select en el menu de combate contra Mantis: cambia de puerto; lo llama el menu de batalla_info.rb)
module MGPort
  def self.battle_select(scene)
    toggle; pbSEPlay("GUI sel decision")
    scene.pbDisplayPausedMessage(_INTL("Has cambiado el mando al puerto {1}.", $PokemonSystem.mg_port))
  end
end

#-------------------------------------------------------------------------------
# El minijuego
#-------------------------------------------------------------------------------
module MGMantis
  MAP, SCENE_EV, MANTIS_EV, MERYL_EV = 97, 60, 61, 62
  OBJ_EVS = [63, 64, 65, 66]                                           # los objetos que lanza (charset mantis_objetos: una fila por objeto)
  HITS = [3, 1, 1]                                                     # golpes de cada fase
  CAMO, CAMO_GOGGLES = 12, 150                                         # opacidad invisible; con las gafas termicas
  TELE = 4.0..6.0                                                      # fase 1: cada cuanto cambia de sitio
  THROW = 1.6..2.6                                                     # fase 1: cada cuanto lanza un objeto
  AIM = 0.9                                                            # lo que tarda en salir hacia la casilla de Snake
  OBJ_HIT = 1.0 / 10                                                   # lo que quita un objeto si cae encima
  STUN = 6.0                                                           # aturdido por la granada aturdidora
  READ_AFTER = 8.0..20.0                                               # cuando empieza a leerte el mando (al azar: que no se vea venir)
  ORBIT_EVERY = 13.0..18.0                                             # el ataque giratorio: cada cuanto
  ORBIT_SPIN, ORBIT_GAP = 2.4, 0.45                                    #   girando a su alrededor; y entre un lanzamiento y otro
  ORBIT_R, ORBIT_TURN = 1.6, 5.0                                       #   radio (casillas) y giro (rad/s)
  SHOT_SPEED = 9.0                                                     #   casillas por segundo al lanzarlos
  MERYL_SPEED = 3                                                      # fase 2: Meryl marioneta va a por Snake
  MERYL_HIT = 1.0 / 8
  COUNT = 10.0                                                         # fase 3: segundos para quitarle la Poke Ball
  PEAK = 2
  module_function

  class << self; attr_reader :hits; end
  def active? = @on && $game_map&.map_id == MAP
  def mantis = $game_map.events[MANTIS_EV]
  def meryl = $game_map.events[MERYL_EV]
  def now = System.uptime
  def player_xy = [$game_player.x, $game_player.y]
  def dist(a, b) = (a[0] - b[0]).abs + (a[1] - b[1]).abs
  def free?(x, y) = $game_map.valid?(x, y) && $game_map.passable?(x, y, 0) && !$game_map.events.values.any? { |e| e.x == x && e.y == y && !e.through && e.character_name != "" }

  # area: las casillas de la sala por las que se mueve (x0, y0, x1, y1)
  def start(area)
    pbBGMPlay("Duel")
    @area = area; @on = true; @busy = false; @hits = 0; @phase = 1; @phase_hits = 0
    $game_temp.mg_mantis = false                                       # (al repetirlo tras perder, tampoco desde el principio)
    MGMantisFx.new_encounter
    @read_at = now + READ_AFTER.min + (rand * (READ_AFTER.max - READ_AFTER.min))
    @tiles = (area[0]..area[2]).to_a.product((area[1]..area[3]).to_a).select { |x, y| free?(x, y) }
    @objs = OBJ_EVS.map { |id| { id: id, state: :idle } }
    m = mantis; m.through = true; m.opacity = CAMO
    @state = :float; @tele_at = now + 3.0; @throw_at = now + 0.3; @stun_until = 0; @touch_at = 0
    @orbit = nil; @orbit_at = now + 10.0
    x0, _, _, y1 = area                                                # (el primer objeto, desde abajo a la izquierda)
    m.moveto(*(@tiles.min_by { |x, y| (x - x0) + (y1 - y) }))
  end

  # su presencia se apodera de Meryl (el pasillo corto): la camara aparece dentro de la sala (fx, fy), distorsionada, se queda un momento y
  # baja deprisa hasta ella; al llegar, la posee (possess) y, si no sigue poseida (keep), la vista vuelve a la normalidad
  def presence(id, fx, fy, pose, keep: false)
    e = $game_map.events[id]; m = $game_map
    x0, y0 = MGCam.target(fx, fy); x1, y1 = MGCam.target(e.x, e.y)
    MGWarp.on; pbSEPlay("Saint6", 70, 60); $game_screen.start_flash(Color.new(150, 80, 200, 200), 12)
    hold, dive = 0.7, 0.7; t0 = System.uptime
    loop do
      t = System.uptime - t0
      k = ((t - hold) / dive).clamp(0.0, 1.0); k *= k                     # (quieta y despues cada vez mas deprisa, hacia ella)
      m.display_x = (x0 + ((x1 - x0) * k)).round; m.display_y = (y0 + ((y1 - y0) * k)).round
      Graphics.update; Input.update; pbUpdateSceneMap
      break if t >= hold + dive
    end
    possess(id, pose)
    MGWarp.off if !keep
    MGCam.back(0.5)
  end

  # la posee: destello morado, su pose y la vista distorsionada (MGWarp, hasta MGWarp.off)
  def possess(id, graphic)
    e = $game_map.events[id]
    MGScene.pose(e, graphic); e.turn_down
    pbSEPlay("Saint6", 80, 50); $game_screen.start_flash(Color.new(150, 80, 200, 220), 16)
    MGWarp.on
  end

  # antes del combate contra Meryl llama el Coronel: el codec del menu se abre ya con su llamada y despues se puede llamar a quien se
  # quiera (las llamadas de este momento, en MGPause::STORY_CALLS) y mirar el equipo; al colgar, el combate
  def codec_menu
    pbSEPlay("MGS codec")
    t = System.uptime
    (Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t < 2.2
    $game_temp.mg_meryl_codec = true
    MGPause.ring("Coronel")
    $scene.call_menu
  ensure
    $game_temp.mg_meryl_codec = false
  end

  # su recuerdo (MGS1, mientras habla de su pasado): fundido a blanco, la vista distorsionada y Mantis solo en la misma sala, andando
  # despacio hacia la derecha hasta salir por la pared, desvaneciendose (from: donde empieza); sin nadie ni nada mas a la vista (los
  # objetos tampoco); off: fundido a blanco y todo como estaba
  def memory(on, from = nil)
    t = $game_screen; white = Tone.new(255, 255, 255, 0)
    t.start_tone_change(white, 12); pbWait(0.4)
    m = mantis; others = [$game_player, meryl]
    if on
      @memory_back = [m.x, m.y, m.character_name, m.direction]
      @memory_hidden = $game_map.events.values.select { |e| e.name == "Item" && !e.transparent && !e.character_name.to_s.empty? }   # (los objetos del suelo)
      (others + @memory_hidden).each { |c| c.transparent = true }
      m.moveto(*from); MGScene.pose(m, "mantis"); m.turn_right; m.instance_variable_set(:@mg_rise, 0); m.opacity = 255
      MGWarp.on
      t.start_tone_change(Tone.new(0, 0, 0, 0), 16); pbWait(0.5)
      steps = $game_map.width - 1 - from[0]                            # (hasta la pared de la derecha y, atravesandola, se va desvaneciendo)
      fade = [[37], [3], [42, [110]], [15, [6]], [42, [0]]]          # (la ultima, ya en la pared: la atraviesa y desaparece)
      m.force_move_route(MGDetour.route([RPG::MoveCommand.new(29, [1])] + Array.new(steps - 1) { RPG::MoveCommand.new(3) } +
                                        fade.map { |c, a| RPG::MoveCommand.new(c, a || []) }, false))   # (despacio)
    else
      MGWarp.off
      x, y, g, d = @memory_back
      m.moveto(x, y); MGScene.pose(m, g); m.turn_generic(d); m.opacity = 255; m.through = true
      (others + @memory_hidden).each { |c| c.transparent = false }
      t.start_tone_change(Tone.new(0, 0, 0, 0), 16); pbWait(0.5)
    end
  end

  # MGS1: Mantis te cambia el canal de la tele. Pantalla negra con el rotulo HIDEO (en vez de VIDEO) arriba a la derecha, en el verde del
  # menu de la tele: grande y despues pequeno; letras de bloques (5x7, como las de un televisor)
  HIDEO = { "H" => %w[X...X X...X X...X XXXXX X...X X...X X...X], "I" => %w[XXX .X. .X. .X. .X. .X. XXX],
            "D" => %w[XXXX. X...X X...X X...X X...X X...X XXXX.], "E" => %w[XXXXX X.... X.... XXXX. X.... X.... XXXXX],
            "O" => %w[.XXX. X...X X...X X...X X...X X...X .XXX.] }
  def hideo(beep: false)                                               # (beep: el pitido de sin senal, cuando vuelve en mitad de la pelea)
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 999_000
    spr = Sprite.new(vp); spr.bitmap = Bitmap.new(w, h)
    vol = (Audio.bgm_volume rescue 100); Audio.bgm_set_volume(0) rescue nil   # (se corta todo, como al cambiar de canal)
    pbSEPlay("MGS sin senal") if beep
    [[7, 1.4], [4, 1.4]].each do |c, secs|                             # (tamano del bloque en px y lo que dura)
      b = spr.bitmap; b.fill_rect(0, 0, w, h, Color.new(0, 0, 0))
      adv = ->(g) { ((g[0].length + 1) * c) + (c / 2) }                   # (trazo de bloque y medio, grueso; y su hueco entre letras)
      tw = HIDEO.values.sum { |g| adv.(g) } - c; x = w - tw - (c * 3); y = c * 3
      "HIDEO".each_char do |ch|
        g = HIDEO[ch]
        g.each_with_index { |row, gy| row.each_char.with_index { |px, gx| b.fill_rect(x + (gx * c), y + (gy * c), c * 3 / 2, c * 3 / 2, Color.new(0, 210, 0)) if px == "X" } }
        x += adv.(g)
      end
      t = System.uptime
      (Graphics.update; Input.update) while System.uptime - t < secs
    end
    Audio.bgm_set_volume(vol) rescue nil
    spr.bitmap.dispose; spr.dispose; vp.dispose
  end

  # su lectura de mente (MGS1: rompe la cuarta pared leyendo la tarjeta de memoria; aqui, la partida): las frases del guion espanol,
  # con los datos de verdad
  def mind_read
    lines = [_INTL("Mantis: Eres un hombre muy metódico... De los que siempre comprueba las ruedas antes de irse. Eres un guerrero habilidoso, y bueno para esta misión de infiltración... Tienes mucho cuidado con las trampas."),
             _INTL("Mantis: ¿Sigues sin creerme? Ahora leeré en tu alma con más intensidad.")]
    saves = ($stats.save_count rescue 0)
    lines << (saves < 10 ? _INTL("Mantis: Umm. No has guardado la partida a menudo. Eres un poco irresponsable.") :
                           _INTL("Mantis: Umm. Has guardado la partida {1} veces. O eres muy cauto, o bien eres un cobarde...", saves))
    h = (($stats.play_time rescue 0) / 3600).to_i
    lines << _INTL("Mantis: Llevas {1} horas en Shadow Moses... y aún no sabes a qué te enfrentas.", h) if h > 0
    boxed = 0; ($PokemonStorage.maxBoxes rescue 0).times { |b| boxed += $PokemonStorage[b].nitems rescue 0 }
    lines << (boxed == 0 ? _INTL("Mantis: Umm... tu caja de Pokémon está vacía. Tu memoria está totalmente limpia.") :
                           _INTL("Mantis: Veo {1} Pokémon encerrados en tu caja... esperando a que vuelvas a por ellos.", boxed))
    lead = $player.first_able_pokemon
    lines << _INTL("Mantis: Tu {1} confía ciegamente en ti. También puedo leer su mente.", lead.name) if lead
    if MGRumble.available?                                             # (lo del mando en el suelo, solo con un mando que vibre: MGS1)
      lines << _INTL("Mantis: ¿Sigues sin creerme aún? Te demostraré mis poderes psicokinéticos. Pon tu controlador en el suelo. Ponlo lo más plano que puedas... eso es.")
      lines << _INTL("Mantis: Ahora moveré el controlador solo con el poder de mi voluntad.")
    end
    lines
  end

  # la cuenta atras de la fase 3, arriba en medio (nil: se quita)
  def countdown(left)
    if !left
      @count&.bitmap&.dispose; @count&.dispose; @count = nil
      return
    end
    if !@count
      @count = Sprite.new; @count.z = 99_000; @count.bitmap = Bitmap.new(120, 48); pbSetSystemFont(@count.bitmap)
      @count.x = (Graphics.width - 120) / 2; @count.y = 8
    end
    n = [left.ceil, 0].max
    return if @count_n == n
    @count_n = n; b = @count.bitmap; b.clear
    b.fill_rect(0, 0, 120, 48, Color.new(20, 16, 30, 160))
    pbDrawTextPositions(b, [[n.to_s, 60, 10, :center, n <= 3 ? Color.new(240, 120, 140) : Color.new(232, 224, 248), Color.new(30, 20, 40)]])
  end

  def stop
    @on = false
    countdown(nil)
    end_orbit
    MGHint.show(nil)
  end

  def finish
    stop
    (MGPort.start; @read_at = nil) if @read_at                         # (en el combate te lee el mando, aunque haya acabado antes)
    $game_self_switches[[MAP, SCENE_EV, "B"]] = true
    $game_map.need_refresh = true
  end

  def stun! = (@stun_until = now + STUN if active? && @phase == 1)
  def update
    (@bars ||= MGBars.new).boss(active?, "MANTIS", 1 - (@hits.to_i / HITS.sum.to_f))   # (la vida: barras.rb; sus tres fases)
    return if @busy
    @busy = true
    begin
      tick
    ensure
      @busy = false
    end
  end

  def tick
    if @on && $game_map.map_id != MAP                                # (se ha ido del mapa: la escena vuelve a empezar)
      stop; MGPort.stop; $game_self_switches[[MAP, SCENE_EV, "A"]] = false
    end
    MGHint.show(active? && !pbMapInterpreterRunning? && !$game_temp.message_window_showing && target_xy ? ["boton_a", @phase == 3 ? _INTL("Quitársela") : _INTL("Golpear")] : nil) if @on || @hinted
    @hinted = @on
    return if !active? || pbMapInterpreterRunning?
    (MGPort.start; @read_at = nil) if @read_at && now >= @read_at       # (desde aqui, en el puerto 1, el mando al reves)
    @objs.each { |o| update_obj(o) }
    case @phase
    when 1 then phase1
    when 2 then phase2
    when 3 then phase3
    end
  end

  #----------------------------------------------------------------------------- fase 1
  def phase1
    m = mantis
    stunned = now < @stun_until
    m.opacity = stunned ? 255 : (MGMines.goggles? ? CAMO_GOGGLES : CAMO)
    if @orbit
      @orbit[:objs].each { |o| o[:st] = :fade if stunned && o[:st] == :spin }   # (aturdido, suelta los que giran)
      return update_orbit
    end
    return if stunned
    if now >= @orbit_at                                                # (le toca el giratorio: deja de lanzar hasta tener los cuatro)
      start_orbit if @objs.all? { |o| o[:state] == :idle }
      return
    end
    teleport(m) if now >= @tele_at && !m.moving?
    throw_obj if now >= @throw_at
  end

  def teleport(m, xy = nil)
    xy ||= @tiles.reject { |t| dist(t, player_xy) < 3 || !free?(*t) }.sample
    return if !xy
    pbSEPlay("Saint6", 60)
    m.moveto(*xy); m.turn_toward_player
    @tele_at = now + TELE.min + (rand * (TELE.max - TELE.min))
  end

  # un objeto vuela desde donde esta Mantis hacia la casilla de Snake: primero se marca, luego cae
  def throw_obj
    o = @objs.find { |ob| ob[:state] == :idle }
    @throw_at = now + THROW.min + (rand * (THROW.max - THROW.min))
    return if !o
    m = mantis; ev = $game_map.events[o[:id]]
    ev.moveto(m.x, m.y); ev.opacity = 255; ev.through = true; ev.turn_generic([2, 4, 6, 8].sample)   # (que objeto: su fila)
    o[:target] = player_xy; o[:state] = :aim; o[:t] = now
    pbSEPlay("Saint6", 50)
  end

  def update_obj(o)
    ev = $game_map.events[o[:id]]
    case o[:state]
    when :aim
      return if now < o[:t] + AIM
      ev.jump(o[:target][0] - ev.x, o[:target][1] - ev.y); ev.jump_speed = 3
      ev.instance_variable_set(:@jump_peak, PEAK * Game_Map::TILE_HEIGHT)
      o[:state] = :jump
    when :jump
      return if ev.jumping?
      $game_screen.start_shake(4, 12, 8); pbSEPlay("Player bump")
      if player_xy == o[:target]
        pbMGHurtParty(OBJ_HIT)
        hit_line
      end
      o[:state] = :fade; o[:t] = now
    when :fade
      ev.opacity = [255 - ((now - o[:t]) * 400).to_i, 0].max
      (o[:state] = :idle; ev.moveto(0, 0)) if ev.opacity == 0
    end
  end

  # su ataque giratorio (MGS1): coge los cuatro objetos, los hace girar a su alrededor (si tocan a Snake, le dañan) y se los lanza deprisa,
  # uno tras otro, a donde esta en ese momento
  def start_orbit
    @orbit = { t0: now, last: now, objs: @objs.each_with_index.map { |o, i|
      o[:state] = :orbit; ev = $game_map.events[o[:id]]
      ev.mg_fly = true; ev.opacity = 255; ev.through = true; ev.turn_generic([2, 4, 6, 8][i])   # (un objeto distinto cada uno: su fila)
      { o: o, ev: ev, ang: i * Math::PI / 2, st: :spin, x: mantis.x, y: mantis.y }
    } }
    pbSEPlay("Saint6", 80, 70)
  end

  def update_orbit
    m = mantis; t = now - @orbit[:t0]; dt = now - @orbit[:last]; @orbit[:last] = now
    @orbit[:objs].each_with_index do |s, i|
      case s[:st]
      when :spin
        if t >= ORBIT_SPIN + (i * ORBIT_GAP)                            # (sale hacia Snake)
          dx, dy = $game_player.x - s[:x], $game_player.y - s[:y]; d = Math.hypot(dx, dy); d = 1 if d == 0
          s[:v] = [dx / d * SHOT_SPEED, dy / d * SHOT_SPEED]; s[:st] = :shot; s[:t] = now
          pbSEPlay("Battle throw")
        else
          a = s[:ang] + (t * ORBIT_TURN)
          s[:x] = m.x + (Math.cos(a) * ORBIT_R); s[:y] = m.y + (Math.sin(a) * ORBIT_R)
        end
      when :shot
        s[:x] += s[:v][0] * dt; s[:y] += s[:v][1] * dt
        x0, y0, x1, y1 = @area
        s[:st] = :fade if now - s[:t] > 2.0 || s[:x] < x0 - 1 || s[:x] > x1 + 1 || s[:y] < y0 - 1 || s[:y] > y1 + 1
      when :fade
        s[:ev].opacity = [s[:ev].opacity - (dt * 600).to_i, 0].max
        s[:st] = :done if s[:ev].opacity == 0
      end
      ev = s[:ev]
      ev.instance_variable_set(:@x, s[:x].round); ev.instance_variable_set(:@y, s[:y].round)
      ev.instance_variable_set(:@real_x, s[:x] * Game_Map::REAL_RES_X); ev.instance_variable_set(:@real_y, s[:y] * Game_Map::REAL_RES_Y)
      next if !%i[spin shot].include?(s[:st]) || [ev.x, ev.y] != player_xy || now < @touch_at   # (le da: tambien girando)
      @touch_at = now + 1.0
      $game_screen.start_shake(4, 12, 8); pbSEPlay("Player bump"); pbMGHurtParty(OBJ_HIT)
      s[:st] = :fade if s[:st] == :shot
    end
    return if @orbit[:objs].any? { |s| s[:st] != :done }
    end_orbit
    @orbit_at = now + ORBIT_EVERY.min + (rand * (ORBIT_EVERY.max - ORBIT_EVERY.min)); @throw_at = now + 1.5
  end

  def end_orbit
    @orbit&.dig(:objs)&.each { |s| s[:ev].mg_fly = false; s[:ev].opacity = 0; s[:ev].moveto(0, 0); s[:o][:state] = :idle }
    @orbit = nil
  end

  def hit_line
    @hit_lines ||= [_INTL("Mantis: ¡Es inútil! Puedo leer todos tus pensamientos."), _INTL("Mantis: ¿Lo ves? Sé lo que vas a hacer antes que tú.")]
    pbMessage(@hit_lines.shift) if @hit_lines.any? && rand < 0.5
  end

  #----------------------------------------------------------------------------- fase 2: Meryl, marioneta
  def phase2
    e = meryl
    return if e.moving?
    if dist([e.x, e.y], player_xy) == 1
      @meryl_hit_at ||= now + 0.8
      return if now < @meryl_hit_at
      @meryl_hit_at = now + 1.6
      e.turn_toward_player; pbSEPlay("Battle damage normal"); pbMGHurtParty(MERYL_HIT)
      return
    end
    @meryl_hit_at = nil
    dir = MGGuard.step_toward(e, *player_xy)
    e.move_generic(dir) if dir
  end

  #----------------------------------------------------------------------------- fase 3: la Poke Ball en la sien
  def phase3
    left = @count_until - now
    countdown(left)
    return if left > 0
    pbSEPlay("Battle damage super"); $game_screen.start_flash(Color.new(140, 80, 200, 200), 12)
    pbMessage(_INTL("Mantis: ¡Demasiado tarde!"))
    pbMGHurtParty(1.0 / 4)
    start_phase3                                                       # (vuelve a empezar)
  end

  def start_phase3
    e = meryl
    spot = @tiles.select { |t| dist(t, player_xy) >= 6 && free?(*t) }.sample || @tiles.sample
    e.moveto(*spot); MGScene.pose(e, "meryl_sien"); e.turn_down
    @count_until = now + COUNT
  end

  #----------------------------------------------------------------------------- el boton A
  def target_xy
    return nil if !active? || $game_player.moving?
    t = @phase == 1 ? mantis : meryl
    return nil if !t || t.character_name.to_s.empty?
    px, py = player_xy                                                 # (Mantis flota, mas arriba de su casilla, y se le puede pisar: vale
    near = @phase == 1 ? (px - t.x).abs <= 1 && py.between?(t.y - 2, t.y + 1) : dist([t.x, t.y], player_xy) == 1   # todo alrededor)
    near ? [t.x, t.y] : nil
  end

  def punch
    return false if @busy || !target_xy
    @busy = true
    begin
      p = $game_player; t = @phase == 1 ? mantis : meryl
      p.turn_generic(t.x > p.x ? 6 : t.x < p.x ? 4 : t.y > p.y ? 2 : 8)
      pbSEPlay("Battle damage super"); $game_screen.start_shake(4, 10, 6); MGRumble.pulse(200, 0.6)
      @hits += 1; @phase_hits += 1
      case @phase
      when 1
        t.opacity = 255; pbWait(0.2)
        pbMessage([_INTL("Mantis: ¡Uff! ...¿Cómo has podido...?"), _INTL("Mantis: ¡Imposible! ¡No he podido leerte!"), nil][@phase_hits - 1]) if @phase_hits < HITS[0]
        if @phase_hits >= HITS[0] then to_phase2
        else teleport(t); @stun_until = 0
        end
      when 2
        MGScene.pose(t, "meryl_desmayada"); t.turn_down
        pbMessage(_INTL("Mantis: De hecho eres poderoso, pero conozco tu punto débil. ¡Meryl, colócate donde él pueda verte y sáltate la tapa de los sesos!"))
        @phase = 3; @phase_hits = 0
        start_phase3
        pbMessage(_INTL("Snake: ¡No! ¡No lo hagas! ¡Meryl!"))
      when 3
        countdown(nil)
        MGScene.pose(t, "meryl_desmayada"); t.turn_down
        pbMessage(_INTL("Mantis: ¡¡No!! ¡¡Imposible!! ¡¡Noo!!"))
        finish
      end
    ensure
      @busy = false
    end
    true
  end

  def to_phase2
    end_orbit
    @objs.each { |o| o[:state] = :fade; o[:t] = now }
    m = mantis; e = meryl
    pbMessage(_INTL("Mantis: ¡Basta de juegos!"))
    m.opacity = 255
    e.moveto(*(@tiles.select { |t| dist(t, player_xy) >= 4 }.sample || @tiles.sample))
    MGScene.pose(e, "meryl_marioneta"); e.through = false; e.move_speed = MERYL_SPEED
    pbSEPlay("Saint6")
    pbWait(0.6)
    MGScene.pose(e, "meryl_ataca")
    @phase = 2; @phase_hits = 0
  end
end

class Scene_Map
  alias __mg_mantis_update_spritesets updateSpritesets unless method_defined?(:__mg_mantis_update_spritesets) || private_method_defined?(:__mg_mantis_update_spritesets)
  def updateSpritesets(*args)
    __mg_mantis_update_spritesets(*args)
    MGMantis.update
  end
end

class Game_Player
  alias __mg_mantis_update update unless method_defined?(:__mg_mantis_update) || private_method_defined?(:__mg_mantis_update)
  def update
    MGMantis.punch if Input.trigger?(Input::USE) && MGMantis.active? && !pbMapInterpreterRunning?
    __mg_mantis_update
  end
end

# Psycho Mantis trastea la consola mientras se le combate (el minijuego y el combate Pokemon): de vez en cuando, al azar, pausa el juego
# (la pantalla de la tecla P, que se quita sola) o cambia el canal (HIDEO, con el pitido de sin senal); y, una vez que te lee el mando, lo
# suelta un rato y lo vuelve a coger un par de veces (largo rato leyendolo, poco soltandolo)
module MGMantisFx
  TRICK_EVERY = 30.0..55.0                                             # cada cuanto, uno de sus trucos
  READ_ON, READ_OFF, OFFS = 40.0..70.0, 12.0..20.0, 2                  # leyendo el mando / soltandolo / cuantas veces lo suelta
  module_function

  def battle=(on); @battle = on; reset if on; end
  def reset = (@trick_at = @flip_at = nil; @offs = 0; @was_read = false)
  def new_encounter = (reset; @told = false)                         # (lo de que no puede leerle, una vez por encuentro)
  def on? = @battle || (defined?(MGMantis) && MGMantis.active?)
  def rnd(r) = r.min + (rand * (r.max - r.min))

  def tick
    return if @busy
    return reset if !on?
    now = System.uptime
    read = MGPort.read?                                                # (ha cambiado de puerto o mueve con WASD: no puede leerle, MGS1; al final lo dice)
    if @was_read && !read && !MGPort.off && !$game_temp.message_window_showing && !@told
      @told = true; @busy = true
      begin
        pbMessage(_INTL("Mantis: ¡¿Qué?! ¡No puedo leer tu mente!"))
        $game_temp.mg_other_pad = true
      ensure
        @busy = false
      end
    end
    @was_read = read
    if MGPort.mantis?                                                  # (el mando al reves, intermitente)
      @flip_at ||= now + rnd(READ_ON)
      if now >= @flip_at && (MGPort.off || @offs.to_i < OFFS)
        MGPort.off = !MGPort.off
        @offs = @offs.to_i + 1 if MGPort.off
        @flip_at = now + rnd(MGPort.off ? READ_OFF : READ_ON)
      end
    end
    @trick_at ||= now + rnd(TRICK_EVERY)
    return if now < @trick_at
    @busy = true
    begin
      rand < 0.5 ? MGFreeze.freeze(2.0 + (rand * 2)) : MGMantis.hideo(beep: true)
    ensure
      @busy = false
      @trick_at = System.uptime + rnd(TRICK_EVERY)
    end
  end
end

class Battle
  alias __mg_fx_pbStartBattle pbStartBattle unless method_defined?(:__mg_fx_pbStartBattle) || private_method_defined?(:__mg_fx_pbStartBattle)
  def pbStartBattle(*args)
    MGMantisFx.battle = mg_mantis?
    __mg_fx_pbStartBattle(*args)
  ensure
    MGMantisFx.battle = false
  end
end

# La vista distorsionada de Mantis (ondas y tinte morado), mientras dura: cada fotograma, una foto de la pantalla sin los mensajes
# (las ventanas se ocultan un instante) en un sprite con ondas, por encima del mapa y por debajo de los mensajes. Con under, solo el mapa
# (el aire caliente del alto horno: calor_horno.rb): por debajo de la mascara de las salas, del radar (que se oculta en la foto) y de
# todo lo demas, y sin onda mientras hay un menu, un mensaje, el codec o un destello (su foto los llevaria, ondulados, debajo de ellos)
module MGWarp
  module_function

  def on? = !!@spr && !@spr.disposed?
  def on(amp: 5, length: 96, speed: 600, color: Color.new(110, 50, 160, 70), under: false, opacity: 255, drift: nil)   # (opacity: sobre la
    #                                                                       vista sin ondas, a media fuerza; drift: la onda se mueve, tantos
    #                                                                       grados por segundo: este motor no le avanza la fase sola)
    return if on?
    w, h = Graphics.width, Graphics.height; @under = under; @drift = drift
    @vp = Viewport.new(0, 0, w, h); @vp.z = under ? 50 : 99_998
    @spr = Sprite.new(@vp)
    @spr.ox = w / 2; @spr.x = w / 2; @spr.zoom_x = 1.04 if amp > 2       # (algo mas ancha: las ondas no dejan ver los bordes)
    @spr.wave_amp = amp; @spr.wave_length = length; @spr.wave_speed = speed; @spr.color = color if color; @spr.opacity = opacity
    @wins = under ? ObjectSpace.each_object(SpriteWindow).reject(&:disposed?) : []   # (con under, tambien las que ya estaban)
  end
  def held? = $game_temp.in_menu || $game_temp.message_window_showing || MGCodec.busy? || $game_screen.flash_color.alpha > 0

  def off
    return if !on?
    @spr.bitmap&.dispose; @spr.dispose; @vp.dispose; @spr = @vp = @wins = nil
  end

  def track(win) = (@wins << win if on?)

  def tick
    return if !on? || @busy
    return @spr.visible = false if @under && held?
    @busy = true
    @wins.reject!(&:disposed?); shown = @wins.select(&:visible); shown.each { |w| w.visible = false }
    radar = (MGRadar.viewport if @under); seen = radar&.visible; radar.visible = false if radar
    @spr.visible = false; bmp = Graphics.snap_to_bitmap; @spr.visible = true
    shown.each { |w| w.visible = true }; radar.visible = seen if radar
    @spr.bitmap&.dispose; @spr.bitmap = bmp; @spr.update
    @spr.wave_phase = (System.uptime * @drift) % 360 if @drift
  ensure
    @busy = false
  end
end

class SpriteWindow
  alias __mg_warp_initialize initialize unless method_defined?(:__mg_warp_initialize) || private_method_defined?(:__mg_warp_initialize)
  def initialize(*args)
    __mg_warp_initialize(*args)
    MGWarp.track(self)
  end
end

module Graphics
  class << self
    alias __mg_warp_update update unless method_defined?(:__mg_warp_update) || private_method_defined?(:__mg_warp_update)
    def update(*args)
      MGWarp.tick
      MGMantisFx.tick
      __mg_warp_update(*args)
    end
  end
end
