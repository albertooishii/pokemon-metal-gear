#===============================================================================
# Pokemon Metal Gear: la tortura de Ocelot (MGS1, cap. 15) en la sala de tortura (mapa 100; la escena: tools/tortura_events.rb).
# Cuatro descargas, cada una mas larga y mas fuerte, con Ocelot hablando entre ellas. Mientras pasa la corriente, la vida de Snake
# (VIDA, arriba a la izquierda: MGBars) baja sin parar, mas cuanta mas le queda: el boton A, pulsado sin parar, la recupera, y la barra
# se queda donde la sostiene lo que se pulsa (rapido, alta; despacio, al suelo). Con el boton B, Snake se rinde (como en MGS1: acaba su
# sufrimiento, pero Meryl morira: SW_SUBMIT, el final con Otacon). Abajo, los dos botones (MGHint), como en MGS1. Con autodisparo
# (pulsaciones tan regulares que no son de nadie), Ocelot lo sabe: la vida cae entera y GAME OVER (como en The Twin Snakes, con
# cualquier mando; en MGS1 solo lo detectaba con un mando concreto de PlayStation). Si la vida se acaba,
# GAME OVER (la pagina G de la escena: al continuar, la tortura otra vez). Entre descargas recobra el aliento.
#   MGTorture.session -> :survived, :submitted o :dead (y MGTorture.result)
#===============================================================================
module MGTorture
  SNAKE_EV = 1                                                         # Snake atado (tools/tortura_events.rb, SNAKE_T)
  SW_SUBMIT = 198                                                      # Snake se rindio: Meryl muere
  SHOCKS = [4.0, 6.0, 8.0, 10.0]                                       # segundos de cada descarga
  BASE = [0.20, 0.24, 0.28, 0.32]                                      # lo que quita la corriente por segundo (cada descarga, mas)...
  HURT = 0.5                                                           # ...y esto por la vida que le queda (sin pulsar, se acaba en 2,5 s; a 5
  PUSH = 0.06                                                          #   pulsaciones por segundo, muere; a 6, aguanta por poco; a 10, a la mitad)
  BREATH = 0.15                                                        # lo que recobra entre descarga y descarga
  GAP = 0.06                                                           # (a menos de esto de la anterior, una pulsacion no cuenta)
  ZAP_BOX = [176, 72, 128, 124]                                        # los rayos de la maquina (px del mapa): lo que ocupa, x, y, ancho y alto;
  ELECTRODES = [[206, 96], [274, 96], [222, 150], [258, 150], [196, 128], [284, 128]]   #   de las abrazaderas de munecas y tobillos y de
  BODY = [240, 118]                                                    #   los pilares al cuerpo de Snake
  TURBO = [10, 0.06, 0.13]                                             # autodisparo: 10 intervalos seguidos a menos de un 6 % de su media, y
                                                                       #   rapidos (de menos de 0,13 s): eso no lo hace nadie con el dedo (muere)
  PAUSE = 1.2                                                          # segundos sin hacer caso a los botones al acabar cada una
  module_function

  def result = @result
  def session
    @life = 1.0; @result = nil; @bars ||= MGBars.new
    [nil, _INTL("Ocelot: ¿Qué te ha parecido eso? ¿Le damos otra vez?"), _INTL("Ocelot: ¿Has tenido bastante? Aún no hemos acabado."),
     _INTL("Ocelot: ¿Aún aguantas? ¿Quieres que siga? ¿Resistirás una vez más?")].each_with_index do |line, i|
      bar
      pbMessage(line) if line
      shock(i)
      break if @result
      breathe
    end
    @bars.hide
    $game_switches[SW_SUBMIT] = true if @result == :submitted
    @result ||= :survived
  end

  def bar = @bars.show([[_INTL("VIDA"), @life]])
  def snake = $game_map.events[SNAKE_EV]
  def tick
    Graphics.update; Input.update; pbUpdateSceneMap
  end

  def shock(i)                                                         # una descarga: se retuerce entre destellos; A recupera, B se rinde
    secs = SHOCKS[i]
    MGHint.show([["boton_a", _INTL("Restaurar vida")], ["boton_b", _INTL("Rendirse")]])
    pbSEPlay("Anim/PRSFX- Discharge", 80)
    $game_screen.start_shake(2, 25, (secs * 20).round)
    t0 = last = System.uptime; buzz = t0 + 1.0; flash = t0; pressed = -1.0; gaps = []
    loop do
      tick
      now = System.uptime; @life -= (BASE[i] + (HURT * @life)) * (now - last); last = now
      if Input.trigger?(Input::USE) && now - pressed >= GAP
        gaps << now - pressed if pressed > 0; gaps.shift if gaps.size > TURBO[0]; pressed = now
        @life = turbo?(gaps) ? 0.0 : [@life + PUSH, 1.0].min           # (con autodisparo, la vida entera fuera)
      end
      (@result = :submitted; break) if Input.trigger?(Input::BACK)
      (@life = 0.0; @result = :dead; break) if @life <= 0
      (pbSEPlay("Anim/GEN8- Electricity1", 70); buzz = now + 1.2) if now >= buzz
      ($game_screen.start_flash(Color.new(200, 225, 255, rand(60..140)), rand(2..4)); MGRumble.pulse(400, rand(0.6..1.0)); flash = now + rand(0.12..0.35)) if now >= flash   # (y el mando, a sacudidas)
      snake.x_offset = rand(-2..2); MGScene.frame(SNAKE_EV, rand < 0.7 ? 1 : 0)   # (los ojos, cerrados casi siempre)
      zap
      bar
      break if now - t0 >= secs
    end
    pbSEStop; MGRumble.stop; MGHint.show(nil); zap(false); snake.x_offset = 0; $game_screen.start_shake(2, 25, 0); MGScene.frame(SNAKE_EV, 1)
    bar
    wait(@result == :dead ? 1.5 : 0.4)
  end

  # los rayos que saltan en la maquina mientras pasa la corriente (como los del pasillo electrificado: MGCurrent.draw_bolt), en zigzag de
  # sus abrazaderas y pilares al cuerpo de Snake, por encima de el
  def zap(on = true)
    return (@zap&.bitmap&.dispose; @zap&.dispose; @zap = nil) if !on
    x0, y0, w, h = ZAP_BOX
    if !@zap || @zap.disposed?
      @zap = Sprite.new(Spriteset_Map.viewport); @zap.bitmap = Bitmap.new(w, h); @zap.z = 3000; @zap_next = 0
    end
    @zap.x = x0 - ($game_map.display_x / Game_Map::X_SUBPIXELS); @zap.y = y0 - ($game_map.display_y / Game_Map::Y_SUBPIXELS)
    return if System.uptime < @zap_next
    @zap_next = System.uptime + 0.12; b = @zap.bitmap; b.clear
    ELECTRODES.sample(rand(2..3)).each do |ex, ey|
      MGCurrent.arc(b, ex - x0, ey - y0, BODY[0] + rand(-14..14) - x0, BODY[1] + rand(-16..16) - y0)
    end
  end

  def turbo?(gaps)                                                     # (los intervalos entre pulsaciones, tan iguales y tan cortos: una maquina)
    n, tol, fast = TURBO
    return false if gaps.size < n
    mean = gaps.sum / n
    mean < fast && gaps.all? { |g| (g - mean).abs < mean * tol }
  end

  def breathe                                                          # recobra un poco de aliento (sin hacer caso a los botones)
    t0 = System.uptime; from = @life; to = [@life + BREATH, 1.0].min
    loop do
      tick
      k = [(System.uptime - t0) / PAUSE, 1].min; @life = from + ((to - from) * k); bar
      break if k >= 1
    end
    MGScene.frame(SNAKE_EV, 0)
  end

  def wait(secs)
    t0 = System.uptime
    tick while System.uptime - t0 < secs
  end
end

#===============================================================================
# El equipo de Snake (MGS1): Ocelot se lo requisa al capturarle (la emboscada de la puerta 6, tools/pasillo_events.rb: sus Pokemon y su
# mochila, con lo registrado al boton Select) y lo guarda en su maletin, en un rincon de la sala de tortura; al abrirlo tras la fuga,
# lo recupera todo (junto con lo que haya cogido entretanto, y la bomba que Ocelot le ha escondido entre sus cosas: MGBomb). Mientras, va sin camiseta (el traje esta en el maletin): sus SPRITES, en vez de
# los suyos (escenas.rb, como la capucha), y su retrato del codec.
#===============================================================================
module MGGear
  SPRITES = { "snake_walk" => "snake_sin", "snake_run" => "snake_sin", "snake_crouch" => "snake_sin_crouch" }
  module_function
  def taken? = !$PokemonGlobal&.mg_gear.nil?
  def take(party: true)                                               # party: false, solo la mochila (Liquid, sobre REX: el combate es con
    if taken?                                                         #   tus Pokemon)
      g = $PokemonGlobal.mg_gear                                       # (ya requisado con los Pokemon, en una partida de antes del
      ($player.party = g[0]; g[0] = []) if !party && $player.party.empty?   #   cambio: se los devuelve)
      return
    end
    $PokemonGlobal.mg_gear = [party ? $player.party : [], $bag]
    $player.party = [] if party; $bag = PokemonBag.new
  end
  def give_back(bomb: true)                                           # bomb: la que Ocelot esconde entre sus cosas (no, la vez de Liquid, sobre REX)
    return if !taken?
    party, bag = $PokemonGlobal.mg_gear
    $bag.pockets.each { |p| p&.each { |it, n| bag.add(it, n) } }
    bag.add(:TIMEBOMB) if bomb
    all = party + $player.party; $bag = bag                          # (lo que se le haya unido mientras, detras: Mew, sobre REX)
    $player.party = all.first(Settings::MAX_PARTY_SIZE)
    all.drop(Settings::MAX_PARTY_SIZE).each do |pk|                    # (sin sitio en el equipo: a la caja, con su aviso)
      box = $PokemonStorage.pbStoreCaught(pk)
      pbMessage(_INTL("{1} ha sido enviado a la Caja \"{2}\".", pk.name, $PokemonStorage[box].name)) if box >= 0
    end
    $PokemonGlobal.mg_gear = nil
    MGReady.sweep
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_gear                                              # [equipo, mochila] requisados (MGGear)
end

#===============================================================================
# La fuga de la celda (MGS1, cap. 17; la escena: tools/tortura_events.rb), tras la visita de Otacon, de tres maneras: el Ketchup (usado
# dentro de la celda: Snake se tumba en el "charco de sangre" y Johnny entra), esconderse bajo el catre un rato (Johnny, al no verle,
# entra a buscarle: la pista de Naomi, "¿Por que no intentas desaparecer?") o esperar mucho (el Ninja deja a Johnny en el suelo y abre).
# En las dos primeras, cara a cara, se le puede noquear (knockout?); si no, se va al aseo con dolor de estomago.
#===============================================================================
module MGCell
  CELL = [5, 21, 11, 25]                                               # la celda (tools/blocks/tortura_blocks.py, CELL)
  JOHNNY = 26                                                          # (tortura_events.rb, JOHNNY_T)
  SW_VISIT, SW_OPEN = 206, 202                                         # la visita de Otacon, hecha; la celda, abierta
  HIDE_SECS = 4.0                                                      # escondido bajo el catre, lo que tarda Johnny en echarle en falta
  KO_SECS, KO_HITS = 3.0, 3                                            # cara a cara: para noquearle, tantos golpes (boton A) en tantos segundos
  module_function

  def in_cell?(x = $game_player.x, y = $game_player.y) = x.between?(CELL[0], CELL[2]) && y.between?(CELL[1], CELL[3])
  def johnny = $game_map.events[JOHNNY]
  def ready? = $game_map&.map_id == 100 && $game_switches[SW_VISIT] && !$game_switches[SW_OPEN] && MGGear.taken? && in_cell?
  def under? = ($game_map.terrain_tag($game_player.x, $game_player.y).id == :Crawl rescue false)

  # escondido bajo el catre, quieto o no, sin una escena en marcha: cuanto lleva (Johnny no le ve)
  def hidden_long?
    return (@since = nil; false) if !ready? || !under? || pbMapInterpreterRunning?
    @since ||= System.uptime
    System.uptime - @since >= HIDE_SECS
  end

  # una casilla libre de la celda junto a Snake (o a quien sea), donde se pone Johnny
  def beside(ch = $game_player)
    [[0, -1], [-1, 0], [1, 0], [0, 1]].map { |dx, dy| [ch.x + dx, ch.y + dy] }.find do |x, y|
      in_cell?(x, y) && $game_map.passable?(x, y, 0) && !$game_map.terrain_tag(x, y).id.equal?(:Crawl) &&
        $game_map.events.each_value.none? { |e| e.x == x && e.y == y && !e.through }
    end || [ch.x, ch.y - 1]
  end

  def scene(name) = $game_map.events.each_value.find { |e| e.name == name }

  # cara a cara, Snake puede noquearle a golpes (con el boton A, KO_HITS en KO_SECS: el aviso, abajo); si no, a Johnny le vuelve el dolor
  # de estomago y se va (la escena). Nunca muere: es el de la tienda
  def knockout?
    e = johnny; t0 = System.uptime; hits = 0
    MGHint.show(["boton_a", _INTL("Golpear")])
    loop do
      Graphics.update; Input.update; pbUpdateSceneMap
      e.x_offset = 0
      if Input.trigger?(Input::USE)
        hits += 1
        pbSEPlay(hits < KO_HITS ? "Battle damage normal" : "Battle damage super")
        $game_screen.start_shake(3, 14, 4); MGRumble.pulse(150, 0.5); e.x_offset = [-2, 2].sample   # (el golpe: se tambalea)
        break if hits >= KO_HITS
      end
      break if System.uptime - t0 >= KO_SECS
    end
    MGHint.show(nil); e.x_offset = 0
    hits >= KO_HITS
  end

  # Snake y Johnny, cara a cara (en el sitio)
  def face_off
    p, e = $game_player, johnny
    dx, dy = e.x - p.x, e.y - p.y
    d = dx.abs > dy.abs ? (dx > 0 ? 6 : 4) : (dy > 0 ? 2 : 8)
    p.turn_generic(d); e.turn_generic(10 - d)
  end
end

# el Ketchup: dentro de la celda, tras la visita de Otacon, se usa (Snake se tumba en su "charco de sangre"); si no, nada
ItemHandlers::UseInField.add(:KETCHUP, proc { |_item|
  e = MGCell.scene("Fuga con ketchup")
  if !e || !MGCell.ready? || MGCell.under?
    pbMessage(_INTL("Ahora no es el momento de usar esto."))
    next false
  end
  $game_self_switches[[$game_map.map_id, e.id, "K"]] = true
  $game_map.need_refresh = true
  $bag.remove(:KETCHUP)                                                # (gastado)
  next true
})

#===============================================================================
# La bomba de Ocelot (MGS1, cap. 17): va escondida en el equipo que Snake recupera (MGGear.give_back). Al cruzar la Cueva le avisa
# Garganta Profunda (tools/cueva_events.rb) y desde entonces corre el temporizador (arm): hay que usarla (se lanza tres casillas por
# delante) antes de SECS segundos; si no, le estalla encima: GAME OVER (al continuar, la
# sigue llevando y vuelve a avisar Garganta Profunda). Donde estalla la oyen los guardias y aullan los
# Mightyena de la zona; lanzada, llama el Coronel (si aun no habia avisado Garganta Profunda, sin hablar de el).
#===============================================================================
module MGBomb
  SECS = 30
  CLOSE_CALL = ["Campbell: Le ha ido por poco, Snake.", "Snake: Ocelot... te haré pagar por eso."]
  WARNED = ["Garganta Profunda es todo un enigma. Seguro que trabaja para ellos.",          # (si ya habia avisado Garganta Profunda: Snake
            "Campbell: ¿Es un informador? ¿Quizás algún tipo de renegado? Tengo la sensación de que hay alguna otra fuerza en esto."]   #   sigue)
  module_function

  def arm = (@at = System.uptime + SECS)

  def rewarn
    e = $game_map.events.each_value.find { |ev| ev.name == "Bomba de Ocelot" } or return   # (su evento: tools/cueva_events.rb)
    %w[A B].each { |c| $game_self_switches[[$game_map.map_id, e.id, c]] = false }
    $game_map.need_refresh = true
  end

  def throw!
    p = $game_player; dx, dy = [[0, 1], [-1, 0], [1, 0], [0, -1]][(p.direction / 2) - 1]
    pbSEPlay("Battle throw"); pbWait(1.2)
    blow((p.x + (dx * 3)).clamp(0, $game_map.width - 1), (p.y + (dy * 3)).clamp(0, $game_map.height - 1))
  end

  def update
    return if !@at || System.uptime < @at || pbMapInterpreterRunning? || $game_temp.message_window_showing
    return @at = nil if !$bag.has?(:TIMEBOMB)
    blow($game_player.x, $game_player.y, true)
  end

  def blow(x, y, on_snake = false)
    warned = !@at.nil?; @at = nil
    $bag.remove(:TIMEBOMB) if !on_snake
    MGMoveAnim.play(:EXPLOSION, nil, x, y)
    $game_screen.start_shake(7, 14, 14)
    MGGuard.noise(x, y, MGC4::HEAR_RANGE)
    if $game_map.events.each_value.any? { |e| e.name.start_with?("Lobo") }   # (resuena y aullan los lobos)
      [0.3, 0.5, 0.4].each { |t| pbWait(t); pbSEPlay("Cries/MIGHTYENA", 45 + rand(30), 55 + rand(35)) }
    end
    pbWait(0.8)
    return (pbStartOver(true); rewarn if $scene.is_a?(Scene_Map)) if on_snake   # (CONTINUAR: otra vez el aviso)
    lines = CLOSE_CALL.dup
    (lines[1] += " #{WARNED[0]}"; lines << WARNED[1]) if warned
    MGCodec.call(:campbell, "140.85")
    lines.each { |t| pbMessage(t) }
    MGCodec.close
  end
end

ItemHandlers::UseInField.add(:TIMEBOMB, proc { |_item|
  next false if !MGNuke.weapons_ok?                                     # (en el almacen de cabezas nucleares: almacen.rb)
  MGBomb.throw!
  next true
})

class Scene_Map
  alias __mg_bomb_update update unless method_defined?(:__mg_bomb_update)
  def update
    __mg_bomb_update
    MGBomb.update
  end
end
