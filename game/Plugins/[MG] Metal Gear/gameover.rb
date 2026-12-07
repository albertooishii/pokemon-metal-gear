#===============================================================================
# Pokemon Metal Gear: GAME OVER y continuaciones al estilo MGS1.
#   Si caen todos tus Pokemon: pantalla de GAME OVER ("¿Snake? ¿Snake? ¡¡SNAAAKE!!"),
#   CONTINUAR (vuelves a la entrada de la zona, Pokemon curados, guardias en su sitio) o SALIR.
#   Al cargar partida tambien se empieza en la entrada de la zona donde se guardo (en la isla Akun del posjuego, no: donde se guardo).
# Entrada de cada zona: ENTRANCES, o el punto por el que se entro al mapa por ultima vez.
#===============================================================================
module MGZone
  ENTRANCES = {
    76 => [8, 44, 8],     # Muelle: cornisa donde sale Snake del agua
    77 => [19, 46, 8],    # Helipuerto: plataforma del ascensor
    103 => [5, 33, 2]     # Tejado de la Torre A: delante de la puerta de su caseta
  }
  # Salas dentro de una zona (almacenes, camion, carpa): al volver de ellas no cambia la entrada de la zona
  ROOMS = [79, 80, 81, 107, 111, 112, 113, 114, 121, 134, 135]
  module_function

  def entrance(map_id = $game_map.map_id)
    return ENTRANCES[map_id] if ENTRANCES[map_id]
    m, x, y, d = $PokemonGlobal.mg_entrance
    return [$game_player.x, $game_player.y, $game_player.direction] if m != map_id
    if (c = MGElevator.cabin(map_id)) && MGElevator.inside?(x, y)             # se entro en ascensor: delante de su puerta, no dentro
      return [x.clamp(c[1] + 2, c[1] + 3), c[2] + 5, 2]
    end
    [x, y, d]
  end

  # Recarga la zona (eventos y guardias como al entrar) y coloca a Snake en la entrada
  def restart(map_id = $game_map.map_id)
    x, y, d = entrance(map_id)
    MGAlert.reset
    MGGenome.battle = nil; pbDeregisterPartner                                   # (si caiste en un combate de historia)
    $game_player.mg_reset_stance if $game_player.respond_to?(:mg_reset_stance)
    $map_factory.setup(map_id)
    $game_temp.player_new_map_id = map_id
    $game_temp.player_new_x = x; $game_temp.player_new_y = y; $game_temp.player_new_direction = d
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_entrance
end

class Scene_Map
  alias __mg_zone_transfer_player transfer_player unless method_defined?(:__mg_zone_transfer_player) || private_method_defined?(:__mg_zone_transfer_player)
  def transfer_player(*args)
    from = $game_map.map_id
    changed = from != $game_temp.player_new_map_id
    __mg_zone_transfer_player(*args)
    return if !changed || MGZone::ROOMS.include?(from)                                    # (al salir de un almacen, la entrada sigue siendo la de antes)
    $PokemonGlobal.mg_entrance = [$game_map.map_id, $game_player.x, $game_player.y, $game_player.direction]
  end
end

module MGAlert
  def self.reset
    @phase = :normal; @saved_bgm = nil; @scripted = nil; hud_hide
  end
end

class Game_Player
  def mg_reset_stance
    @mg_crouch = false; @mg_box = false
    @move_timer = nil                                                    # (sin acabar el paso que daba al caer: si no, se le veia arrastrado
    set_movement_type(:walking_stopped)                                  #   por el mapa hasta la entrada)
  end
end

module MGGameOver
  module_function

  # Devuelve true para CONTINUAR, false para SALIR
  def show
    pbBGMStop; pbBGSStop
    pbMEPlay("Game Over")                                     # ("Mission Failed" de MGS1, una vez: Audio/ME/Game Over.ogg; nada mas caer, con los gritos)
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 99999
    bg = Sprite.new(vp); bg.bitmap = Bitmap.new(w, h); bg.bitmap.fill_rect(0, 0, w, h, Color.black)
    txt = Sprite.new(vp); txt.bitmap = Bitmap.new(w, h); b = txt.bitmap
    say = lambda do |text, y, size, col, secs|
      b.font.name = MessageConfig.pbGetSystemFontName; b.font.size = size; b.font.bold = size > 30
      tw = b.text_size(text).width
      b.font.color = Color.new(0, 0, 0, 160); b.draw_text(((w - tw) / 2) + 2, y + 2, tw + 8, size + 8, text)
      b.font.color = col; b.draw_text((w - tw) / 2, y, tw + 8, size + 8, text)
      t = System.uptime
      while System.uptime - t < secs
        Graphics.update; Input.update
      end
    end
    voice = Color.new(150, 200, 215)
    name = mg_player_name("Snake")                            # (el nombre en clave del jugador)
    say.call(_INTL("¿{1}?", name), 110, 26, voice, 0.9)
    say.call(_INTL("¿{1}?", name), 146, 26, voice, 0.9)
    say.call(name == "Snake" ? _INTL("¡¡SNAAAAAAKE!!") : _INTL("¡¡{1}!!", name.upcase), 182, 30, voice, 1.2)
    b.clear
    say.call(_INTL("GAME OVER"), 120, 56, Color.new(220, 40, 30), 0.8)
    choice = 0
    opts = [_INTL("CONTINUAR"), _INTL("SALIR")]
    menu = Sprite.new(vp); menu.bitmap = Bitmap.new(w, 120); menu.y = 220
    draw = lambda do
      mb = menu.bitmap; mb.clear
      mb.font.name = MessageConfig.pbGetSystemFontName; mb.font.size = 28
      opts.each_with_index do |o, i|
        col = (i == choice) ? Color.new(240, 240, 240) : Color.new(110, 110, 110)
        t = (i == choice) ? "> #{o} <" : o; tw = mb.text_size(t).width
        mb.font.color = col; mb.draw_text((w - tw) / 2, i * 40, tw + 8, 36, t)
      end
    end
    draw.call
    loop do
      Graphics.update; Input.update
      if Input.trigger?(Input::UP) || Input.trigger?(Input::DOWN)
        choice = 1 - choice; pbPlayCursorSE; draw.call
      end
      break if Input.trigger?(Input::USE)
    end
    pbPlayDecisionSE
    [bg, txt, menu].each { |s| s.bitmap.dispose; s.dispose }; vp.dispose
    choice == 0
  end
end

# Derrota: GAME OVER de MGS en vez de "vuelves al Centro Pokemon"
alias __mg_pbStartOver pbStartOver unless Object.private_method_defined?(:__mg_pbStartOver) || Object.method_defined?(:__mg_pbStartOver)
def pbStartOver(gameover = false)
  return __mg_pbStartOver(gameover) if pbInBugContest?
  $stats.blacked_out_count += 1
  if !MGGameOver.show
    $scene = pbCallTitle                                   # SALIR: a la pantalla de titulo
    return
  end
  $player.heal_party
  pbCancelVehicles; Followers.clear
  MGZone.restart
  $scene.transfer_player if $scene.is_a?(Scene_Map)
  $game_map.refresh
end

# Al cargar partida se empieza en la entrada de la zona (como en MGS1)
module Game
  class << self
    alias __mg_zone_load load unless method_defined?(:__mg_zone_load) || private_method_defined?(:__mg_zone_load)
    def load(save_data)
      __mg_zone_load(save_data)
      [:BINOCULARS, :CIGARETTES].each { |it| $bag.add(it) if !$bag.has?(it) && !$player.party.empty? }   # equipo inicial (partidas antiguas)
      MGReady.sweep                                                                  # objetos de uso en el mapa, al boton Select
      $bag.mg_tidy_cards                                                             # (una sola tarjeta: partidas de antes)
      MGAlert.reset
      here = (MGGuarida::ISLAND + [142, 143, 144, 145]).include?($game_map.map_id)  # (en la isla Akun y sus carpas, el posjuego: donde se guardo;
      x, y, d = here ? [$game_player.x, $game_player.y, $game_player.direction] : MGZone.entrance   #  el autor)
      $map_factory.setup($game_map.map_id)                                           # (el mapa, siempre leido de nuevo: la partida guarda el de
      #                                                                                 cuando se guardo, y con el tileset de ahora salia revuelto)
      $game_player.moveto(x, y)
      { 2 => :turn_down, 4 => :turn_left, 6 => :turn_right, 8 => :turn_up }[d]&.then { |m| $game_player.send(m) }
      $game_player.center(x, y)
      MGBridge.refresh(true) if defined?(MGBridge)                                     # en la entrada: arriba o abajo segun por donde se entro
      MGRappel.on_load
    end
  end
end
