#===============================================================================
# Pokemon Metal Gear: aviso del boton A sobre Snake ("A Entrar", "A Estrangular"...) cuando hay algo que hacer
# delante, y el estrangulamiento por la espalda (MGS1): el guardia cae inconsciente 30 s sin combate y luego se
# levanta y vuelve a su ronda. Si Snake esta tumbado, al pulsar A se pone de pie y estrangula.
# Entrar en un conducto: con A (Snake se tumba y entra solo) o tumbado avanzando hacia la boca.
#===============================================================================
module MGAction
  KO_TIME = 30.0
  LABELS = { "Conducto" => "Entrar", "Ascensor" => "Usar", "Puerta del ascensor" => "Abrir", "Boton del ascensor" => "Llamar", "Catre" => "Descansar", "PC" => "Usar",
             "Item" => "Coger", "Vial" => "Coger", "Rejilla" => "Asomarse", "Puerta" => "Abrir",
             "Escalerilla" => "Subir", "Puerta al Cañón" => "Examinar", "Compuerta" => "Abrir", "Caja" => "Abrir", "Muro de cemento" => "Examinar", "Johnny" => "Hablar", "Panel del montacargas" => "Activar",
             "Ventana" => "Observar", "Paracaídas" => "Examinar", "Barandilla" => "Saltar", "Soldado muerto" => "Examinar", "Jefe DARPA" => "Examinar", "Baker muerto" => "Examinar",
             "Wolf muerta" => "Examinar", "Terminal" => "Usar", "Papel" => "Leer", "Consola" => "Usar", "Escáner" => "Usar", "Lector" => "Usar",
             "Vitrina" => "Examinar", "Tanque" => "Examinar", "Cartel" => "Examinar", "Papelera" => "Examinar", "Panel del ascensor" => "Usar",
             "Puerta de celda" => "Abrir", "Escalera rota" => "Examinar", "Ofrenda" => "Examinar", "Camilla" => "Usar", "Cajas" => "Examinar",
             "Grieta" => "Entrar", "Mostrador" => "Hablar", "Libreria" => "Examinar", "Puerta del laboratorio" => "Abrir", "Llave de alto voltaje" => "Usar",
             "Taquilla" => "Esconderse", "Maquina de fosiles" => "Usar", "Maquina de formas" => "Usar", "Meryl" => "Hablar", "Cachorro" => "Examinar",
             "Maletin de Snake" => "Abrir", "Traje" => "Examinar", "Liquid tendido" => "Examinar", "Santuario" => "Examinar", "Marcas" => "Ver",
             "Baker" => "Hablar", "Artillero" => "Examinar", "Uniforme" => "Examinar", "Otacon" => "Hablar", "Mantis" => "Examinar",
             "Mapa" => "Examinar", "Ficha" => "Leer", "Radio" => "Escuchar", "Orden" => "Leer", "Informe" => "Leer", "Taza" => "Examinar",   # (las carpas
             "Diario" => "Leer", "Latas" => "Examinar", "Estufa" => "Examinar", "Manual" => "Leer", "Catre deshecho" => "Examinar" }   #  de la unidad)
  #   (todo evento que se usa con A lleva su aviso; los Pokemon que viven en los mapas, "Hablar": label_of. Sin aviso a proposito: los objetos
  #   enterrados del campo de minas, que se confundirian con los Voltorb, y los legendarios, como en Pokemon)
  HERE_LABELS = { "Hueco" => "Bajar", "Rejilla del suelo" => "Asomarse" }                            # eventos que se usan desde su propia casilla
  module_function

  def front = [$game_player.x + ($game_player.direction == 6 ? 1 : $game_player.direction == 4 ? -1 : 0),
               $game_player.y + ($game_player.direction == 2 ? 1 : $game_player.direction == 8 ? -1 : 0)]
  def events_in_front = (fx, fy = front; $game_map.events.values.select { |e| e.x == fx && e.y == fy && MGLevel.same?($game_player, e) && !across_fence?(e) })

  # entre Snake y lo que tiene delante, un borde que no se cruza (una valla de lado: los bits de paso de su casilla hacia donde mira): un
  # objeto del otro lado no se coge (el autor), ni sale su aviso. Solo los objetos: lo que se usa a traves de un borde (la barandilla que se
  # salta) sigue igual
  def fenced_front?
    p = $game_player; bit = { 2 => 1, 4 => 2, 6 => 4, 8 => 8 }[p.direction]; m = $game_map
    [0, 1, 2].any? { |l| (t = m.data[p.x, p.y, l].to_i) > 0 && (m.passages[t] & 0x0f) != 0x0f && (m.passages[t] & bit) != 0 }
  end
  def across_fence?(ev) = ev.name.start_with?("Item", "Vial") && fenced_front?

  # Guardia al que se puede estrangular: delante de Snake, de espaldas (mirando hacia donde mira Snake) y sin verle,
  # o dormido / aturdido (por cualquier lado). Desde un hueco donde no le ven ni pegado (bajo una persiana, en un
  # conducto: MGGuard.no_go?), tambien de lado: basta con que no le mire de frente
  def strangle_target
    events_in_front.find do |e|
      next false if !e.mg_guard? || e.mg_ko? || !e.mg_guard_active?             # (vencido: ya en el suelo, nada que estrangular)
      next false if MGGuard.sleeping?(e)                                        # dormido: con A se despierta (y te ve)
      next true if e.mg_guard_state == :stunned
      next false if e.mg_guard_state == :alert
      e.direction == $game_player.direction ||
        (e.direction != 10 - $game_player.direction && MGGuard.no_go?($game_player.x, $game_player.y))
    end
  end

  def name(ev) = ev.name.dup.force_encoding(Encoding::UTF_8).gsub(/\s+\w*\([^)]*\)/, "")   # (sin sus marcas: offset(), Golpes(), (pared)...)
  def label_of(n) = LABELS[n] || ("Hablar" if n.start_with?("Pokemon "))
  def usable?(ev) = ev.list&.any? { |c| ![0, 108, 408].include?(c.code) }   # (una puerta ya abierta, p. ej., no tiene nada que hacer, aunque
  #                                                                       lleve una nota, como "se cierra": sin aviso)
  # Caja-cofre (dos casillas: el evento con dibujo y el de su izquierda, que abre la misma)
  def chest_of(ev) = !["", "door_block"].include?(ev.character_name) ? ev : $game_map.events.values.find { |c| c.name == "Caja" && !["", "door_block"].include?(c.character_name) && c.y == ev.y && c.x == ev.x + 1 }                     # (los nombres con tilde vienen del mapa en binario)

  # Las grietas de la Cueva, como los conductos (el autor): de pie ante una, «A Entrar»; con A, Snake se tumba y entra (solo ahi:
  # en los demas huecos de gatear, como las campanas del Muelle, no)
  CRAWL_MOUTH_MAPS = [98]
  def crawl_mouth?
    p = $game_player
    return false if !CRAWL_MOUTH_MAPS.include?($game_map&.map_id) || !p.respond_to?(:mg_crouching?) || p.mg_crouching?
    fx, fy = front
    ($game_map.terrain_tag(fx, fy).id == :Crawl && $game_map.terrain_tag(p.x, p.y).id != :Crawl) rescue false
  end

  def label
    return "Estrangular" if strangle_target
    return "Entrar" if crawl_mouth?
    return _INTL("Enviar a {1}", MGElectric.runner.name) if MGPokeRun.at_edge?   # (al borde del suelo electrificado: electrico.rb)
    return _INTL("Enviar a {1}", MGWolfDuel.shooter.name) if MGWolfDuel.send_spot?   # (y al de la carretera de Wolf: duelo_wolf.rb)
    return "Granada" if MGTank.grenade_ready?                          # (el tanque de Raven, tanque.rb)
    e = events_in_front.find { |ev| label_of(name(ev)) && usable?(ev) && ev.trigger == 0 && !(ev.name =~ /Item|Vial/ && ev.character_name == "") &&   # (lo que se
                                    # usa andando, como la compuerta abierta, sin aviso)
                                    !(ev.name == "Puerta" && $PokemonGlobal.bridge == 0 && MGLevel.map? && MGLevel.upper?(ev)) &&   # (la de arriba, desde debajo de la
                                    #   pasarela no; la del suelo de un mapa con pasarelas, como la del vapor del alto horno, si)
                                    !(ev.name == "Barandilla" && !$bag.has?(:CLIMBROPE)) && ev.name != "Panel del ascensor" && !(ev.name == "Boton del ascensor" && MGElevator.inside?) &&   # (el panel, solo de cara: abajo)   # (sin la cuerda, no se puede saltar)
                                    !(ev.name == MGElevator::DOOR_NAME && MGElevator.cabin && (MGElevator.state > 0 || MGElevator.inside?)) &&   # (la del ascensor, ya
                                    #   abierta o abriendose, o vista desde dentro de la cabina, no)
                                    !(ev.name == "Caja" && chest_of(ev)&.direction == 8) }   # (esa caja ya abierta)
    return label_of(name(e)) if e
    return "Usar" if MGElevator.cabin && MGElevator.at_panel?           # (el panel de la cabina, de cara: ascensor.rb)
    h = here_event
    h && HERE_LABELS[h.name]
  end

  # Rejillas del suelo y huecos: se usan desde su casilla o, tumbado, con la cabeza ya encima (desde la de detras, mirandolos)
  def here_event
    spots = [[$game_player.x, $game_player.y]]
    spots << front if $game_player.respond_to?(:mg_crouching?) && $game_player.mg_crouching?
    $game_map.events.values.find { |ev| spots.include?([ev.x, ev.y]) && HERE_LABELS.key?(ev.name) && usable?(ev) }
  end

  def busy? = !$game_map || $game_temp.in_menu || $game_temp.message_window_showing || pbMapInterpreterRunning? ||
              $game_player.move_route_forcing || ($game_player.respond_to?(:mg_boxed?) && $game_player.mg_boxed?)

  # Sprite del aviso, centrado sobre la cabeza de Snake; el texto a media altura del boton
  def update
    text = busy? ? nil : label
    return hide if !text
    if !@spr
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 4800
      @spr = Sprite.new(@vp); @spr.bitmap = Bitmap.new(200, 44); pbSetSystemFont(@spr.bitmap)
    end
    if [text, MGKeys.pad?] != @text
      @text = [text, MGKeys.pad?]; b = @spr.bitmap; b.clear
      icon = MGKeys.icon("A"); b.blt(0, 2, icon, Rect.new(0, 0, icon.width, icon.height))   # (la tecla o el boton reales: teclas.rb)
      pbDrawTextPositions(b, [[text, icon.width + 6, 7, :left, Color.new(245, 245, 245), Color.new(30, 30, 36), :outline]])
      @w = icon.width + 6 + b.text_size(text).width
    end
    @spr.x = $game_player.screen_x - (@w / 2); @spr.y = $game_player.screen_y - 64 - 30
  end

  def hide
    return if !@spr
    @spr.bitmap.dispose; @spr.dispose; @vp.dispose; @spr = nil; @text = nil
  end

  # Estrangular: Snake se pone de pie si estaba tumbado; el guardia forcejea y cae inconsciente
  def strangle(g)
    $game_player.mg_set_crouch(false) if $game_player.mg_crouching? && !MGGuard.no_go?($game_player.x, $game_player.y)   # (en un hueco, tumbado)
    g.mg_knockout!(KO_TIME)
    MGLevel.stay(g)                                                    # (cae en el piso de Snake: puentes.rb)
    MGTags.take(g)                                                     # (su placa: tienda.rb)
  end

  # Entrar en un conducto (evento "Conducto"): tumbado, entra; con A de pie, se tumba y entra
  def duct_enter?
    return true if $game_player.mg_crouching?
    return false if !@pressed_a
    $game_player.mg_set_crouch(true); pbWait(0.3)
    true
  end
  def pressed_a=(v)
    @pressed_a = v
  end
end

class Game_Event
  def mg_ko? = (@mg_state == :ko)

  # Cae inconsciente: no ve, no se puede luchar con el ni tocarlo; sprite en el suelo
  def mg_knockout!(secs)
    if !@mg_saved_move_type
      @mg_saved_move_type = @move_type; @mg_saved_speed = @move_speed
    end
    if MGGuard.sleeping?(self)                                     # el dormido pasa a su pagina de "despierto"
      $game_self_switches[[@map_id, @id, "C"]] = true; $game_map.refresh
    end
    pbSEPlay("Battle damage weak")
    @mg_ko_saved = [@character_name, @trigger, @through, @direction_fix, @step_anime]
    @move_type = 0; @mg_state = :ko; @mg_seeing = false; @mg_ko_until = System.uptime + secs
    @character_name = mg_down_graphic; @trigger = 9; @through = true; @direction = 2; @direction_fix = true; @step_anime = true
  end

  # su dibujo de tirado: el de su pagina de vencido (guard de tools/dock_events.rb: genome_down o, los de la unidad de la isla Akun, unidad_down)
  def mg_down_graphic
    pg = @event.pages.find { |p| p.condition.self_switch_valid && p.condition.self_switch_ch == "A" && p.graphic.character_name != "" }
    pg ? pg.graphic.character_name : "genome_down"
  end

  def mg_ko_recover
    @character_name, @trigger, @through, @direction_fix, @step_anime = @mg_ko_saved
    @mg_state = :return                                            # vuelve a su sitio y retoma la ronda
    $scene.spriteset(map_id)&.addUserAnimation(MGGuard::QUESTION_ANIMATION_ID, x, y, true, 3)
  end

  alias __mg_ko_update update unless method_defined?(:__mg_ko_update) || private_method_defined?(:__mg_ko_update)
  def update
    __mg_ko_update
    mg_ko_recover if @mg_state == :ko && System.uptime >= @mg_ko_until
  end
end

class Game_Player
  alias __mg_action_update update unless method_defined?(:__mg_action_update) || private_method_defined?(:__mg_action_update)
  def update
    if Input.trigger?(Input::USE) && !MGAction.busy? && (g = MGAction.strangle_target)
      MGAction.strangle(g)                                        # antes que el A normal (que lanzaria el combate)
    elsif Input.trigger?(Input::USE) && !MGAction.busy? && !moving? && MGAction.crawl_mouth?
      mg_set_crouch(true); move_forward                            # (la grieta de delante: se tumba y entra)
      return __mg_action_update
    end
    __mg_action_update
  end

  alias __mg_action_there check_event_trigger_there unless method_defined?(:__mg_action_there) || private_method_defined?(:__mg_action_there)
  def check_event_trigger_there(triggers)
    MGAction.pressed_a = true
    fx, fy = MGAction.front
    return false if $game_map.events.values.any? { |e| e.x == fx && e.y == fy && MGAction.across_fence?(e) }   # (un objeto al otro lado de una valla)
    h = !$game_system.map_interpreter.running? && MGAction.here_event
    return (h.start; true) if h && [h.x, h.y] != [@x, @y]                     # (tumbado, la rejilla de delante)
    __mg_action_there(triggers)
  end

  # Tumbado y avanzando contra la boca de un conducto: se entra (sin pulsar A)
  alias __mg_action_touch check_event_trigger_touch unless method_defined?(:__mg_action_touch) || private_method_defined?(:__mg_action_touch)
  def check_event_trigger_touch(dir)
    MGAction.pressed_a = false
    if mg_crouching? && !$game_system.map_interpreter.running?
      fx = @x + (dir == 6 ? 1 : dir == 4 ? -1 : 0); fy = @y + (dir == 2 ? 1 : dir == 8 ? -1 : 0)
      duct = $game_map.events.values.find { |e| e.name == "Conducto" && e.x == fx && e.y == fy }
      return (duct.start; true) if duct
    end
    __mg_action_touch(dir)
  end
end

class Scene_Map
  alias __mg_action_update_spritesets updateSpritesets unless method_defined?(:__mg_action_update_spritesets) || private_method_defined?(:__mg_action_update_spritesets)
  def updateSpritesets(*args)
    __mg_action_update_spritesets(*args)
    MGAction.update
  end

  alias __mg_action_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_action_dispose_spritesets) || private_method_defined?(:__mg_action_dispose_spritesets)
  def disposeSpritesets(*args)
    MGAction.hide
    __mg_action_dispose_spritesets(*args)
  end
end

# Aviso de abajo de la pantalla (el boton y su texto, sin fondo), para lo que se hace con un boton en un momento dado: enviar al Pokemon
# por el suelo electrificado (electrico.rb), golpear al Ninja (ninja.rb)... MGHint.show(["boton_a", "Texto"]) o MGHint.show(nil) para quitarlo
module MGHint
  module_function

  def show(h)                                                           # (h: ["boton_a", "Texto"] o varios, [["boton_a", ...], ["boton_b", ...]])
    if !h || !h[1] then @spr.visible = false if @spr && !@spr.disposed?; return; end
    if !@spr || @spr.disposed?
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 5100   # (encima de la mira del duelo con Wolf, 5060; bajo el codec)
      @spr = Sprite.new(@vp); @spr.bitmap = Bitmap.new(Graphics.width, 44); pbSetSystemFont(@spr.bitmap); @spr.y = Graphics.height - 52; @shown = nil
    end
    @spr.visible = true
    return if h == @shown
    @shown = h; b = @spr.bitmap; b.clear
    items = h[0].is_a?(Array) ? h : [h]; gap = 24
    ws = items.map { |ic, t| RPG::Cache.picture(ic).width + 6 + b.text_size(t).width }
    x = (Graphics.width - ws.sum - (gap * (items.size - 1))) / 2
    items.each_with_index do |(ic, t), i|
      icon = RPG::Cache.picture(ic); b.blt(x, 2, icon, Rect.new(0, 0, icon.width, icon.height))
      pbDrawTextPositions(b, [[t, x + icon.width + 6, 7, :left, Color.new(245, 245, 245), Color.new(30, 30, 36), :outline]])
      x += ws[i] + gap
    end
  end
end
