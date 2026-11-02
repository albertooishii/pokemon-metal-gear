#===============================================================================
# Pokemon Metal Gear: la tortura de Ocelot (MGS1, cap. 15) en la sala de tortura (mapa 100; la escena: tools/tortura_events.rb).
# Cuatro descargas, cada una mas larga, con Ocelot hablando entre ellas. Mientras pasa la corriente, la vida de Snake (VIDA, arriba
# a la izquierda: MGBars) baja sin parar: el boton A, pulsado sin parar, la recupera; con el boton B, Snake se rinde (como en
# MGS1: acaba su sufrimiento, pero Meryl morira: SW_SUBMIT, el final con Otacon). Abajo, los dos botones (MGHint), como en MGS1.
# Si la vida se acaba, GAME OVER (la pagina G de la escena: al continuar, la tortura otra vez). Entre descargas recobra el aliento.
#   MGTorture.session -> :survived, :submitted o :dead (y MGTorture.result)
#===============================================================================
module MGTorture
  SNAKE_EV = 1                                                         # Snake atado (tools/tortura_events.rb, SNAKE_T)
  SW_SUBMIT = 198                                                      # Snake se rindio: Meryl muere
  SHOCKS = [4.0, 6.0, 8.0, 10.0]                                       # segundos de cada descarga
  DRAIN = 0.30                                                         # vida por segundo con la corriente (sin pulsar, se acaba en 3,3 s)
  PUSH = 0.06                                                          # lo que recupera cada pulsacion del boton A (aguanta con 5 por segundo)
  BREATH = 0.15                                                        # lo que recobra entre descarga y descarga
  PAUSE = 1.2                                                          # segundos sin hacer caso a los botones al acabar cada una
  module_function

  def result = @result
  def session
    @life = 1.0; @result = nil; @bars ||= MGBars.new
    [nil, _INTL("Ocelot: ¿Qué te ha parecido eso? ¿Le damos otra vez?"), _INTL("Ocelot: ¿Has tenido bastante? Aún no hemos acabado."),
     _INTL("Ocelot: ¿Aún aguantas? ¿Quieres que siga? ¿Resistirás una vez más?")].zip(SHOCKS).each do |line, secs|
      bar
      pbMessage(line) if line
      shock(secs)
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

  def shock(secs)                                                      # una descarga: se retuerce entre destellos; A recupera, B se rinde
    MGHint.show([["boton_a", _INTL("Recuperar vida")], ["boton_b", _INTL("Rendirse")]])
    pbSEPlay("Anim/PRSFX- Discharge", 80)
    $game_screen.start_shake(2, 25, (secs * 20).round)
    t0 = last = System.uptime; zap = t0 + 1.0; flash = t0
    loop do
      tick
      now = System.uptime; @life -= DRAIN * (now - last); last = now
      @life = [@life + PUSH, 1.0].min if Input.trigger?(Input::USE)
      (@result = :submitted; break) if Input.trigger?(Input::BACK)
      (@life = 0.0; @result = :dead; break) if @life <= 0
      (pbSEPlay("Anim/GEN8- Electricity1", 70); zap = now + 1.2) if now >= zap
      ($game_screen.start_flash(Color.new(200, 225, 255, rand(60..140)), rand(2..4)); flash = now + rand(0.12..0.35)) if now >= flash
      snake.x_offset = rand(-2..2); MGScene.frame(SNAKE_EV, rand < 0.7 ? 1 : 0)   # (los ojos, cerrados casi siempre)
      bar
      break if now - t0 >= secs
    end
    pbSEStop; MGHint.show(nil); snake.x_offset = 0; $game_screen.start_shake(2, 25, 0); MGScene.frame(SNAKE_EV, 1)
    bar
    wait(@result == :dead ? 1.5 : 0.4)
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
# lo recupera todo (junto con lo que haya cogido entretanto).
#===============================================================================
module MGGear
  module_function
  def taken? = !$PokemonGlobal.mg_gear.nil?
  def take
    return if taken?
    $PokemonGlobal.mg_gear = [$player.party, $bag]
    $player.party = []; $bag = PokemonBag.new
  end
  def give_back
    return if !taken?
    party, bag = $PokemonGlobal.mg_gear
    $bag.pockets.each { |p| p&.each { |it, n| bag.add(it, n) } }
    $player.party = party + $player.party; $bag = bag
    $PokemonGlobal.mg_gear = nil
    MGReady.sweep
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_gear                                              # [equipo, mochila] requisados (MGGear)
end
