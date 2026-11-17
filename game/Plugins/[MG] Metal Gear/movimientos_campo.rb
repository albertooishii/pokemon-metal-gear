#===============================================================================
# Pokemon Metal Gear: los movimientos de campo sin medallas ni MO. En Shadow Moses no hay gimnasios, y las rocas grandes (las de la
# Cueva) las mueve un Pokemon fuerte del equipo: uno de tipo Lucha o Roca (o que sepa Fuerza), como el suelo electrico con un Pokemon
# Electrico (electrico.rb): con la animacion de los movimientos de campo, en el verde del codec.
#===============================================================================
def pbCheckHiddenMoveBadge(_badge = -1, _showmsg = true) = true

def mg_strong_pokemon
  $player.pokemon_party.find { |pk| pk.hasType?(:FIGHTING) || pk.hasType?(:ROCK) || pk.hasMove?(:STRENGTH) }   # (como las MO: tambien debilitado)
end

def pbStrength
  return false if $PokemonMap.strengthUsed                                # (ya empuja: la roca se mueve al andar contra ella)
  pk = mg_strong_pokemon
  if !pk
    pbMessage(_INTL("Es una roca enorme. Un Pokémon fuerte, de tipo Lucha o Roca, podría moverla."))
    return false
  end
  pbMessage(_INTL("Es una roca enorme, pero {1} podría moverla.", pk.name) + "\1")
  return false if !pbConfirmMessage(_INTL("¿Quieres que {1} la empuje?", pk.name))
  pbHiddenMoveAnimation(pk)
  pbMessage(_INTL("¡{1} se pone a empujar! Ya se pueden mover las rocas grandes.", pk.name))
  $PokemonMap.strengthUsed = true
  true
end

# Las rocas grandes resbalan por el hielo hasta salir de el (en Essentials los eventos no pisan el hielo), no se empujan desde el hielo
# (no hay donde apoyarse) y se quedan donde se dejan, tambien al salir del mapa (en Essentials vuelven a su sitio): el puzle de la Cueva
module MGRocks
  module_function

  def wait_for(ev) = loop { Graphics.update; Input.update; pbUpdateSceneMap; break if !ev.moving? }

  # la casilla de delante: suelo por el que podria ir Snake (hielo incluido), sin nadie
  def can_go?(ev, dir)
    nx, ny = ev.x + (dir == 6 ? 1 : dir == 4 ? -1 : 0), ev.y + (dir == 2 ? 1 : dir == 8 ? -1 : 0)
    return false if !$game_map.valid?(nx, ny) || !$game_map.passable?(nx, ny, 10 - dir, $game_player)
    return false if $game_player.x == nx && $game_player.y == ny
    $game_map.events.each_value.none? { |o| o != ev && o.x == nx && o.y == ny && !o.through && o.character_name != "" }
  end

  def step(ev, dir) = (ev.through = true; ev.move_generic(dir); wait_for(ev); ev.through = false)

  # un paso y, mientras este sobre el hielo, sigue resbalando; despues se apunta donde queda
  def push(ev, dir, sound = true)
    return false if !can_go?(ev, dir)
    pbSEPlay("Strength push") if sound
    step(ev, dir)
    step(ev, dir) while ev.terrain_tag.ice && can_go?(ev, dir)
    remember(ev)
    true
  end

  # se queda donde esta, tambien al salir del mapa (una roca empujada, la mancha del cachorro de la Cueva...)
  def remember(ev) = (($PokemonGlobal.mg_rocks ||= {})[[$game_map.map_id, ev.id]] = [ev.x, ev.y])

  def place(map)
    ($PokemonGlobal.mg_rocks || {}).each { |(m, id), (x, y)| map.events[id]&.moveto(x, y) if m == map.map_id }
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_rocks                                               # [mapa, evento] => [x, y] de cada roca movida (MGRocks.remember)
end

class Interpreter
  def pbPushThisEvent(strength = false)
    return if $game_player.pbTerrainTag.ice
    $game_player.lock
    $stats.strength_push_count += 1 if MGRocks.push(get_self, $game_player.direction, strength)
    $game_player.unlock
  end
end

class Game_Map
  alias __mg_rocks_setup setup unless method_defined?(:__mg_rocks_setup) || private_method_defined?(:__mg_rocks_setup)
  def setup(*args)
    __mg_rocks_setup(*args)
    MGRocks.place(self)
  end
end
