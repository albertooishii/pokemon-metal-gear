#===============================================================================
# Pokemon Metal Gear: la pelea con el Ninja antes del combate (MGS1, el laboratorio de Otacon). Dos fases, como en MGS1:
#   1. Mano a mano: el Ninja empieza saltando sobre Snake y luego corre por la sala, lejos de el (cada poco, va a por el); si Snake se le acerca, salta sobre su casilla (en el aire, su sombra
#      marca donde va a caer); si sigue ahi al caer, sus Pokemon pierden vida (nunca de la mitad para abajo) y sale despedido. Al caer
#      se queda un momento quieto: si Snake esta pegado a el y pulsa A, le golpea. En otro momento, casi siempre le para el golpe y
#      contraataca. Una granada chaff lo deja aturdido, quieto en su sitio, un rato (como en MGS1).
#   2. Camuflaje optico: invisible (con las gafas termicas se le ve en rojo), escondido en un rincon del laboratorio. Cada poco
#      vuelve a saltar sobre Snake y se va corriendo, invisible, a esconderse en otro sitio. Si Snake lo encuentra (pegado a el, mirandole, boton A), le golpea.
# Tres golpes en cada fase y empieza el combate Pokemon (cada golpe le quita a su equipo un poco de vida, como el C4 a Ocelot).
# La escena es el evento "Escena del Ninja" (tools/lab_events.rb): MGNinja.start al acabar la presentacion; al terminar, su
# interruptor B (pagina del combate).
#===============================================================================
module MGNinja
  MAP, SCENE_EV, NINJA_EV = 96, 20, 21
  SPEED = 3                       # fase 2, cuando va a por Snake (como Snake andando: le sigue sin pararse, sin echarsele encima)
  RUN_SPEED = 4                   # fase 1: corre por la sala (mas rapido que Snake)
  SNEAK_SPEED = 5                 # fase 2: invisible, corre aun mas a su escondite
  NEAR = 2                        # fase 1: si Snake se acerca a esta distancia, salta sobre el
  FLEE = 5                        # fase 1: si Snake se acerca a su destino a esta distancia, cambia de rumbo
  STUN = 6.0                      # fase 1: segundos aturdido por una granada chaff
  RUSH = 6.0..9.0                 # fase 1: cada cuanto deja de huir y va a por Snake
  CALM = 1.5                      # fase 1: tras atacar, lo que tarda en volver a saltar (primero se aleja)
  HITS = 3                        # golpes de cada fase
  JUMP_HIT = 1.0 / 8              # lo que quita su salto si cae encima
  AIM_TIME = [nil, 0.6, 1.1]      # (por fase) lo que tarda en saltar desde que apunta
  RECOVER = 1.3                   # quieto al caer: se le puede golpear
  PARRY = 0.8                     # fase 1: si Snake le golpea sin que acabe de caer, lo que para el golpe (y contraataca)
  HIDE_TIME = 10.0                # fase 2: segundos quieto en su escondite antes de ir a por Snake
  CAMO = 10                       # opacidad con el camuflaje optico (casi invisible); con las gafas termicas, mas y en rojo
  CAMO_GOGGLES = 150
  PEAK = 3                        # alto del salto, en casillas (cae con fuerza)
  NEAR_TIME = 1.0                 # escondido y Snake a su lado: lo que tarda en saltar o irse a otro escondite
  HIT_LINES = [_INTL("Ninja: Bien. Ahora luchemos como guerreros. Mano a mano, es la base de todo combate."),
               _INTL("Ninja: Solo un idiota confía su vida a un arma."),
               _INTL("Ninja: ¡Bien hecho, Snake!"),
               nil,                                                    # (el cuarto, sin frase)
               _INTL("Ninja: ¿Cómo antes? He esperado mucho este dolor..."),
               _INTL("Ninja: ¡Dame más fuerte!")]
  module_function

  class << self; attr_reader :hits; end
  def active? = @on && $game_map&.map_id == MAP
  def ninja = $game_map.events[NINJA_EV]
  def now = System.uptime
  def player_xy = [$game_player.x, $game_player.y]
  def dist(a, b) = (a[0] - b[0]).abs + (a[1] - b[1]).abs

  # spots: recovecos donde se esconde en la fase 2 (el primero, el de la primera vez, que enfoca la camara: en MGS1, entre la mesa y los
  # servidores de la izquierda)
  def start(spots)
    pbBGMPlay("Duel")
    @spots = spots; @on = true; @busy = false; @hits = 0; @phase = 1; @hides = 0; @taunted = false
    @state = :roam; @goal = nil; @chaff = false; @calm_until = 0
    o = ninja; o.move_speed = RUN_SPEED; o.through = false; o.opacity = 255
    @tiles = (0...$game_map.width).to_a.product((0...$game_map.height).to_a).select { |x, y| free?(x, y) }   # (por donde corre)
    aim(o)                                                             # nada mas empezar, salta sobre Snake; despues, a correr
    @mark = Sprite.new(Spriteset_Map.viewport)                         # su sombra donde va a caer, mientras esta en el aire (gris azulado,
    @mark.bitmap = Bitmap.new(32, 16)                                  #   semitransparente y con el borde suave, en pixeles de 2)
    [[0, 4, 32, 8, 50], [4, 2, 24, 12, 50], [10, 0, 12, 16, 50], [4, 4, 24, 8, 100], [10, 2, 12, 12, 100]].each { |x, y, w, h, a| @mark.bitmap.fill_rect(x, y, w, h, Color.new(40, 50, 70, a)) }   # (borde, dentro)
    @mark.ox = 16; @mark.oy = 8; @mark.visible = false
  end

  def stop
    @on = false
    @mark&.dispose; @mark = nil
  end

  def finish
    stop
    $game_self_switches[[MAP, SCENE_EV, "B"]] = true
    $game_map.need_refresh = true
  end

  def update
    (@bars ||= MGBars.new).boss(active?, "NINJA", 1 - (@hits.to_i / (HITS * 2.0)))   # (la vida: barras.rb; sus dos fases)
    return if @busy
    @busy = true
    begin
      tick
    ensure
      @busy = false
    end
  end

  def tick
    if @on && $game_map.map_id != MAP                                # (se ha ido del mapa: la escena vuelve a empezar)
      stop; $game_self_switches[[MAP, SCENE_EV, "A"]] = false
    end
    MGHint.show(active? && !pbMapInterpreterRunning? && !$game_temp.message_window_showing && can_punch? ? ["boton_a", _INTL("Golpear")] : nil) if @on || @hinted
    @hinted = @on                                                     # (el aviso de abajo, como el del suelo electrificado: accion.rb)
    return if !active? || pbMapInterpreterRunning?
    o = ninja
    o.opacity = (MGMines.goggles? ? CAMO_GOGGLES : CAMO) if %i[hidden sneak stalk].include?(@state)   # (camuflaje optico; con las gafas, su calor)
    draw_mark
    @chaff = false if !MGChaff.active?                                # granada chaff: aturdido (si salta, al caer), una vez por granada
    if @phase == 1 && MGChaff.active? && !@chaff && %i[roam recover].include?(@state)
      @chaff = true; @state = :stunned; @stun_until = now + STUN
    end
    case @state
    when :roam   then roam(o)
    when :stunned
      o.turn_generic([2, 4, 6, 8].sample) if (now * 3).to_i != @look_t && (@look_t = (now * 3).to_i)   # (mira a todos lados, perdido)
      flee if now >= @stun_until
    when :aim    then jump(o) if now >= @t + AIM_TIME[@phase]
    when :jump   then land(o) if !o.jumping?
    when :recover
      return if now < @t + RECOVER
      @phase == 1 ? flee : hide(o)
    when :hidden then lurk(o)
    when :sneak  then sneak(o)
    when :stalk  then stalk(o)
    end
  end

  # escondido: un buen rato quieto; si Snake llega a su lado y no le golpea enseguida, salta sobre el o se va a otro escondite; si no,
  # pasado el rato, va a por el
  def lurk(o)
    if dist([o.x, o.y], player_xy) == 1
      @near_since ||= now
      (rand < 0.5 ? aim(o) : hide(o)) if now >= @near_since + NEAR_TIME
    else
      @near_since = nil
      @state = :stalk if now >= @t + HIDE_TIME
    end
  end

  # tras atacar (o ser golpeado o aturdido), primero se aleja: un rato sin saltar aunque Snake este cerca
  def flee = (@state = :roam; @goal = nil; @calm_until = now + CALM)

  # fase 1: corre por la sala hacia una casilla lejos de Snake (otra al llegar o si Snake se le pone en medio); si Snake se le acerca,
  # salta sobre el; y cada poco (RUSH segundos) deja de huir y va a por el
  def roam(o)
    return if o.moving?
    return aim(o) if dist([o.x, o.y], player_xy) <= NEAR && now >= @calm_until
    @rush_at ||= now + RUSH.min + (rand * (RUSH.max - RUSH.min))
    if now >= @rush_at
      dir = MGGuard.step_toward(o, *player_xy)
      return o.move_generic(dir) if dir
    end
    @goal = nil if @goal == [o.x, o.y] || (@goal && dist(@goal, player_xy) < FLEE)
    @goal ||= @tiles.max_by(20) { |t| dist(t, player_xy) }.sample     # (una de las mas alejadas de Snake: huye de el)
    dir = @goal && MGGuard.step_toward(o, *@goal)
    dir ? o.move_generic(dir) : @goal = nil
  end

  # fase 2: sale del escondite a por Snake y, ya pegado a el (en la casilla de al lado), salta sobre el; nunca desde lejos
  def stalk(o)
    return if o.moving?
    return aim(o) if dist([o.x, o.y], player_xy) == 1
    dir = MGGuard.step_toward(o, *player_xy)
    o.move_generic(dir) if dir
  end

  # apunta a la casilla de Snake y, al poco, salta sobre ella
  def aim(o)
    @target = player_xy; @state = :aim; @t = now; @rush_at = nil
    o.opacity = 255 if @phase == 2                                   # (se deja ver al atacar)
    o.turn_toward_player
    pbSEPlay("Vs sword")
    if @phase == 2 && !@taunted                                        # (la primera vez que le ataca invisible)
      @taunted = true; pbMessage(_INTL("Ninja: ¿Hacia dónde miras?")); @t = now
    end
  end

  def jump(o)                                                         # alto (PEAK casillas) y sin prisa: se ve venir y cae con fuerza
    o.through = true
    o.jump(@target[0] - o.x, @target[1] - o.y)
    o.jump_speed = 2; o.instance_variable_set(:@jump_peak, PEAK * Game_Map::TILE_HEIGHT)
    o.opacity = CAMO                                                   # (en el aire, con el camuflaje: se ve al caer)
    @state = :jump
  end

  def land(o)
    o.through = false; o.jump_speed = 3; o.opacity = 255
    $game_screen.start_shake(8, 16, 14); pbSEPlay("Player fall")
    MGSlash.cut(@target[0], @target[1] - 0.4, %i[h d d2].sample, wait: false)   # (el tajo, al caer: MGSlash, escenas.rb)
    if player_xy == @target                                          # le ha caido encima: dano y Snake sale despedido
      pbMGHurtParty(JUMP_HIT)
      knock($game_player, o)
    else
      pbSEPlay("Player bump")
    end
    @state = :recover; @t = now
  end

  # aparta a quien sea (Snake o el Ninja) una casilla (o dos) en direccion contraria al otro, si hay sitio
  def knock(who, from, n = 1)
    dx, dy = (who.x <=> from.x), (who.y <=> from.y)
    dx, dy = [[0, 1], [1, 0], [0, -1], [-1, 0]].find { |a, b| free?(who.x + a, who.y + b) } || [0, 0] if dx == 0 && dy == 0
    k = (1..n).to_a.reverse.find { |m| (1..m).all? { |j| free?(who.x + (dx * j), who.y + (dy * j)) } } || 0
    who.jump(dx * k, dy * k)
  end

  def free?(x, y) = $game_map.valid?(x, y) && $game_map.passable?(x, y, 0) && !$game_map.events.values.any? { |e| e.x == x && e.y == y && !e.through && e.character_name != "" }

  # fase 2: va corriendo, invisible, a esconderse en un recoveco (la primera vez, en el de MGS1; despues, en uno de los mas alejados
  # de Snake); por el camino tambien se le puede golpear. Nunca aparece de golpe: si Snake le corta el paso, va a otro
  def hide(o, spot = nil)
    o.opacity = CAMO; o.move_speed = SNEAK_SPEED
    @goal = spot || @spots[1..].reject { |s| s == [o.x, o.y] }.sort_by { |s| -dist(s, player_xy) }.first(4).sample
    @state = :sneak; @near_since = nil
  end

  def sneak(o)
    return if o.moving?
    if [o.x, o.y] != @goal
      dir = MGGuard.step_toward(o, *@goal)
      if !dir                                                           # (Snake le corta el paso: a otro escondite al que si
        alt = @spots.reject { |sp| sp == [o.x, o.y] || sp == @goal }.sort_by { |sp| -dist(sp, player_xy) }   #   llegue; si no
        g = alt.find { |sp| MGGuard.step_toward(o, *sp) }                  #   hay ninguno, pasa a traves de Snake)
        return @goal = g if g
        $game_player.through = true
        dir = MGGuard.step_toward(o, *@goal)
        dir && o.move_generic(dir)
        $game_player.through = false
        return
      end
      return o.move_generic(dir)
    end
    o.move_speed = SPEED; o.turn_down
    @state = :hidden; @t = now
    @hides += 1
    if @hides == 1 then MGCam.look(*@goal, 0.9); pbWait(0.8); MGCam.back(0.9)   # (la primera vez, la camara enfoca donde se esconde, como en MGS1)
    elsif @hides == 2 then pbMessage(_INTL("Ninja: ¡Aquí estoy, Snake!"))       # (la segunda, le llama)
    end
  end

  # boton A: un golpe si el Ninja esta justo delante de Snake, en cualquier momento salvo en el aire (si estaba marcando, no salta)
  def punch
    return false if @busy || !can_punch?
    p = $game_player; o = ninja
    p.turn_generic(o.x > p.x ? 6 : o.x < p.x ? 4 : o.y > p.y ? 2 : 8)  # (se vuelve hacia el)
    return parry(o, p) if @phase == 1 && !%i[recover stunned].include?(@state) && rand < PARRY
    @busy = true
    begin
      @hits += 1
      pbSEPlay("Battle damage super"); $game_screen.start_shake(4, 10, 6); MGRumble.pulse(200, 0.6)
      o.opacity = 255; o.turn_toward_player
      knock(o, p, 2) if @phase == 1
      pbMessage(HIT_LINES[@hits - 1]) if HIT_LINES[@hits - 1]
      if @hits >= HITS * 2 then finish
      elsif @hits == HITS                                           # fin de la fase 1: el camuflaje optico
        pbMessage(_INTL("Ninja: Snake, date prisa y cógeme."))
        8.downto(0) { |k| o.opacity = k * 30; pbWait(0.04) }
        @phase = 2; hide(o, @spots[0])
      elsif @phase == 2 then hide(o)
      elsif @state != :stunned then flee                              # (vuelve a correr; aturdido, sigue quieto)
      end
    ensure
      @busy = false
    end
    true
  end

  # fase 1: le para el golpe con la espada y contraataca (Snake sale despedido) y vuelve a correr
  def parry(o, p)
    o.turn_toward_player
    pbSEPlay("Vs sword")
    if @phase == 2 && !@taunted                                        # (la primera vez que le ataca invisible)
      @taunted = true; pbMessage(_INTL("Ninja: ¿Hacia dónde miras?")); @t = now
    end; $game_screen.start_shake(4, 12, 6)
    MGSlash.cut((o.x + p.x) / 2.0, ((o.y + p.y) / 2.0) - 0.4, %i[d d2].sample, wait: false, sound: false)   # (el tajo con que para el golpe)
    pbMGHurtParty(JUMP_HIT / 2)
    knock(p, o, 2)
    flee
    true
  end

  def can_punch?                                                      # (el Ninja en la casilla de al lado de Snake, y no en el aire; con
    return false if !active? || $game_player.moving? || @state == :jump   #   su aviso abajo, "A Golpear": MGHint)
    dist([ninja.x, ninja.y], player_xy) == 1
  end

  def draw_mark
    return if !@mark
    @mark.visible = @state == :jump
    return if !@mark.visible
    sx, sy = MGMoveAnim.tile_screen(*@target)
    @mark.x = sx; @mark.y = sy - 18; @mark.z = sy - 40
  end
end

class Scene_Map
  alias __mg_ninja_update_spritesets updateSpritesets unless method_defined?(:__mg_ninja_update_spritesets) || private_method_defined?(:__mg_ninja_update_spritesets)
  def updateSpritesets(*args)
    __mg_ninja_update_spritesets(*args)
    MGNinja.update
  end
end

class Game_Player
  alias __mg_ninja_update update unless method_defined?(:__mg_ninja_update) || private_method_defined?(:__mg_ninja_update)
  def update
    MGNinja.punch if Input.trigger?(Input::USE) && MGNinja.active? && !pbMapInterpreterRunning?
    __mg_ninja_update
  end
end

# lo que les han quitado los golpes del minijuego a sus Pokemon (los seis: la mitad)
EventHandlers.add(:on_trainer_load, :mg_ninja_hits,
  proc { |tr|
    next if !tr || tr.trainer_type != :NINJA || MGNinja.hits.to_i <= 0
    tr.party.each { |pk| pk.hp = pk.totalhp - (pk.totalhp * MGNinja.hits / 12) }
  }
)
