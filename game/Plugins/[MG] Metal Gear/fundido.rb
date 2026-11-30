#===============================================================================
# Pokemon Metal Gear: al cambiar de escenario, fundido a negro y vuelta (en vez del fundido cruzado de RMXP, que
# dejaba ver un momento a Snake en el sitio del mapa anterior o de pie antes de bajar la escalerilla). Solo afecta a
# los traslados de evento con fundido; las puertas ya hacen su propio fundido con el tono de pantalla.
#===============================================================================
module MGFade
  OUT, IN = 0.22, 0.3                                                            # segundos
  module_function

  def sprite(white = false)                                                      # (white: a blanco, el de los recuerdos)
    if !@spr || @spr.disposed?
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 999_999
      @spr = Sprite.new(@vp); @spr.bitmap = Bitmap.new(Graphics.width, Graphics.height); @spr.opacity = 0; @white = nil
    end
    (@white = white; @spr.bitmap.fill_rect(@spr.bitmap.rect, white ? Color.new(255, 255, 255) : Color.new(0, 0, 0))) if @white != white
    @spr
  end

  def fade_out(white: false, secs: OUT, back: IN)                                # bloquea hasta quedar en negro (o en blanco: un recuerdo,
    t0 = System.uptime                                                           #   que tapa tambien el cambio de mapa)
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      sprite(white)
      @spr.opacity = 255 * k
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    @pending = true; @back = back                                               # (back: lo que tarda en volver)
  end

  def update                                                                     # vuelta de negro, ya en el mapa nuevo
    return if !@spr || @spr.disposed? || (!@pending && !@t_in)
    if @pending
      return if $game_temp.player_transferring
      @pending = false; @t_in = System.uptime
    end
    k = [(System.uptime - @t_in) / (@back || IN), 1].min
    @spr.opacity = 255 * (1 - k)
    @t_in = nil if k >= 1
  end
end

class Interpreter
  alias __mg_fade_command_201 command_201 unless method_defined?(:__mg_fade_command_201)
  def command_201
    if @parameters[5] == 0 && !$game_temp.in_battle && !$game_temp.player_transferring &&
       !$game_temp.message_window_showing && !$game_temp.transition_processing
      MGFade.fade_out
      fade = @parameters[5]; @parameters[5] = 1                                  # el traslado, ya sin el fundido de RMXP
      begin
        return __mg_fade_command_201
      ensure
        @parameters[5] = fade
      end
    end
    __mg_fade_command_201
  end
end

class Scene_Map
  alias __mg_fade_update_spritesets updateSpritesets unless method_defined?(:__mg_fade_update_spritesets) || private_method_defined?(:__mg_fade_update_spritesets)
  def updateSpritesets(*args)
    __mg_fade_update_spritesets(*args)
    MGFade.update
  end
end
