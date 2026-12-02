#===============================================================================
# Pokemon Metal Gear: golpear la pared (MGS1). De pie y mirando a una pared, sin nada que hacer con A delante (ni aviso de A: MGAction),
# con A suena "tun tun": los guardias cercanos lo oyen y van a mirar (MGGuard.noise, como un charco). Quien lo oye y tiene algo que
# decir lleva "Golpes(n)" en su nombre (Johnny, en la celda: "¡Cállate de una vez!"): si esta a n casillas como mucho de la pared
# golpeada, se pone en marcha su pagina; con "Golpes(n,s)", como mucho una vez cada s segundos.
# Y las frases sueltas que no paran el juego (Johnny estornudando de ronda, como los guardias de MGS1): el texto, un momento sobre su
# cabeza: MGPop.say(personaje, texto, hop: true) (tambien desde su ruta, con un comando de script).
#===============================================================================
module MGKnock
  RANGE = 6                                                            # casillas a las que se oye (como un charco)
  GAP = 0.2                                                            # (entre los dos golpes)
  module_function

  # (solo si A no hace otra cosa (el autor): ni un evento delante, ni su aviso, ni el agua (su mensaje, surf.rb), ni un minijuego de jefe
  # (A es su accion: MGBossLock), ni lo enterrado del campo de minas bajo los pies (MGMines)
  def can?
    p = $game_player; fx, fy = MGAction.front
    !MGAction.busy? && MGAction.label.nil? && !p.mg_crouching? && $game_map.valid?(fx, fy) && !$game_map.terrain_tag(fx, fy).can_surf &&
      !p.passable?(p.x, p.y, p.direction) && MGAction.events_in_front.empty? && $game_map.events.each_value.none?(&:starting) &&
      !MGBossLock.on? && !MGMines.at(p.x, p.y, MGMines.buried)
  end

  def knock
    pbSEPlay("Anim/Knock"); @second = System.uptime + GAP
    fx, fy = MGAction.front
    MGGuard.noise(fx, fy, RANGE)
    $game_map.events.each_value do |e|
      e.name =~ /Golpes\((\d+)(?:,\s*(\d+))?\)/ or next
      n, every = $1.to_i, $2.to_i
      next if e.character_name.empty? || (e.x - fx).abs + (e.y - fy).abs > n
      k = [$game_map.map_id, e.id]; next if (@last ||= {})[k] && System.uptime - @last[k] < every
      @last[k] = System.uptime
      e.start
    end
  end

  def update = (@second && System.uptime >= @second) && (pbSEPlay("Anim/Knock"); @second = nil)
end

module MGPop
  SECS, RISE = 1.4, 6                                                  # (lo que dura; y lo que sube mientras)
  module_function

  # secs: otro tiempo en pantalla; size: letra mas pequena (lo que alguien piensa o recuerda: 21, como whisper)
  def say(ch, text, hop: false, secs: SECS, size: nil)
    ch.jump(0, 0) if hop && !ch.jumping?
    (@pops ||= []) << [ch, MGKeys.text(text), System.uptime, nil, secs, size]   # (con el nombre en clave y los controles: teclas.rb)
  end

  def update
    return if !@pops
    @pops.reject! do |pop|
      ch, text, t0, spr, secs, size = pop
      k = (System.uptime - t0) / secs
      if !spr
        @vp ||= Viewport.new(0, 0, Graphics.width, Graphics.height).tap { |v| v.z = 5050 }   # (sobre el mapa, bajo los avisos y los textos)
        font = ->(b) { pbSetSystemFont(b); b.font.size = size if size }
        font.(m = Bitmap.new(1, 1)); w = [160, m.text_size(text).width + 8].max; lh = size ? size + 2 : 32; m.dispose   # (lo que ocupe la frase)
        spr = pop[3] = Sprite.new(@vp); spr.bitmap = Bitmap.new(w, lh); font.(spr.bitmap)
        pbDrawTextPositions(spr.bitmap, [[text, w / 2, 2, :center, Color.new(245, 245, 245), Color.new(30, 30, 36), :outline]])
        spr.ox = w / 2; spr.oy = lh
      end
      spr.x = ch.screen_x; spr.y = ch.screen_y - 60 - (RISE * k).round
      spr.opacity = 255 * [(1 - k) * 4, 1].min                          # (se va en el ultimo cuarto)
      next false if k < 1
      spr.bitmap.dispose; spr.dispose; true
    end
  end

  def clear = (@pops&.each { |*, s| s&.bitmap&.dispose; s&.dispose }; @pops = nil)
end

class Game_Player
  alias __mg_knock_there check_event_trigger_there unless method_defined?(:__mg_knock_there) || private_method_defined?(:__mg_knock_there)
  def check_event_trigger_there(triggers)
    knock = triggers.include?(0) && Input.trigger?(Input::USE) && MGKnock.can?   # (solo con A: tambien se llama al girarse)
    r = __mg_knock_there(triggers)
    MGKnock.knock if knock && !r
    r
  end
end

class Scene_Map
  alias __mg_knock_update_spritesets updateSpritesets unless method_defined?(:__mg_knock_update_spritesets) || private_method_defined?(:__mg_knock_update_spritesets)
  def updateSpritesets(*args)
    __mg_knock_update_spritesets(*args)
    MGKnock.update; MGPop.update
  end

  alias __mg_knock_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_knock_dispose_spritesets) || private_method_defined?(:__mg_knock_dispose_spritesets)
  def disposeSpritesets(*args)
    MGPop.clear
    __mg_knock_dispose_spritesets(*args)
  end
end
