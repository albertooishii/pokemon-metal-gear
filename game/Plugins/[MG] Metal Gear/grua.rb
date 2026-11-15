#===============================================================================
# Pokemon Metal Gear: la grua del alto horno (MGS1: "pegate a la pared para cruzar esta cornisa alta sobre el foso; agachate cuando se
# acerque la grua"). Va y viene por la cornisa con su caja de acero colgando (evento "Grua"; su sombra, el evento "Sombra", por debajo de
# los personajes: tools/horno_events.rb). Si la caja (3 casillas de ancho) pilla a Snake de pie en la cornisa, lo tira: donde debajo esta
# la isla pequena, cae a ella y pierde vida; donde esta el metal fundido, muere (GAME OVER). Agachado, pasa por debajo (el autor).
#===============================================================================
module MGCrane
  MAP = 115
  ROW = 5                                                                 # la fila de la cornisa
  ISLE = 2..5                                                             # sus columnas con la isla debajo (se cae a su fila 10)
  HURT = 1.0 / 4                                                          # lo que quita al equipo el golpe y la caida a la isla
  REACH = 1.3                                                             # (la caja, centrada en la grua: 3 casillas, con un poco de margen)
  module_function

  def crane = $game_map.events.values.find { |e| e.name == "Grua" }
  def hit?                                                                # (lo mira el evento en paralelo de la grua)
    return false if $game_map&.map_id != MAP
    c = crane or return false
    p = $game_player
    return false if p.y != ROW || p.mg_crouching? || p.jumping? || p.move_route_forcing
    cx = c.real_x.to_f / Game_Map::REAL_RES_X; px = p.real_x.to_f / Game_Map::REAL_RES_X
    (px - cx).abs <= REACH
  end
  def over_isle? = ISLE.include?($game_player.x)
  def hit_fx = (pbSEPlay("Player bump", 90); $game_screen.start_shake(6, 14, 10); $game_player.turn_down)
  def hurt                                                                # (cayo a la isla)
    pbSEPlay("Battle damage normal"); pbMGHurtParty(HURT)
    pbStartOver(true) if $player.able_pokemon_count == 0
  end
  def burn                                                                # (cayo al metal fundido: el destello y Snake desaparece; la espera, en
    $game_screen.start_flash(Color.new(255, 170, 60, 220), 12); pbSEPlay("Battle damage weak", 90)   #   el evento: un pbWait aqui, dentro de
    $game_player.opacity = 0                                              #   un evento en paralelo, lo volvia a llamar)
  end
  def die = ($game_player.opacity = 255; pbStartOver(true))
end
