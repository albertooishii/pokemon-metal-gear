#===============================================================================
# Las guaridas de los legendarios (posjuego, la isla Akun: el autor, 30-nov-2026; docs/isla_mewtwo.md). En cada piso de la isla, una grieta
# (tools/grietas.rb; su dibujo, tools/grieta.py) o, en el bosque, la puerta de las ruinas (Ho-Oh) y el santuario (Celebi) (tools/bosque.rb):
# con el boton A, se entra a la
# guarida de su legendario (tools/guaridas.rb, tools/blocks/guaridas_blocks.py), una losa flotando en el vacio con el legendario al fondo. Se
# le habla y empieza el combate (nivel LEVEL, con la musica de los legendarios); capturado, su grieta se cierra. Si se le vence o se huye,
# se desvanece hasta la proxima vez que se entre. Tras el combate (vencido, huido o capturado), en su sitio se abre la grieta de salida (el
# autor), que devuelve al sitio de donde se vino. Raikou, Entei y Suicune no tienen guarida: corren por la isla (los errantes de Essentials).
#===============================================================================
module MGGuarida
  ROOMS = { cristales: 153, santuario: 154, agua: 155, natural: 156, lava: 157, hielo: 158 }                                 # (tools/guaridas.rb)
  LEGENDS = { LUGIA: :agua, HOOH: :santuario, CELEBI: :natural, MOLTRES: :lava, ARTICUNO: :hielo, ZAPDOS: :cristales }
  class RoamGate < Proc; end                                             # (el filtro de la frecuencia de los errantes: abajo)
  ROAMERS = %i[RAIKOU ENTEI SUICUNE]                                    # (por la isla Akun: Settings::ROAMING_SPECIES, abajo)
  ISLAND = [137, 138, 139, 140, 141]                                    # (la costa, el bosque, los tuneles, las laderas y el crater)
  LEVEL = 70                                                            # (los legendarios y los perros errantes: el autor)
  BGM = "Combate legendario"                                            # (su combate, el de Mewtwo; las guaridas, sin musica: el autor)
  SW_CLEARED_GAME = 264
  LEGEND_EV, ARRIVE, EXIT = 1, [16, 19], "grieta"                       # (en todas las guaridas: el legendario, evento 1; donde aparece Snake)
  module_function

  def st = ($PokemonGlobal.mg_guarida ||= { caught: [] })
  def caught?(sp) = st[:caught].include?(sp)

  ASK = { grieta: "Una grieta extraña brilla en la pared. Del otro lado llega una presencia enorme... ¿Entrar?",   # (por donde se entra:
          ruinas: "La puerta de las ruinas está abierta. Desde dentro llega un aire cálido, como de brasas... ¿Entrar?",   #   la grieta, la
          santuario: "Un santuario pequeño, muy antiguo. A su alrededor, el bosque se queda en silencio... ¿Acercarse?" }   #   puerta de las
  CLOSE = { grieta: "La grieta por la que entraste se cerrará en cuanto salgas.",                                       #   ruinas (Ho-Oh) o el
            ruinas: "La puerta de las ruinas se cerrará en cuanto salgas.",                                            #   santuario (Celebi))
            santuario: "El santuario se quedará en silencio en cuanto salgas." }

  def enter(sp, ev, via = :grieta)
    room = ROOMS[LEGENDS[sp]] or return
    return if !pbConfirmMessage(_INTL(ASK[via]))
    st[:legend] = sp; st[:via] = via; st[:origin] = [$game_map.map_id, ev]; st[:back] = [$game_map.map_id, $game_player.x, $game_player.y, 2]
    go(room, *ARRIVE, 8)
  end

  OFFERINGS = { LUGIA: :SILVERWING, HOOH: :RAINBOWWING, CELEBI: :GSBALL, ARTICUNO: :ICEFEATHER, ZAPDOS: :THUNDERFEATHER, MOLTRES: :FLAMEFEATHER }
  # (sus ofrendas: el premio de la torre VR; su piedra, junto al portal, tools/grietas.rb; la de Celebi, en su santuario)

  def offer(sp, ev, opens)                                              # la piedra de la ofrenda: sin ella, solo se mira; con ella, se deja y se
    item = OFFERINGS[sp]                                                #   abre el portal de al lado (su B: la grieta o la puerta de las ruinas)
    return pbMessage(_INTL("Una piedra antigua con unas marcas grabadas. Arriba tiene un hueco, como si esperara que alguien dejara algo.")) if !$bag.has?(item)
    return if !pbConfirmMessage(_INTL("Una piedra antigua con un hueco arriba. ¿Dejar ahí tu {1}?", GameData::Item.get(item).name))
    $bag.remove(item)
    pbSEPlay("Anim/PRSFX- Teleport", 70); $game_screen.start_flash(Color.new(150, 120, 255, 140), 12)
    ([ev] + opens).each { |id| $game_self_switches[[$game_map.map_id, id, "B"]] = true }
    $game_map.need_refresh = true
    pbMessage(sp == :HOOH ? _INTL("La piedra se ilumina. Desde dentro de las ruinas llega un aire cálido, como si algo despertara.")
                          : _INTL("La piedra se ilumina y, a su lado, la pared se abre en una grieta."))
  end

  def reward                                                            # el premio de la torre VR, al ganar una liga (vr.rb): una ofrenda a elegir
    left = OFFERINGS.values - (st[:given] ||= [])                       #   entre las que Otacon aun no ha dado; dadas las seis, placas
    if left.empty?
      MGTags.earn(5); pbSEPlay("MGS item equip")
      return pbMessage(_INTL("Otacon: Ya tienes todas las ofrendas, Snake. Toma: 5 placas. Placas: {1}.", MGTags.count))
    end
    pbMessage(_INTL("Otacon: En los datos del simulador encontré algo curioso: ofrendas para los Pokémon de la isla Akun. Elige una."))
    names = left.map { |it| GameData::Item.get(it).name }
    c = 0
    loop do
      c = pbMessage(_INTL("Otacon: ¿Cuál quieres?"), names, -1)
      break if c >= 0
    end
    st[:given] << left[c]
    pbReceiveItem(left[c])
  end

  def shrine(sp, ev)                                                    # el santuario de Celebi: se deja la GS Ball y Snake aparece en su guarida
    return pbMessage(_INTL("Un santuario pequeño y muy antiguo. Está en silencio.")) if caught?(sp)
    if !(st[:offered] ||= []).include?(sp)
      item = OFFERINGS[sp]
      return pbMessage(_INTL("Un santuario pequeño y muy antiguo. Delante tiene un hueco, como si esperara una ofrenda.")) if !$bag.has?(item)
      return if !pbConfirmMessage(_INTL("Un santuario pequeño y muy antiguo, con un hueco delante. ¿Dejar ahí tu {1}?", GameData::Item.get(item).name))
      $bag.remove(item); st[:offered] << sp
    elsif !pbConfirmMessage(_INTL(ASK[:santuario]))
      return
    end
    st[:legend] = sp; st[:via] = :santuario; st[:origin] = [$game_map.map_id, ev]; st[:back] = [$game_map.map_id, $game_player.x, $game_player.y, 2]
    go(ROOMS[LEGENDS[sp]], *ARRIVE, 8)
  end

  def use = $game_map.events[LEGEND_EV].character_name == EXIT ? leave : fight   # (el evento 1: el legendario o, despues, la salida)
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
    return if !$PokemonGlobal&.mg_guarida&.delete(:tp)
    setup if ROOMS.value?($game_map.map_id)
    MGLab.teleport($game_player, false)
  end

  def setup                                                             # el legendario al fondo (si aun no se le ha capturado)
    e = $game_map.events[LEGEND_EV] or return
    sp = st[:legend]
    return open_exit(e) if !sp || caught?(sp)
    e.character_name = "Followers/#{sp}"; e.direction = 2; e.instance_variable_set(:@step_anime, true); e.y_offset = 0
  end
  EXIT_UP = Hash.new(82).merge(155 => 30, 154 => 18, 158 => 50)                   # (la salida, con el pie en el borde de arriba de la losa: el autor; en la de
  #                                                                       agua, en el borde de arriba del islote, ante la cascada: se ve la salida;
  #                                                                       en el santuario, en el altar, delante de la torre dorada)
  def open_exit(e)                                                      # la grieta de salida, en el sitio del legendario (en la de agua, sobre la
    e.character_name = EXIT; e.direction = 2; e.instance_variable_set(:@step_anime, true); e.y_offset = -EXIT_UP[$game_map.map_id]   #   cascada de detras)
  end

  def owned(sp)                                                         # (cuantos de esa especie tiene Snake: el equipo y las cajas)
    $player.party.count { |pk| pk.species == sp } + $PokemonStorage.boxes.sum { |b| b.pokemon.count { |pk| pk&.species == sp } }
  end

  def fight
    sp = st[:legend]; e = $game_map.events[LEGEND_EV]
    return if !sp
    GameData::Species.play_cry(sp)
    pbMessage(_INTL("¡{1} se lanza contra Snake!", GameData::Species.get(sp).name))
    before = owned(sp)
    $PokemonGlobal.nextBattleBGM = BGM
    WildBattle.start(sp, LEVEL)
    pbSEPlay("Anim/PRSFX- Teleport", 70); $game_screen.start_flash(Color.new(150, 120, 255, 140), 12)
    open_exit(e)                                                        # (capturado, vencido o huido: ya no esta; se abre la salida)
    return if owned(sp) <= before
    st[:caught] << sp
    $game_self_switches[[*st[:origin], "A"]] = true                     # (su grieta, cerrada)
    pbMessage(_INTL("La guarida empieza a temblar... ") + _INTL(CLOSE[st[:via] || :grieta]))
  end
end

module Settings                                                         # Raikou, Entei y Suicune, errantes por la isla Akun (tras acabar el juego)
  remove_const(:ROAMING_AREAS); ROAMING_AREAS = MGGuarida::ISLAND.to_h { |m| [m, MGGuarida::ISLAND - [m]] }
  remove_const(:ROAMING_SPECIES)
  ROAMING_SPECIES = MGGuarida::ROAMERS.map { |sp| [sp, MGGuarida::LEVEL, MGGuarida::SW_CLEARED_GAME, 0, MGGuarida::BGM] }
end

# los errantes, en 1 de cada 10 encuentros de su mapa (el autor; Essentials: 1 de cada 4): el manejador de serie, solo 4 de cada 10 veces
proc do
  cb = EventHandlers.class_variable_get(:@@events)[:on_wild_species_chosen].instance_variable_get(:@callbacks)
  orig = cb[:roaming_pokemon]
  next if !orig || orig.is_a?(MGGuarida::RoamGate)
  cb[:roaming_pokemon] = MGGuarida::RoamGate.new { |enc| $game_temp.roamer_index_for_encounter = nil; orig.call(enc) if rand(100) < 40 }
end.call

alias __mg_guarida_roam pbRoamPokemon
def pbRoamPokemon                                                       # (las partidas de antes guardan los errantes de ejemplo de Essentials, en
  $PokemonGlobal.roamPosition&.reject! { |i, m| !Settings::ROAMING_SPECIES[i] || !pbRoamingAreas(i).key?(m) }   #   sus mapas: fuera; los de
  __mg_guarida_roam                                                     #   la isla salen en uno suyo al azar)
end

class Scene_Map                                                         # (al llegar por una grieta: aparece entre el destello)
  alias __mg_guarida_transfer_player transfer_player
  def transfer_player(*args)
    tp = $PokemonGlobal&.mg_guarida&.[](:tp)
    $game_player.opacity = 0 if tp
    __mg_guarida_transfer_player(*args)
    MGGuarida.arrive if tp
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_guarida                                             # (los legendarios: el de la grieta, de donde se vino, capturados)
end
