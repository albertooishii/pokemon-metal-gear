#===============================================================================
# Los ultraentes (posjuego: el autor). Al acabar el juego se abren grietas al ultraespacio en los escenarios que les pegan (tools/grietas.rb;
# su dibujo, tools/grieta_ultra.py): con el boton A, se entra a una sala del ultraespacio (tools/ultra.rb, tools/blocks/ultra_blocks.py), una
# losa flotando en el vacio con el ultraente al fondo. Se le habla y empieza el combate (nivel LEVEL); capturado, su grieta se cierra. Si se le
# vence o se huye, se desvanece hasta la proxima vez que se entre. Tras el combate (vencido, huido o capturado), en su sitio se abre la
# grieta de salida (el autor), que devuelve al sitio de donde se vino.
#===============================================================================
module MGUltra
  ROOMS = { cristales: 153, roca: 154, agua: 155, natural: 156, veneno: 157 }                                          # (tools/ultra.rb)
  BEASTS = { XURKITREE: :cristales, PHEROMOSA: :cristales, BUZZWOLE: :roca, CELESTEELA: :roca, STAKATAKA: :roca, BLACEPHALON: :roca,
             GUZZLORD: :agua, KARTANA: :natural, NIHILEGO: :veneno, POIPOLE: :veneno }
  LEVEL = 60
  BGM = "Battle! (Ultra Beast)"                                         # (su combate; las salas, sin musica: el autor)
  UB_EV, ARRIVE, EXIT = 1, [16, 19], "grieta_ultra"                     # (en todas las salas: el ultraente, evento 1; donde aparece Snake)
  module_function

  def st = ($PokemonGlobal.mg_ultra ||= { caught: [] })
  def caught?(sp) = st[:caught].include?(sp)

  def enter(sp, ev)
    room = ROOMS[BEASTS[sp]] or return
    return if !pbConfirmMessage(_INTL("Una grieta extraña brilla en la pared. Por dentro se ve el espacio... ¿Entrar?"))
    st[:beast] = sp; st[:origin] = [$game_map.map_id, ev]; st[:back] = [$game_map.map_id, $game_player.x, $game_player.y, 2]
    go(room, *ARRIVE, 8)
  end

  def use = $game_map.events[UB_EV].character_name == EXIT ? leave : fight   # (el evento 1: el ultraente o, despues, la salida)
  def leave
    return if !pbConfirmMessage(_INTL("¿Volver por la grieta?"))
    go(*st[:back])
  end

  def go(map, x, y, dir)                                                # (el destello de la grieta y Snake que se desvanece; al llegar, aparece)
    pbSEPlay("Anim/PRSFX- Teleport", 80); $game_screen.start_flash(Color.new(150, 120, 255, 170), 16)
    MGLab.teleport($game_player)
    st[:tp] = true
    $game_temp.player_new_map_id = map; $game_temp.player_new_x = x; $game_temp.player_new_y = y
    $game_temp.player_new_direction = dir; $game_temp.player_transferring = true
  end

  def arrive
    return if !$PokemonGlobal&.mg_ultra&.delete(:tp)
    setup if ROOMS.value?($game_map.map_id)
    MGLab.teleport($game_player, false)
  end

  def setup                                                             # el ultraente al fondo (si aun no se le ha capturado)
    e = $game_map.events[UB_EV] or return
    sp = st[:beast]
    return open_exit(e) if !sp || caught?(sp)
    e.character_name = "Followers/#{sp}"; e.direction = 2; e.instance_variable_set(:@step_anime, true); e.y_offset = 0
  end
  EXIT_UP = Hash.new(82).merge(155 => 30)                               # (la salida, con el pie en el borde de arriba de la losa: el autor; en la de
  #                                                                       agua, en el borde de arriba del islote, ante la cascada: se ve la salida)
  def open_exit(e)                                                      # la grieta de salida, en el sitio del ultraente (en la de agua, sobre la
    e.character_name = EXIT; e.direction = 2; e.instance_variable_set(:@step_anime, true); e.y_offset = -EXIT_UP[$game_map.map_id]   #   cascada de detras)
  end

  def owned(sp)                                                         # (cuantos de esa especie tiene Snake: el equipo y las cajas)
    $player.party.count { |pk| pk.species == sp } + $PokemonStorage.boxes.sum { |b| b.pokemon.count { |pk| pk&.species == sp } }
  end

  def fight
    sp = st[:beast]; e = $game_map.events[UB_EV]
    return if !sp
    GameData::Species.play_cry(sp)
    pbMessage(_INTL("¡El {1} se lanza contra Snake!", GameData::Species.get(sp).name))
    before = owned(sp)
    $PokemonGlobal.nextBattleBGM = BGM
    WildBattle.start(sp, LEVEL)
    pbSEPlay("Anim/PRSFX- Teleport", 70); $game_screen.start_flash(Color.new(150, 120, 255, 140), 12)
    open_exit(e)                                                        # (capturado, vencido o huido: ya no esta; se abre la salida)
    return if owned(sp) <= before
    st[:caught] << sp
    $game_self_switches[[*st[:origin], "A"]] = true                     # (su grieta, cerrada)
    pbMessage(_INTL("El ultraespacio empieza a temblar... La grieta por la que entraste se cerrará en cuanto salgas."))
  end
end

class Scene_Map                                                         # (al llegar por una grieta: aparece entre el destello)
  alias __mg_ultra_transfer_player transfer_player
  def transfer_player(*args)
    tp = $PokemonGlobal&.mg_ultra&.[](:tp)
    $game_player.opacity = 0 if tp
    __mg_ultra_transfer_player(*args)
    MGUltra.arrive if tp
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_ultra                                               # (los ultraentes: el de la grieta, de donde se vino, capturados)
end
