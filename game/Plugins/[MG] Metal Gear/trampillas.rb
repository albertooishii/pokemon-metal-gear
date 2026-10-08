#===============================================================================
# Pokemon Metal Gear: trampillas de la Armeria (MGS1). Al pisarlas se abren al cabo de un momento: quien la cruza andando
# sin pararse pasa; si te quedas encima, te caes al foso (como en el gimnasio de Morty: el equipo pierde algo de vida y
# vuelves a la entrada de la zona, sin GAME OVER). Se cierran solas. Los guardias no las activan.
# Cada trampilla son 6 eventos "Trampilla <n>" (una baldosa cada uno; pagina A = abriendose, B = abierta), de
# tools/b2_events.rb (trapdoor).
#===============================================================================
module MGTrap
  DELAY = 0.55        # segundos desde que se pisa hasta que se abre (cruzarla andando lleva 0,5)
  STEP = 0.08         # cada fotograma de la hoja
  OPEN_TIME = 2.5     # abierta, antes de cerrarse sola
  module_function

  def groups
    return @groups if @map == $game_map.map_id
    @map = $game_map.map_id; @state = {}
    @groups = $game_map.events.values.select { |e| e.name.start_with?("Trampilla") }.group_by(&:name)
    @groups.each_value { |evs| stage(evs, 0) }                         # (al entrar en el mapa, todas cerradas)
    @groups
  end

  def on?(evs, x = $game_player.x, y = $game_player.y) = evs.any? { |e| e.x == x && e.y == y }

  def stage(evs, n)                                                    # 0 cerrada, 1 abriendose, 2 abierta
    evs.each { |e| $game_self_switches[[@map, e.id, "A"]] = n == 1; $game_self_switches[[@map, e.id, "B"]] = n == 2 }
    $game_map.need_refresh = true
  end

  def update
    return if !$game_map || groups.empty? || $game_temp.in_menu
    now = System.uptime
    groups.each do |name, evs|
      st, t = @state[name] || [:closed, 0]
      case st
      when :closed  then @state[name] = [:armed, now] if on?(evs) && !$game_player.move_route_forcing
      when :armed   then (stage(evs, 1); @state[name] = [:opening, now]) if now - t >= DELAY
      when :opening then (stage(evs, 2); @state[name] = [:open, now]) if now - t >= STEP
      when :open
        next fall(name, evs) if on?(evs)
        (stage(evs, 1); @state[name] = [:closing, now]) if now - t >= OPEN_TIME
      when :closing then (stage(evs, 0); @state[name] = [:closed, now]) if now - t >= STEP
      end
    end
  end

  # al foso: Snake desaparece hacia abajo, el equipo pierde un octavo de su vida (sin debilitarse) y vuelve a la entrada
  def falling? = @falling

  def fall(name, evs)
    @falling = true                                                    # (el radar se esconde mientras)
    pbSEPlay("Battle damage weak")
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / 0.4, 1].min; $game_player.opacity = 255 * (1 - k)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 12); pbWait(0.3)   # a negro; los textos, encima
    pbMessage(_INTL("¡\\PN se ha caído al foso!"))
    $player.party.each { |pk| pk.hp = [pk.hp - [pk.totalhp / 8, 1].max, 1].max if !pk.fainted? }
    pbMessage(_INTL("Tus Pokémon han sufrido daños con la caída."))
    x, y, d = MGZone.entrance
    $game_player.moveto(x, y); $game_player.opacity = 255
    { 2 => :turn_down, 4 => :turn_left, 6 => :turn_right, 8 => :turn_up }[d]&.then { |m| $game_player.send(m) }
    $game_player.center(x, y)
    stage(evs, 0); @state[name] = [:closed, System.uptime]
    $game_map.update
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12); pbWait(0.3)
    @falling = false
  end
end

class Scene_Map
  alias __mg_trap_update update unless method_defined?(:__mg_trap_update) || private_method_defined?(:__mg_trap_update)
  def update(*args)
    __mg_trap_update(*args)
    MGTrap.update if !$game_system.map_interpreter.running? && $scene == self
  end
end
