#===============================================================================
# Pokemon Metal Gear: la pelea con el Ninja antes del combate (MGS1, el laboratorio de Otacon). Dos fases, como en MGS1:
#   1. Mano a mano: el Ninja va a por Snake y, de vez en cuando, se para, marca en el suelo la casilla de Snake y salta sobre
#      ella; si Snake sigue ahi al caer, sus Pokemon pierden vida (nunca de la mitad para abajo) y sale despedido. Al caer se queda
#      un momento quieto: si Snake esta pegado a el, mirandole, y pulsa A, le golpea.
#   2. Camuflaje optico: invisible (con las gafas termicas se le ve en rojo), escondido en un rincon del laboratorio. Cada poco
#      vuelve a saltar sobre Snake y se esconde en otro sitio. Si Snake lo encuentra (pegado a el, mirandole, boton A), le golpea.
# Tres golpes en cada fase y empieza el combate Pokemon (cada golpe le quita a su equipo un poco de vida, como el C4 a Ocelot).
# La escena es el evento "Escena del Ninja" (tools/lab_events.rb): MGNinja.start al acabar la presentacion; al terminar, su
# interruptor B (pagina del combate).
#===============================================================================
module MGNinja
  MAP, SCENE_EV, NINJA_EV = 96, 20, 21
  SPEED = 4                       # (Snake anda a 3)
  HITS = 3                        # golpes de cada fase
  JUMP_HIT = 1.0 / 8              # lo que quita su salto si cae encima
  AIM_TIME = [nil, 0.8, 1.1]      # (por fase) lo que tarda en saltar desde que marca la casilla
  RECOVER = 1.3                   # quieto al caer: se le puede golpear
  JUMP_GAP = 2.4                  # fase 1: segundos entre salto y salto
  HIDE_TIME = 10.0                # fase 2: segundos quieto en su escondite antes de ir a por Snake
  CAMO = 22                       # opacidad con el camuflaje optico (apenas se adivina); con las gafas termicas, mas y en rojo
  CAMO_GOGGLES = 150
  PEAK = 3                        # alto del salto, en casillas (cae con fuerza)
  STEP_DELAY = 0.22               # pausa entre paso y paso al perseguir (no va pegado a los talones de Snake)
  NEAR_TIME = 1.0                 # escondido y Snake a su lado: lo que tarda en saltar o irse a otro escondite
  HIT_LINES = [_INTL("Ninja: Bien. Ahora luchemos como guerreros. Mano a mano, es la base de todo combate."),
               _INTL("Ninja: Sólo un idiota confía su vida a un arma."),
               _INTL("Ninja: ¡Bien hecho, Snake!"),
               _INTL("Ninja: ¡Ugh! Me has encontrado..."),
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
    @spots = spots; @on = true; @busy = false; @hits = 0; @phase = 1
    @state = :chase; @next_jump = now + JUMP_GAP
    o = ninja; o.move_speed = SPEED; o.through = false; o.opacity = 255
    @mark = Sprite.new(Spriteset_Map.viewport)
    @mark.bitmap = Bitmap.new(32, 16)
    [[0, 4, 32, 8], [4, 2, 24, 12], [10, 0, 12, 16]].each { |x, y, w, h| @mark.bitmap.fill_rect(x, y, w, h, Color.new(230, 50, 40, 150)) }
    @mark.ox = 16; @mark.oy = 8; @mark.visible = false
  end

  def stop
    @on = false
    @mark&.dispose; @mark = nil; @hint&.dispose; @hint = nil; @hint_vp&.dispose; @hint_vp = nil
  end

  def finish
    stop
    $game_self_switches[[MAP, SCENE_EV, "B"]] = true
    $game_map.need_refresh = true
  end

  def update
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
    return if !active? || pbMapInterpreterRunning?
    o = ninja
    o.opacity = (MGMines.goggles? ? CAMO_GOGGLES : CAMO) if %i[hidden stalk].include?(@state)   # (camuflaje optico; con las gafas, su calor)
    draw_hint
    draw_mark
    case @state
    when :chase  then chase(o)
    when :aim    then jump(o) if now >= @t + AIM_TIME[@phase]
    when :jump   then land(o) if !o.jumping?
    when :recover
      return if now < @t + RECOVER
      @phase == 1 ? (@state = :chase; @next_jump = now + JUMP_GAP + rand) : hide(o)
    when :hidden then lurk(o)
    when :stalk  then chase(o)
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

  # va a por Snake y, ya pegado a el (en la casilla de al lado), salta sobre el; nunca desde lejos
  def chase(o)
    return if o.moving? || now < (@next_step || 0)
    d = dist([o.x, o.y], player_xy)
    if d == 1 && (@state == :stalk || now >= @next_jump) then aim(o)
    elsif d == 1 then o.turn_toward_player                            # (pegado a el, esperando a poder saltar)
    else
      dir = MGGuard.step_toward(o, *player_xy)
      o.move_generic(dir) if dir
      @next_step = now + STEP_DELAY
    end
  end

  # marca la casilla de Snake y, al poco, salta sobre ella
  def aim(o)
    @target = player_xy; @state = :aim; @t = now
    o.opacity = 255 if @phase == 2                                   # (se deja ver al atacar)
    o.turn_toward_player
    pbSEPlay("Vs sword")
  end

  def jump(o)                                                         # alto (PEAK casillas) y sin prisa: se ve venir y cae con fuerza
    o.through = true
    o.jump(@target[0] - o.x, @target[1] - o.y)
    o.jump_speed = 2; o.instance_variable_set(:@jump_peak, PEAK * Game_Map::TILE_HEIGHT)
    @state = :jump
  end

  def land(o)
    o.through = false; o.jump_speed = 3
    $game_screen.start_shake(8, 16, 14); pbSEPlay("Player fall")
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

  # fase 2: se esconde en un recoveco (la primera vez, en el de MGS1; despues, en uno de los mas alejados de Snake)
  def hide(o, spot = nil)
    o.opacity = CAMO
    spot ||= @spots[1..].reject { |s| s == [o.x, o.y] }.sort_by { |s| -dist(s, player_xy) }.first(4).sample
    o.moveto(*spot); o.turn_down
    @state = :hidden; @t = now; @near_since = nil
  end

  # boton A: un golpe si el Ninja esta justo delante de Snake, en cualquier momento salvo en el aire (si estaba marcando, no salta)
  def punch
    return false if @busy || !can_punch?
    p = $game_player; o = ninja
    p.turn_generic(o.x > p.x ? 6 : o.x < p.x ? 4 : o.y > p.y ? 2 : 8)  # (se vuelve hacia el)
    @busy = true
    begin
      @hits += 1
      pbSEPlay("Battle damage super"); $game_screen.start_shake(4, 10, 6)
      o.opacity = 255; o.turn_toward_player
      knock(o, p, 2) if @phase == 1
      pbMessage(HIT_LINES[@hits - 1])
      if @hits >= HITS * 2 then finish
      elsif @hits == HITS                                           # fin de la fase 1: el camuflaje optico
        pbMessage(_INTL("Ninja: Snake, date prisa y cógeme."))
        8.downto(0) { |k| o.opacity = k * 30; pbWait(0.04) }
        @phase = 2; hide(o, @spots[0])
        MGCam.look(*@spots[0], 0.9); pbWait(0.8); MGCam.back(0.9)           # (la camara enfoca donde se esconde, como en MGS1)
      elsif @phase == 2 then hide(o)
      else @state = :recover; @t = now; @next_jump = now + RECOVER + JUMP_GAP
      end
    ensure
      @busy = false
    end
    true
  end

  def can_punch?                                                      # (el Ninja en la casilla de al lado de Snake, y no en el aire;
    return false if !active? || $game_player.moving? || @state == :jump   #   sin mirar @busy: el aviso se pinta dentro de tick)
    dist([ninja.x, ninja.y], player_xy) == 1
  end

  # el boton A sobre Snake cuando puede golpear (como los botones de la GBA: un circulo con la A)
  def draw_hint
    if !@hint || @hint.disposed?
      @hint_vp ||= Viewport.new(0, 0, Graphics.width, Graphics.height); @hint_vp.z = 99_000   # (su propio visor: encima de todo)
      @hint = Sprite.new(@hint_vp); b = Bitmap.new(22, 22); @hint.bitmap = b
      b.fill_rect(5, 1, 12, 20, Color.new(60, 64, 72)); b.fill_rect(1, 5, 20, 12, Color.new(60, 64, 72)); b.fill_rect(3, 3, 16, 16, Color.new(60, 64, 72))
      b.fill_rect(6, 2, 10, 18, Color.new(150, 156, 168)); b.fill_rect(2, 6, 18, 10, Color.new(150, 156, 168)); b.fill_rect(4, 4, 14, 14, Color.new(150, 156, 168))
      b.font.size = 18; b.font.bold = true; b.font.color = Color.new(250, 250, 250); b.draw_text(0, 0, 22, 22, "A", 1)
      @hint.ox = 11; @hint.oy = 22
    end
    @hint.visible = can_punch?
    return if !@hint.visible
    @hint.x = $game_player.screen_x; @hint.y = $game_player.screen_y - 70   # (encima de la cabeza)
  end

  def draw_mark
    return if !@mark
    @mark.visible = @state == :aim && (now * 6).to_i.even?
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
