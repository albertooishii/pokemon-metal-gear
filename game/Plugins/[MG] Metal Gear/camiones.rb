#===============================================================================
# Pokemon Metal Gear: el camion y las cajas de carton (MGS1). Hay un solo camion por dentro (mapa TRUCK), que puede estar en el
# Helipuerto o en el Almacen de Cabezas Nucleares (PLACES; se apunta al subir por su rampa, MGTruck.board, y por ahi se baja). Su
# carga depende de donde se subio Snake (la de cada sitio: el interruptor CARGO, tools/truck_events.rb; viajando no cambia). Cada
# caja lleva escrito su destino: A, el Helipuerto; B, el Almacen; C, el campo nevado. Dentro del camion, metido en la
# caja de otro destino y quieto un rato, un soldado sube a la cabina y lo lleva hasta alli: Snake sigue en el mismo sitio y, al bajar,
# esta en el otro. Y fuera, metido en una caja cerca del camion, si un guardia de ronda la ve o se topa con ella, la coge y la sube al
# camion (ahi, en la caja y quieto, ni pegado a el le descubre: MGTruck.loading?, sigilo.rb).
# Los sonidos, los del camion de la mudanza de Pokemon Esmeralda (tools/sonidos_camion.py): la puerta, el motor (en bucle) y el frenazo.
#===============================================================================
module MGTruck
  TRUCK = 79                                                        # el camion por dentro (tools/truck_events.rb)
  PLACES = { 77 => [:CARDBOARDBOXA, 21, 16, [16, 7, 26, 19]],       # donde puede estar => la caja que lleva hasta alli, la casilla al pie
             92 => [:CARDBOARDBOXB, 31, 20, [27, 11, 36, 27]],      #   de su rampa (la de bajar) y la zona en la que un guardia sube la caja:
             110 => [:CARDBOARDBOXC, 19, 30, [15, 22, 23, 31]] }    #   (en el campo nevado no hay guardias)
  #                                                                   en el Helipuerto, a 4 casillas o menos del camion (tools/layout_heli.py
  #                                                                   TRUCK); en el almacen, todo el pasillo del camion, el de la ronda del
  #                                                                   soldado que le da vueltas (almacen_blocks.py LANE, almacen_events.rb)
  INSIDE = [4, 9]                                                   # dentro, la casilla de subir
  NOTICE = 6                                                        # una caja en la zona: el guardia de ronda se fija en ella si la tiene de
  #                                                                   frente o a NOTICE casillas o menos, sin nada en medio (asi, el que da
  #                                                                   vueltas al camion la encuentra siempre)
  DRIVE_WAIT = 3.0                                                  # segundos quieto en la caja para que arranque
  CARGO = 196                                                       # Snake se ha subido en el almacen: su carga (si no, la del Helipuerto)
  CARGO_C = 231                                                     # ...o en el campo nevado: la suya (la Piedra Lunar)
  module_function

  def busy? = @busy
  def now = System.uptime
  def at = $PokemonGlobal.mg_truck_at || 77
  def board(place)                                                  # (subiendo por la rampa, o en la caja que sube un guardia)
    $PokemonGlobal.mg_truck_at = place
    $game_switches[CARGO] = place == 92; $game_switches[CARGO_C] = place == 110; $game_map.need_refresh = true
  end
  def place(map_id) = map_id == TRUCK ? at : map_id                 # (dentro del camion, el sitio donde esta: su alerta, sus llamadas)
  def near?(p, (x0, y0, x1, y1)) = p.x.between?(x0, x1) && p.y.between?(y0, y1)
  def loading?(p = $game_player) = p.mg_boxed_still? && MGAlert.phase == :normal && (pl = PLACES[$game_map&.map_id]) && near?(p, pl[3]) ? true : false

  def update
    return if @busy || !$game_map || pbMapInterpreterRunning? || $game_temp.message_window_showing || $game_temp.in_menu
    p = $game_player
    return @still = nil if !p.mg_boxed_still? || MGAlert.phase != :normal
    if $game_map.map_id == TRUCK
      @still ||= [p.x, p.y, now]
      return @still = nil if @still[0, 2] != [p.x, p.y]
      dest = PLACES.find { |_, (box, *)| box == p.mg_box_item }&.first
      drive(dest) if dest && dest != at && now - @still[2] >= DRIVE_WAIT
    elsif loading? && now >= (@retry_at || 0)                       # (si un guardia no ha llegado a la caja, un rato sin probar)
      g = $game_map.events.values.find do |e|                           # un guardia de ronda que se topa con la caja o la tiene a la vista
        dx, dy = p.x - e.x, p.y - e.y
        e.mg_guard? && e.mg_guard_active? && e.mg_guard_state == :patrol && !e.moving? &&
          (dx.abs + dy.abs <= 1 || ((dx.abs + dy.abs <= NOTICE || MGGuard.in_cone?(e.direction, dx, dy, e.mg_guard?, false)) &&
                                    MGGuard.clear_ray?($game_map, e.x, e.y, p.x, p.y)))
      end
      carry(g) if g
    end
  end

  # un soldado sube a la cabina y arranca; el camion se va (temblando) y, tras el fundido, ya esta en el otro sitio (el soldado se baja)
  def drive(dest)
    @busy = true; @still = nil
    pbSEPlay("Camion puerta"); pbWait(0.8)
    pbBGSPlay("Camion motor", 80)
    $game_screen.start_shake(1, 25, 60); pbWait(1.8)
    pbFadeOutIn { $PokemonGlobal.mg_truck_at = dest; pbWait(1.2) }
    $game_screen.start_shake(1, 25, 30); pbWait(0.8)
    pbBGSFade(0.8); pbSEPlay("Camion frenazo"); pbWait(2.2)
    pbSEPlay("Camion puerta")
    $game_map.autoplay
  ensure
    @busy = false
  end

  # el guardia que la ha visto se acerca a la caja, la coge y la sube al camion
  def carry(g)
    @busy = true
    p = $game_player
    to = [[0, 1], [0, -1], [-1, 0], [1, 0]].map { |dx, dy| [p.x + dx, p.y + dy] }
           .select { |x, y| $game_map.passable?(x, y, 0) }.min_by { |x, y| (x - g.x).abs + (y - g.y).abs }
    return @retry_at = now + 8 if !to || !MGDetour.walk(g, *to, 3, timeout: 6)   # (si no llega hasta la caja, lo deja y sigue su ronda)
    g.turn_toward_player
    pbMessage(_INTL("Soldado: ¿Y esta caja? Alguien la ha dejado aquí tirada..."))
    pbMessage(_INTL("Soldado: Al camión con ella."))
    pbSEPlay("GUI storage pick up")
    board($game_map.map_id)
    pbFadeOutIn do
      x, y = INSIDE
      $game_temp.player_new_map_id = TRUCK; $game_temp.player_new_x = x; $game_temp.player_new_y = y
      $game_temp.player_new_direction = 8; $game_temp.player_transferring = true
      $scene.transfer_player
    end
  ensure
    @busy = false
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_truck_at                                        # donde esta el camion (MGTruck.at)
end

# partidas de cuando el camion del almacen era otro mapa (el 93): lo que se cogiera en el, cogido en este
module Game
  class << self
    alias __mg_truck_load load unless method_defined?(:__mg_truck_load) || private_method_defined?(:__mg_truck_load)
    def load(save_data)
      __mg_truck_load(save_data)
      { 1 => 5, 2 => 4 }.each { |old, now| $game_self_switches[[MGTruck::TRUCK, now, "A"]] = true if $game_self_switches[[93, old, "A"]] }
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
