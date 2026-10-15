#===============================================================================
# Pokemon Metal Gear: taquillas en las que uno se esconde (MGS1). Eventos con el charset "taquilla" (tools/locker_sprite.py: la
# puerta gira sobre su bisagra izquierda; abajo cerrada, izquierda/derecha entreabierta, arriba abierta).
#   Snake: delante de una (debajo de ella, mirandola) y boton A: se abre, entra y se cierra. Dentro no le ve nadie; con el boton A o
#   la cruceta sale. (Evento: tools/evlib.rb, locker_event)
#   Escenas: MGLocker.npc_enter(npc, taquilla) / MGLocker.npc_exit(npc, taquilla, grafico): un personaje se mete o sale (Hal).
#===============================================================================
module MGLocker
  module_function

  def inside? = ($PokemonGlobal&.mg_locker && $PokemonGlobal.mg_locker[0] == $game_map&.map_id) || false
  def ev(id) = $game_map.events[id]
  def door(e, open)                                                   # la animacion de la puerta
    pbSEPlay(open ? "Door enter" : "Door exit", 70)
    (open ? [4, 6, 8] : [6, 4, 2]).each { |d| e.instance_variable_set(:@direction, d); pbWait(0.07) }
  end
  def walk(ch, dir)                                                   # un paso, esperando a que acabe
    ch.through = true
    dir == 8 ? ch.move_up : ch.move_down
    loop { break if !ch.moving?; Graphics.update; Input.update; pbUpdateSceneMap }
    ch.through = false
  end

  def enter(id)
    e = ev(id); p = $game_player
    return if !e || inside? || [p.x, p.y, p.direction] != [e.x, e.y + 1, 8] || MGNinja.active?   # (en plena pelea con el Ninja, no)
    door(e, true); walk(p, 8); p.transparent = true; door(e, false)
    $PokemonGlobal.mg_locker = [$game_map.map_id, id]
  end

  def leave
    return if !inside?
    e = ev($PokemonGlobal.mg_locker[1]); p = $game_player
    $PokemonGlobal.mg_locker = nil                                    # (antes de andar: si no, Snake no se mueve)
    door(e, true); p.transparent = false; p.turn_down; walk(p, 2); door(e, false)
  end

  def npc_enter(npc, id)
    e = ev(id); n = ev(npc)
    door(e, true); walk(n, 8); n.instance_variable_set(:@character_name, ""); door(e, false)
  end

  def npc_exit(npc, id, graphic)
    e = ev(id); n = ev(npc)
    n.moveto(e.x, e.y); door(e, true)
    n.instance_variable_set(:@character_name, graphic); n.turn_down; walk(n, 2); door(e, false)
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_locker                                            # [mapa, evento] de la taquilla en la que esta Snake
end

class Game_Player
  alias __mg_locker_update update unless method_defined?(:__mg_locker_update) || private_method_defined?(:__mg_locker_update)
  def update
    if MGLocker.inside? && !@move_route_forcing                       # dentro: quieto e invisible; sale con A o la cruceta
      self.transparent = true
      MGLocker.leave if !pbMapInterpreterRunning? && (Input.trigger?(Input::USE) || Input.dir4 > 0)
      return
    end
    __mg_locker_update
  end
end
