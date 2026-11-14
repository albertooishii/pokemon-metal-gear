#===============================================================================
# Pokemon Metal Gear: Sniper Wolf (MGS1, cap. 13). Desde la pasarela de la Torre de comunicaciones A, su Inteleon (habilidad
# Francotirador) dispara Disparo Certero a quien se pone a tiro; antes, el punto rojo de la mira se desliza por su cuerpo (MGS1).
# En el Pasillo subterraneo, desde que hiere a Meryl, vigila lo que se ve desde la torre: las columnas de la carretera, de la
# explanada a la sala de las minas. Quien se queda ahi, al rato recibe un disparo (sus Pokemon pierden 1/6 de vida, nunca por debajo
# de la mitad); quien pisa la carretera o se acerca a Meryl, enseguida, y vuelve corriendo a cubrirse tras el saliente (MGS1:
# "cualquier intento de asomarse tiene como consecuencia el silbido de una bala"). La escena: tools/pasillo_events.rb.
#===============================================================================
module MGWolf
  MAP, MERYL_EV, WOLF_EV = 99, 20, 21                                   # (Wolf: un evento sin grafico en su pasarela, de donde sale el tiro)
  SW_SHOT = 184                                                         # Meryl, herida: Wolf vigila
  SW_SCOPE = 185                                                        # el Telescopio, conseguido: desde ahi, el duelo (duelo_wolf.rb)
  SW_STARTED = 186                                                      # el duelo, empezado (se ha entrado en el Pasillo con el Telescopio)
  SW_DUEL = 187                                                         # hasta el duelo (duelo_wolf.rb), ya ganado
  SIGHT = 9..18                                                         # columnas que se ven desde la pasarela (las de la carretera)
  ROAD_Y = 36                                                           # de ahi para arriba, la carretera
  COVER = [19, 37]                                                      # donde se cubre Snake (a la derecha de la carretera, tras el muro;
  #                                                                       mirando hacia abajo)
  AIM, QUICK = 2.0, 0.6                                                 # segundos que apunta: a tiro / en la carretera o junto a Meryl
  HIT = 1.0 / 6
  module_function

  def active? = $game_map&.map_id == MAP && $game_switches[SW_SHOT] && !$game_switches[SW_DUEL] && !MGWolfDuel.active?

  # el punto rojo de la mira (8x8: halo y centro claro), sobre la gente
  def dot
    return @dot if @dot && !@dot.disposed?
    b = Bitmap.new(8, 8); halo = Color.new(255, 40, 30, 110); red = Color.new(255, 70, 50)
    b.fill_rect(2, 1, 4, 6, halo); b.fill_rect(1, 2, 6, 4, halo); b.fill_rect(3, 2, 2, 4, red); b.fill_rect(2, 3, 4, 2, red)
    b.fill_rect(3, 3, 2, 2, Color.new(255, 225, 205))
    vp = ($scene.spriteset.viewport1 rescue nil) || Spriteset_Map.viewport
    @dot = Sprite.new(vp); @dot.bitmap = b; @dot.ox = @dot.oy = 4; @dot.z = 999; @dot
  end
  def place(ch, k)                                                      # (k, de 0 a 1: de la cabeza a la cintura, con el pulso)
    d = dot; d.visible = true
    d.x = ch.screen_x + rand(-1..1); d.y = ch.screen_y - 26 + (14 * k).round + rand(-1..1)
  end
  def hide_dot = (@dot.visible = false if @dot && !@dot.disposed?)

  # en una escena: el punto se desliza por el cuerpo de ch, secs segundos
  def aim(ch, secs = 1.6)
    t0 = System.uptime
    while (k = (System.uptime - t0) / secs) < 1
      place(ch, (1 - Math.cos(k * Math::PI * 2)) / 2)
      Graphics.update; Input.update; pbUpdateSceneMap
    end
    hide_dot
  end

  # en una escena, mientras se habla: la mira se queda sobre ch hasta el disparo, quieta en el corazon (:heart) o recorriendole de arriba
  # abajo (:sweep)
  def target(ch, mode) = (@target = [ch, mode])
  def show_target
    ch, mode = @target
    place(ch, mode == :heart ? 0.55 : (1 - Math.cos(System.uptime * Math::PI * 1.6)) / 2)
  end

  # el disparo desde la pasarela a ch (o, sin alcanzar a nadie, a esa casilla): su estampido con eco y el fogonazo (sin la animacion del
  # movimiento: el autor, se veia raro; como en el campo nevado, wolf_campo.rb)
  def shoot(ch) = shoot_at(ch.x, ch.y)
  def shoot_at(_x, _y)
    @target = nil; hide_dot
    pbSEPlay("MGS disparo", 85)
    $game_screen.start_flash(Color.new(255, 255, 255, 120), 4)
  end

  # en el Pasillo, mientras vigila: a tiro, apunta y dispara; en la carretera o junto a Meryl, enseguida, y Snake vuelve a cubrirse
  def update
    return if MGWolfHunt.active?                                        # (en el campo nevado, su punto lo lleva la caza: wolf_campo.rb)
    return show_target if @target
    return (@t0 = @gap = nil; hide_dot) if !active? || @busy || pbMapInterpreterRunning? || $game_temp.message_window_showing || $game_temp.in_menu ||
                                   MGWolfDuel.sending?                  # (mientras sale el Pokemon del duelo, no)
    p = $game_player; m = $game_map.events[MERYL_EV]
    near = m && (p.x - m.x).abs + (p.y - m.y).abs <= 1
    seen = SIGHT.cover?(p.x)
    return (@t0 = @gap = nil; hide_dot) if !seen && !near
    quick = near || p.y <= ROAD_Y
    @t0 ||= System.uptime
    @gap ||= MGPokeRun.active? ? MGWolfDuel.shot_gap : (quick ? QUICK : AIM)   # (al Pokemon del duelo, al ritmo del duelo: duelo_wolf.rb)
    k = (System.uptime - @t0) / @gap
    return place(p, (1 - Math.cos(k * Math::PI * 4)) / 2) if k < 1
    @busy = true; @t0 = @gap = nil                                      # (mientras dura, ninguno mas: lo que espera actualiza el mapa)
    begin
      shoot(p)
      MGPokeRun.active? ? MGWolfDuel.hit(MGPokeRun.pokemon) : pbMGHurtParty(HIT)   # (al Pokemon del duelo, solo a el: duelo_wolf.rb)
      if quick && !MGPokeRun.active?                                    # (por la fila de arriba de la sala: ahi no hay minas; al Pokemon
        MGDetour.walk(p, p.x, COVER[1], 4) if p.y < COVER[1]            #   del duelo, no)
        MGDetour.walk(p, *COVER, 4); p.turn_down
      end
    ensure
      @busy = false
    end
  end
end

# mientras Wolf vigila el Pasillo, nada mas entrar, la musica de los enfrentamientos (Duel); su sonido de fondo (el viento), el del mapa
class Game_Map
  alias __mg_wolf_autoplay autoplay unless method_defined?(:__mg_wolf_autoplay) || private_method_defined?(:__mg_wolf_autoplay)
  def autoplay
    __mg_wolf_autoplay
    pbBGMPlay("Duel") if @map_id == MGWolf::MAP && $game_switches[MGWolf::SW_SHOT] && !$game_switches[MGWolf::SW_DUEL]
  end
end

class Scene_Map
  alias __mg_wolf_update_spritesets updateSpritesets unless method_defined?(:__mg_wolf_update_spritesets) || private_method_defined?(:__mg_wolf_update_spritesets)
  def updateSpritesets(*args)
    __mg_wolf_update_spritesets(*args)
    MGWolf.update
  end
end
