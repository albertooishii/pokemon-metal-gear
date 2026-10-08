#===============================================================================
# Pokemon Metal Gear: pausa "de emulador" con la tecla P. Congela el juego entero (mapa,
# combate o escena) hasta volver a pulsar P. La musica se silencia mientras dura (los MIDI no admiten rebobinar).
#===============================================================================
module MGFreeze
  KEY = :P
  module_function

  def check
    return if @busy || !Input.respond_to?(:triggerex?) || !Input.triggerex?(KEY)
    @busy = true
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 999_999
    s = Sprite.new(vp); s.bitmap = Bitmap.new(w, h); s.bitmap.fill_rect(0, 0, w, h, Color.new(0, 0, 0, 140))
    pbSetSystemFont(s.bitmap)
    pbDrawTextPositions(s.bitmap, [[_INTL("PAUSA"), w / 2, (h / 2) - 16, :center, Color.new(235, 240, 245), Color.new(0, 0, 0)]])
    vol = (Audio.bgm_volume rescue 100)                               # los MIDI no se pueden rebobinar: se silencian
    Audio.bgm_set_volume(0) rescue nil
    loop do
      Graphics.__mg_freeze_update; Input.update
      break if Input.triggerex?(KEY)
    end
    Audio.bgm_set_volume(vol) rescue nil
    s.bitmap.dispose; s.dispose; vp.dispose
    Input.update
  ensure
    @busy = false
  end
end

module Graphics
  class << self
    alias __mg_freeze_update update unless method_defined?(:__mg_freeze_update) || private_method_defined?(:__mg_freeze_update)
    def update(*args)
      __mg_freeze_update(*args)
      MGFreeze.check
    end
  end
end
