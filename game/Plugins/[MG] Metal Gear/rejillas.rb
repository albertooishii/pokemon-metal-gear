#===============================================================================
# Pokemon Metal Gear: vistas a traves de las rejillas de los conductos (MGS1). Se abre una vista de lo que hay al otro
# lado (Pictures/grate_*.png, tools/grate_views.py) con los barrotes delante, y los guardias se mueven mientras salen
# los dialogos. Desde un evento:
#   MGGrate.open(:hangar_talk) { MGGrate.talk }; MGGrate.settle  ... mensajes ...  MGGrate.leave; MGGrate.close   (la conversacion)
#   MGGrate.peek(:hangar_up)                                                          (asomarse: se cierra con un boton)
#   MGGrate.open(:b1_wc) { MGGrate.place(x, y, dir) }  ... mensajes ...  MGGrate.leave(x); MGGrate.close   (un soldado solo)
#===============================================================================
module MGGrate
  CHARSET = "trainer_GENOMESOLDIER_interior"
  # rondas de los guardias en cada vista: puntos [x, y (pies), espera en veinteavos de segundo] (por casillas libres)
  PATROLS = {
    hangar_up:  [[112, 40, 40], [112, 320, 30], [560, 320, 60], [112, 320, 30]],   # Kilo por las pasarelas oeste y sur (2F; vista desde la casilla 0,13)
    hangar_low: [[176, 192, 40], [368, 192, 90], [176, 192, 90]]                 # Lima por abajo (fila 20), hasta donde se cruza con Mike
  }
  SPEED = 64.0                                                                    # px por segundo: a paso de ronda (0,5 s por casilla, como en el mapa)
  ANIM = { meryl_situp: 4, meryl_push: 4, meryl_egg: 4 }                          # vistas animadas: Pictures/grate_<vista>_<n> (tools/meryl_cell_views.py)
  ANIM_TIMES = [0.35, 0.2, 0.45, 0.2]                                             # segundos de cada fotograma (arriba, medio, abajo, medio)
  MERYL = [:meryl_situp, :meryl_push, :meryl_egg]                                 # una por visita; se queda en la ultima (MGS1)
  module_function

  def active? = !@vp.nil?

  def open(view)
    close
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 9000
    @bg = Sprite.new(@vp)
    @anim = ANIM[view] && (0...ANIM[view]).map { |k| RPG::Cache.picture("grate_#{view}_#{k}") }
    @anim_k = 0; @anim_t = System.uptime
    @bg.bitmap = @anim ? @anim[0] : RPG::Cache.picture("grate_#{view}")
    @bars = Sprite.new(@vp); @bars.bitmap = RPG::Cache.picture("grate_bars"); @bars.z = 50
    @actors = []; @last = nil; @clock = 0; @bars_off = false
    @actors << actor(*PATROLS[view][0][0, 2], 2, PATROLS[view]) if PATROLS[view] && !$game_switches[264]   # (en el posjuego, la base vacia)
    yield if block_given?                                                         # (los de la escena, ya puestos: aparecen con la vista)
    fade(0, 255)
  end

  def actor(x, y, dir, path = nil, charset = CHARSET)
    s = Sprite.new(@vp); s.bitmap = RPG::Cache.character(charset, 0); s.z = 10
    fw, fh = s.bitmap.width / 4, s.bitmap.height / 4
    s.ox = fw / 2; s.oy = fh
    a = { spr: s, x: x.to_f, y: y.to_f, dir: dir, frame: 0, fw: fw, fh: fh, path: path, idx: 1, wait: 0, talk: false }
    a
  end

  # la conversacion: Lima (por la izquierda) y Mike (por la derecha) se juntan entre los tanques, en (13,20) y (15,20) del
  # Hangar, como en sus rondas (vista desde la casilla 6,12); settle espera a que lleguen y se queden cara a cara
  def talk
    [[48, 240], [560, 304]].each do |x0, x1|
      @actors << actor(x0, 288, x1 > x0 ? 6 : 4, [[x0, 288, 0], [x1, 288, 99_999]]).merge(talk: true, face: x1 > x0 ? 6 : 4)
    end
  end
  def settle
    talkers = @actors.select { |a| a[:talk] }
    loop do
      Graphics.update; Input.update; pbUpdateSceneMap
      break if talkers.all? { |a| a[:idx] == 0 }                                  # (llegado al final del camino)
    end
    talkers.each { |a| a[:path] = nil; a[:wait] = 0; a[:dir] = a[:face] }   # (el primero en llegar ya miraba a los lados)
  end

  # un soldado suelto en la vista (x, y de los pies), p. ej. el del lavabo del B1
  # sit: px de abajo que no se ven (sentado: el vater le tapa las piernas)
  def place(x, y, dir = 2, charset = CHARSET, sit: 0) = (@actors << actor(x, y, dir, nil, charset).merge(cut: sit))

  # Snake quita la rejilla: los barrotes desaparecen (se ve la sala sin ellos)
  def remove_bars
    pbSEPlay("Door exit")
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / 0.4, 1].min; @bars.opacity = 255 * (1 - k); @bars_off = true
      update; Graphics.update; Input.update
      break if k >= 1
    end
  end

  # el ultimo soldado se da la vuelta y se va (por la derecha, o hasta la x que se diga)
  def leave(to_x = Graphics.width + 40)
    a = @actors.last or return
    a[:talk] = false; a[:path] = [[a[:x], a[:y], 0], [to_x, a[:y], 99_999]]; a[:idx] = 1   # y ya no vuelve
    t = System.uptime
    while System.uptime - t < 2.0
      Graphics.update; Input.update; pbUpdateSceneMap
    end
  end

  # el ultimo personaje de la vista se pone en pie (su charset normal) y anda por el camino [[x, y], ...] (pies)
  def walk(path, charset = CHARSET)
    a = @actors.reject { |c| c[:door] }.last or return
    a[:spr].bitmap = RPG::Cache.character(charset, 0); a[:cut] = 0; a[:talk] = false; a[:wait] = 0   # (la parada del camino anterior, fuera)
    a[:path] = [[a[:x], a[:y], 0]] + path.map { |x, y| [x, y, 0] } + [[path[-1][0], path[-1][1], 99_999]]; a[:idx] = 1
    loop do
      Graphics.update; Input.update; pbUpdateSceneMap
      break if a[:x] == path[-1][0] && a[:y] == path[-1][1]
    end
  end

  # una puerta de hoja en la vista (x, y de su pie), cerrada; open_door la abre como en el mapa (OPEN_LEAF: la hoja se
  # mete en el muro)
  def door(x, y, charset = "door_b1") = (@actors << actor(x, y, 2, nil, charset).merge(door: true)).last[:spr].z = 9
  def open_door
    d = @actors.find { |a| a[:door] } or return
    pbSEPlay("Door enter")
    [4, 6, 8].each do |dir|
      d[:dir] = dir; t = System.uptime
      (Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t < 0.05
    end
  end

  def update                                                                      # por tiempo real (no por fotogramas: va igual a 60 o a 144 Hz)
    return if !active?
    now = System.uptime; dt = [now - (@last || now), 0.1].min; @last = now; @clock = (@clock || 0) + dt
    if @anim && now - @anim_t >= ANIM_TIMES[@anim_k % ANIM_TIMES.length]
      @anim_k = (@anim_k + 1) % @anim.length; @anim_t = now; @bg.bitmap = @anim[@anim_k]
    end
    @actors.each do |a|
      moving = false
      if a[:path] && a[:wait] <= 0
        tx, ty, w = a[:path][a[:idx]]
        dx, dy = tx - a[:x], ty - a[:y]; step = SPEED * dt
        if dx.abs + dy.abs <= step
          a[:x], a[:y] = tx, ty; a[:wait] = w / 20.0; a[:idx] = (a[:idx] + 1) % a[:path].length
        else
          a[:dir] = dx.abs > dy.abs ? (dx > 0 ? 6 : 4) : (dy > 0 ? 2 : 8)
          if dx.abs > dy.abs then a[:x] += dx.clamp(-step, step) else a[:y] += dy.clamp(-step, step) end
          moving = true
        end
      elsif a[:wait] > 0
        a[:wait] -= dt
        a[:dir] = [4, 6, 2][(a[:wait] / 1.5).floor % 3] if a[:wait] > 0 && a[:path] && a[:dir] != 8   # mira a los lados en las paradas
      end
      a[:frame] = moving ? (@clock * 6).floor % 4 : (a[:talk] ? [0, 0, 2, 0][(@clock * 3).floor % 4] : 0)
      row = { 2 => 0, 4 => 1, 6 => 2, 8 => 3 }[a[:dir]]
      a[:spr].src_rect.set(a[:frame] * a[:fw], row * a[:fh], a[:fw], a[:fh] - a[:cut].to_i)
      a[:spr].oy = a[:fh] - a[:cut].to_i
      a[:spr].x = a[:x].round; a[:spr].y = a[:y].round
    end
  end

  # asomarse: la vista queda abierta hasta que se pulsa un boton
  def peek(view, &blk)
    open(view, &blk)
    loop do
      Graphics.update; Input.update; pbUpdateSceneMap
      break if Input.trigger?(Input::USE) || Input.trigger?(Input::BACK)
    end
    close
  end

  # La celda de la mujer: cada vez que vuelves a entrar al conducto despues de mirar, esta haciendo otra cosa
  def peek_meryl
    g = $PokemonGlobal
    peek(MERYL[(g.mg_meryl_stage || 0).clamp(0, MERYL.length - 1)])
    g.mg_meryl_seen = true
  end

  def fade(from, to, secs = 0.35)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      [@bg, (@bars_off ? nil : @bars), *@actors.map { |a| a[:spr] }].compact.each { |s| s.opacity = from + (to - from) * k }
      update
      Graphics.update; Input.update
      break if k >= 1
    end
  end

  def close
    return if !active?
    fade(255, 0)
    @actors.each { |a| a[:spr].dispose }; @bg.dispose; @bars.dispose; @vp.dispose
    @vp = nil; @actors = []; @anim = nil
  end
end

class Scene_Map
  alias __mg_grate_update_spritesets updateSpritesets unless method_defined?(:__mg_grate_update_spritesets) || private_method_defined?(:__mg_grate_update_spritesets)
  def updateSpritesets(*args)
    __mg_grate_update_spritesets(*args)
    MGGrate.update
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_meryl_stage, :mg_meryl_seen
end

# Al volver a entrar al conducto del B1 (mapa 87) despues de haber mirado su celda, pasa al siguiente ejercicio
EventHandlers.add(:on_enter_map, :mg_meryl_stage, proc { |old_map_id|
  g = $PokemonGlobal
  next if $game_map.map_id != 87 || old_map_id == 87 || !g.mg_meryl_seen
  g.mg_meryl_stage = [(g.mg_meryl_stage || 0) + 1, MGGrate::MERYL.length - 1].min
  g.mg_meryl_seen = false
})
