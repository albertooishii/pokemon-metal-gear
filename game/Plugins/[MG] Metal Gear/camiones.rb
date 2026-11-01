#===============================================================================
# Pokemon Metal Gear: las cajas de carton y los camiones (MGS1). Cada caja lleva escrito su destino: A, el Helipuerto; B, el Almacen de
# Cabezas Nucleares (C, el campo nevado, cuando exista). Dentro de la caja de un camion, metido en la de otro destino y quieto un rato,
# un soldado sube a la cabina y lleva el camion hasta alli: Snake aparece en el camion de destino, aun en su caja. Y fuera, metido en
# una caja junto a la rampa de un camion, un guardia de ronda la coge y la sube (con Snake dentro).
# Los sonidos, los del camion de la mudanza de Pokemon Esmeralda (tools/sonidos_camion.py): la puerta, el motor (en bucle) y el frenazo.
#===============================================================================
module MGTruck
  TRUCKS = { 79 => :CARDBOARDBOXA, 93 => :CARDBOARDBOXB }          # el camion por dentro => la caja que lleva hasta el
  RAMPS = { 77 => [21, 16, 79], 92 => [31, 20, 93] }                 # mapa de fuera => la casilla al pie de su rampa y su camion por dentro
  INSIDE = [4, 9]                                                   # (donde se queda en el camion: la de entrar, tools/truck_events.rb)
  DRIVE_WAIT, CARRY_WAIT = 3.0, 4.0                                 # segundos quieto en la caja: para que arranque / para que le recojan
  module_function

  def busy? = @busy
  def now = System.uptime

  def update
    return if @busy || !$game_map || pbMapInterpreterRunning? || $game_temp.message_window_showing || $game_temp.in_menu
    p = $game_player
    return @still = nil if !p.mg_boxed_still? || MGAlert.phase != :normal
    @still ||= [$game_map.map_id, p.x, p.y, now]
    return @still = nil if @still[0..2] != [$game_map.map_id, p.x, p.y]
    waited = now - @still[3]
    if (dest = TRUCKS.key(p.mg_box_item)) && TRUCKS[$game_map.map_id] && dest != $game_map.map_id
      drive(dest) if waited >= DRIVE_WAIT
    elsif (r = RAMPS[$game_map.map_id]) && (p.x - r[0]).abs + (p.y - r[1]).abs <= 2 && waited >= CARRY_WAIT
      g = $game_map.events.values.select { |e| e.mg_guard? && e.mg_guard_active? && e.mg_guard_state == :patrol }
                .min_by { |e| (e.x - p.x).abs + (e.y - p.y).abs }
      carry(g, r[2]) if g
    end
  end

  # un soldado sube a la cabina y arranca; el camion se va, tiembla, y llega al otro sitio (el soldado se baja)
  def drive(dest)
    @busy = true; @still = nil
    pbSEPlay("Camion puerta"); pbWait(0.8)
    pbBGSPlay("Camion motor", 80)
    $game_screen.start_shake(1, 25, 60); pbWait(1.8)
    go(dest)
    $game_screen.start_shake(1, 25, 30); pbWait(0.8)
    pbBGSFade(0.8); pbSEPlay("Camion frenazo"); pbWait(2.2)
    pbSEPlay("Camion puerta")
    $game_map.autoplay
  ensure
    @busy = false
  end

  # un guardia de ronda se acerca a la caja, la coge y la sube al camion
  def carry(g, truck)
    @busy = true; @still = nil
    p = $game_player
    to = [[0, 1], [0, -1], [-1, 0], [1, 0]].map { |dx, dy| [p.x + dx, p.y + dy] }
           .select { |x, y| $game_map.passable?(x, y, 0) }.min_by { |x, y| (x - g.x).abs + (y - g.y).abs }
    return if !to
    MGDetour.walk(g, *to, 3); g.turn_toward_player
    pbMessage(_INTL("Soldado: ¿Y esta caja? Alguien la ha dejado aquí tirada..."))
    pbMessage(_INTL("Soldado: Al camión con ella."))
    pbSEPlay("GUI storage pick up")
    go(truck)
  ensure
    @busy = false
  end

  def go(map)                                                       # (con un fundido; Snake, aun en su caja)
    pbFadeOutIn do
      x, y = INSIDE
      $game_temp.player_new_map_id = map; $game_temp.player_new_x = x; $game_temp.player_new_y = y
      $game_temp.player_new_direction = 8; $game_temp.player_transferring = true
      $scene.transfer_player
    end
  end
end

class Scene_Map
  alias __mg_truck_update update unless method_defined?(:__mg_truck_update) || private_method_defined?(:__mg_truck_update)
  def update(*args)
    __mg_truck_update(*args)
    MGTruck.update
  end
end
