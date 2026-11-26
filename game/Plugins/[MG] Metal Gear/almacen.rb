#===============================================================================
# Pokemon Metal Gear: salas con gas, sin armas (el almacen de cabezas nucleares 1F, MGS1 cap. 8; docs/almacen_1f.md).
#   - Sin armas: las nanomaquinas de Snake no le dejan usar la granada aturdidora (la chaff si): MGNuke.weapons_ok?.
#   - En alerta, la persiana de la entrada se cierra y la sala se llena de gas, que envenena a los Pokemon (MGGas); al
#     volver a la normalidad, se abre y el gas se va.
# Datos (las casillas de la persiana, abierta y cerrada): Data/mg_gas.rxdata (tools/almacen.rb).
#===============================================================================
module MGGas
  TONE = Tone.new(-40, 10, -60, 90)                                    # el gas, verde apagado
  module_function

  # los del equipo a los que les puede afectar el veneno (sanos, salvo los de tipo Veneno y Acero)
  def poisonable = $player.party.select { |pk| !pk.fainted? && pk.status == :NONE && !pk.hasType?(:POISON) && !pk.hasType?(:STEEL) }

  # envenena al equipo (salvo los de tipo Veneno y Acero) y lo dice: what, lo que ha pasado
  def poison!(what)
    hit = poisonable
    hit.each { |pk| pk.status = :POISON; pk.statusCount = 0 }
    pbMessage(hit.empty? ? _INTL("{1} Por suerte, a tus Pokémon no les ha afectado.", what) : _INTL("{1} Tus Pokémon han sido envenenados.", what))
  end
end

module MGNuke
  module_function

  def data = (@data ||= (File.exist?("Data/mg_gas.rxdata") ? load_data("Data/mg_gas.rxdata") : {}))
  def conf = $game_map && data[$game_map.map_id]

  def weapons_ok?
    return true if !conf
    pbMessage(_INTL("Snake: <fs=21>Las nanomáquinas no me dejan usar armas aquí...</fs>"))   # (para si: letra pequena)
    false
  end

  # en alerta (o evasion), la persiana cerrada y el gas; en cuanto vuelve la normalidad, abierta y sin gas
  def update
    c = conf
    on = !c.nil? && MGAlert.phase != :normal
    if on != !!@gas
      @gas = on
      MGTiles.swap(on ? c[:closed] : c[:open]) if c
      $game_screen.start_tone_change(on ? MGGas::TONE : Tone.new(0, 0, 0, 0), 30)
      if on
        p = $game_player                                                 # (si estaba debajo, sale al pasillo)
        p.moveto(p.x, c[:shutter].map(&:last).max + 1) if c[:shutter].include?([p.x, p.y])
        @pending = true
      end
    end
    return if !@pending || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    @pending = false
    pbSEPlay("MGS alert")
    MGGas.poison!(_INTL("¡La persiana se cierra y la sala se llena de gas!"))
  end
end

# Bajo la persiana, tumbado, Snake no se gira a los lados (asomaria por el muro): se desliza mirando arriba o abajo
class Game_Player
  alias __mg_nuke_turn_generic turn_generic unless method_defined?(:__mg_nuke_turn_generic)
  def turn_generic(dir, *args)
    return if [4, 6].include?(dir) && (c = MGNuke.conf) && c[:shutter].include?([x, y])
    __mg_nuke_turn_generic(dir, *args)
  end
end

class Scene_Map
  alias __mg_nuke_update update unless method_defined?(:__mg_nuke_update) || private_method_defined?(:__mg_nuke_update)
  def update(*args)
    MGNuke.update
    __mg_nuke_update(*args)
  end
end

# B2 (el laboratorio): pasada la puerta del gas, todo con un filtro verde amarillento (el gas); las camaras estancas, y lo que hay detras de la
# de Hal, limpias. CLEAN: mapa => rectangulos [x0, y0, x1, y1] sin gas (tools/blocks/almacen_b2_blocks.py)
module MGGasB2
  CLEAN = { 95 => [[24, 0, 35, 16], [26, 17, 33, 21], [36, 0, 54, 16], [47, 17, 54, 46]] }   # (el ascensor y su camara estanca, el pasillo de los muertos, la de Hal)
  TONE = Tone.new(25, 71, -25, 160)                                   # verde amarillento, como el gas del laboratorio de MGS1 (referencias/mgs1_b2_filtro_gas.webp)
  module_function

  def gas_at?(x, y)                                                    # (la casilla tiene gas; la sala de control, tras la tercera
    return MGCtrlGas.gas_at?(x, y) if $game_map&.map_id == MGCtrlGas::MAP   #   terminal: pal.rb)
    c = $game_map && CLEAN[$game_map.map_id]
    !!c && c.none? { |x0, y0, x1, y1| x.between?(x0, x1) && y.between?(y0, y1) }
  end

  def update
    on = gas_at?($game_player.x, $game_player.y)
    return if on == @on
    first = @on.nil?; @on = on
    $game_screen.start_tone_change(on ? ($game_map.map_id == MGCtrlGas::MAP ? MGGas::TONE : TONE) : Tone.new(0, 0, 0, 0), first ? 0 : 20) if on || !first
  end
end
EventHandlers.add(:on_player_step_taken, :mg_gas_b2, proc { MGGasB2.update })
class Scene_Map                                                        # (al cambiar de mapa, ya colocado: on_enter_map va antes, con la casilla del
  alias __mg_gas_b2_transfer_player transfer_player unless method_defined?(:__mg_gas_b2_transfer_player) || private_method_defined?(:__mg_gas_b2_transfer_player)
  def transfer_player(*args)                                           #   mapa de antes, y al bajar en ascensor del B1 le ponia el gas en la cabina)
    __mg_gas_b2_transfer_player(*args)
    MGGasB2.update
  end
end

# El oxigeno de Snake en el gas del B2 (MGGasB2): baja mientras esta en el gas (con la mascara de gas puesta, no) y se recupera fuera. Si se
# acaba, Snake vuelve a la camara estanca del ascensor a respirar (y el recorrido del Pokemon, a empezar). Barra "O2" arriba a la izquierda, como en
# MGS1, en el gas o mientras no este llena. No corre en el codec, los mensajes ni los eventos (ni en los combates: el mapa no se actualiza)
module MGO2
  SECONDS = 60                                                         # lo que dura el aire en el gas (el Pokemon tiene que llegar a la llave: el zigzag
                                                                       #   entre las torretas pide unos 36 s sin fallar)
  SAFE = { 95 => [29, 12] }                                            # donde vuelve a respirar (la camara estanca del ascensor)
  module_function

  def mask? = $PokemonGlobal&.mg_mask && $bag.has?(:GASMASK)
  def o2 = ($PokemonGlobal.mg_o2 ||= 1.0)

  def update
    return if !$game_map || !$PokemonGlobal
    paused = MGCodec.busy? || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    now = System.uptime; dt = [now - (@t || now), 0.25].min; @t = now          # (por tiempo real, no por fotogramas)
    step = dt / SECONDS
    if !paused
      gas = MGPokeRun.active? ? MGGasB2.gas_at?(*MGPokeRun.snake_pos) : MGGasB2.on?   # (mientras se maneja al Pokemon, cuenta donde espera Snake)
      $PokemonGlobal.mg_o2 = gas ? (mask? ? o2 : [o2 - step, 0].max) : [o2 + step * 6, 1.0].min
    end
    hud
    drown if $PokemonGlobal.mg_o2 <= 0 && !paused
  end

  def drown
    pbSEPlay("MGS alert")
    pbMessage(_INTL("¡Snake se ha quedado sin aire!"))
    if MGPokeRun.active?                                                 # (el Pokemon vuelve: el recorrido, otra vez)
      pbMessage(_INTL("{1} vuelve con Snake.", $PokemonGlobal.mg_pokerun[:name])); MGPokeRun.finish
    end
    x, y = SAFE[$game_map.map_id] || [$game_player.x, $game_player.y]
    pbFadeOutIn { $game_player.moveto(x, y); $game_player.turn_down; $PokemonGlobal.mg_o2 = 1.0; MGGasB2.update }
    pbMessage(_INTL("Snake ha vuelto a la cámara estanca a respirar."))
  end

  def hud                                                              # (la barra, la de las de vida: barras.rb)
    show = MGGasB2.on? || o2 < 1.0 || (MGPokeRun.active? && MGGasB2.gas_at?(*MGPokeRun.snake_pos))
    @bars ||= MGBars.new
    show ? @bars.show([["O2", o2, 120, Color.new(80, 170, 230)]]) : @bars.hide
  end
end

module MGGasB2
  def self.on? = !!@on
end

class PokemonGlobalMetadata
  attr_accessor :mg_o2                                                 # el aire de Snake (0..1)
end

class Scene_Map
  alias __mg_o2_update_spritesets updateSpritesets unless method_defined?(:__mg_o2_update_spritesets) || private_method_defined?(:__mg_o2_update_spritesets)
  def updateSpritesets(*args)
    __mg_o2_update_spritesets(*args)
    MGO2.update
  end
end

# Las camaras estancas del B2 (la del ascensor y la de Hal) y la esclusa del laboratorio secreto: al entrar Snake se cierran sus puertas, se pone entre las maquinas de
# descontaminacion, que le echan vapor (MGPuffs) desde su reja hacia el paso, y se vuelven a abrir (el evento de cada una, almacen_b2_events.rb)
module MGDecon
  ROOMS = { 95 => [[[27, 17, 32, 21], [[27, 17], [31, 17]]],               # mapa => [[sala x0, y0, x1, y1], maquinas (x, y de su base de 2x2)]...
                   [[48, 42, 53, 46], [[48, 42], [52, 42]]]],
            123 => [[[14, 34, 17, 37], [[11, 34], [18, 34]]]] }             # (la esclusa del laboratorio secreto: sus dos postes con boquillas,
  #                                                                           como si fueran la reja de una maquina: el vapor sale de ellos)
  module_function

  def room                                                               # (la de Snake)
    p = $game_player
    (ROOMS[$game_map&.map_id] || []).find { |(x0, y0, x1, y1), _| p.x.between?(x0, x1) && p.y.between?(y0, y1) }
  end

  def spray(secs = 2.5) = (@room = room; @until = System.uptime + secs)

  # Snake, entre las dos maquinas (por la fila de arriba si hace falta rodearlas), mirando hacia donde iba (no se da la vuelta)
  def center
    room, units = self.room
    p = $game_player; face = p.direction == 2 ? PBMoveRoute::TURN_DOWN : PBMoveRoute::TURN_UP; tx = p.x.clamp(units[0][0] + 2, units[1][0] - 1); ty = units[0][1] + 1   # (en la fila de abajo de las maquinas)
    steps = []
    if p.x != tx
      steps += [PBMoveRoute::UP] * (p.y - room[1]) + [p.x < tx ? PBMoveRoute::RIGHT : PBMoveRoute::LEFT] * (tx - p.x).abs
      steps += [PBMoveRoute::DOWN] * (ty - room[1])
    else
      steps += [p.y > ty ? PBMoveRoute::UP : PBMoveRoute::DOWN] * (p.y - ty).abs
    end
    pbMoveRoute(p, steps + [face], true)
  end

  def update
    return if !@until || System.uptime > @until || (@next || 0) > System.uptime
    return if !(conf = @room)
    room, units = conf
    @next = System.uptime + 0.1
    units.each do |ux, uy|                                               # (desde su reja, hacia el centro de la sala)
      side = ux < (room[0] + room[2]) / 2 ? 1 : -1
      MGPuffs.add((ux + (side > 0 ? 2 : 0)) * 32 + rand(-4..4), (uy + 1) * 32 + rand(-10..6), rise: 16, life: 1.6, drift: side * 40,
                  color: Color.new(225, 232, 236, 160))
    end
  end
end

class Scene_Map
  alias __mg_decon_update_spritesets updateSpritesets unless method_defined?(:__mg_decon_update_spritesets) || private_method_defined?(:__mg_decon_update_spritesets)
  def updateSpritesets(*args)
    __mg_decon_update_spritesets(*args)
    MGDecon.update
  end
end
