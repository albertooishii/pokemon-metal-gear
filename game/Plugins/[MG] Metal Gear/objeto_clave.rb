#===============================================================================
# Pokemon Metal Gear: al recibir un objeto clave (tarjetas, llave PAL, megaaro...), la animacion de Blanco/Negro 2 del kit Essentials-BW
# ("BW Get Key Item" de KleinStudio, referencias/essentials_bw/scripts_txt/196_BW_GetKeyItem.rb), adaptada: destello blanco, el objeto entra
# girando y creciendo sobre el halo (keyitembg, en el verde apagado del codec: Pictures/keyitem_halo) con la melodia de objeto clave de BW2,
# se asienta y se balancea; se queda ahi mientras sale el mensaje de siempre (que espera al boton A, sin cerrarse solo) y despues se va
# encogiendo.
#===============================================================================
module MGKeyItem
  ZOOM = 2.0                                                           # (tamano final del icono)
  module_function

  def key?(item) = (GameData::Item.try_get(item)&.is_key_item? rescue false)
  def frame = (Graphics.update; pbUpdateSceneMap)

  def play_in(item, icon: nil, zoom: ZOOM)                             # (icon: otro dibujo en vez del del objeto)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_999
    white = Sprite.new(vp); white.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    white.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.white); white.opacity = 0
    bg = Sprite.new(vp); bg.bitmap = RPG::Cache.picture("keyitem_halo")
    it = Sprite.new(vp); it.bitmap = RPG::Cache.load_bitmap("", icon || GameData::Item.icon_filename(item))
    [bg, it].each do |s|
      s.ox = s.bitmap.width / 2; s.oy = s.bitmap.height / 2; s.x = Graphics.width / 2; s.y = Graphics.height / 2
      s.zoom_x = s.zoom_y = 0; s.opacity = 0
    end
    it.angle = 180
    10.times { white.opacity += 25.5; frame }                          # destello
    10.times { white.opacity -= 25.5; frame }
    18.times do |k|                                                    # entra girando y creciendo (se pasa un poco)
      it.angle = [it.angle - 7.5, 0].max
      pbMEPlay("Key item get") if k == 6
      bg.zoom_x = bg.zoom_y = [bg.zoom_x + 0.05, 1.75].min
      it.zoom_x = it.zoom_y = it.zoom_x + (0.085 * zoom)
      bg.opacity += 14.16; it.opacity += 14.16
      frame
    end
    12.times do                                                        # y se asienta
      it.angle = [it.angle - 7.5, 0].max
      bg.zoom_x = bg.zoom_y = [bg.zoom_x - 0.05, 1].max
      it.zoom_x = it.zoom_y = [it.zoom_x - (0.085 * zoom), zoom].max
      frame
    end
    it.angle = 0; it.zoom_x = it.zoom_y = zoom; bg.zoom_x = bg.zoom_y = 1
    2.times { [2, -2, -2, 2].each { |d| 3.times { it.angle += d; frame } } }   # se balancea
    6.times { frame }
    [vp, white, bg, it]
  end

  def play_out((vp, white, bg, it))
    18.times do                                                        # y se va
      bg.zoom_y -= 0.075; bg.zoom_x += 0.05; bg.opacity -= 14.16
      it.zoom_x = it.zoom_y = [it.zoom_x - (0.085 * ZOOM), 0].max; it.opacity -= 14.16
      frame
    end
    white.bitmap.dispose; [white, bg, it].each(&:dispose); vp.dispose
  end

  # la animacion con un dibujo que no es un objeto (icon: su archivo; zoom: su tamano), con el mensaje dentro: las cosas de Snake, su
  # mochila, al abrir su maletin (tools/tortura_events.rb)
  def show(icon, zoom = ZOOM, &block) = around(nil, icon: icon, zoom: zoom, &block)

  def around(item, icon: nil, zoom: ZOOM)
    return yield if (!icon && !key?(item)) || @busy
    @busy = true
    shown = play_in(item, icon: icon, zoom: zoom)
    @quiet = true                                                      # (la melodia ya ha sonado: el mensaje, sin repetirla ni cerrarse solo)
    ret = yield
    @quiet = false
    play_out(shown)
    ret
  ensure
    @busy = @quiet = false if @busy
  end

  def quiet? = @quiet
end

alias __mg_keyitem_pbMEPlay pbMEPlay unless defined?(__mg_keyitem_pbMEPlay)
def pbMEPlay(param, *args)
  return if MGKeyItem.quiet? && (param.is_a?(String) ? param : param&.name).to_s == "Key item get"
  __mg_keyitem_pbMEPlay(param, *args)
end

alias __mg_keyitem_pbMessage pbMessage unless defined?(__mg_keyitem_pbMessage)
def pbMessage(message, *args, **kwargs, &block)
  message = message.gsub(/\\wtnp\[\d+\]/, "") if MGKeyItem.quiet? && message.is_a?(String)   # (con el objeto en pantalla: hasta pulsar A)
  message = MGArticle.fix(message)                                            # (un/una/unos/unas, segun el objeto: objetos.rb)
  __mg_keyitem_pbMessage(message, *args, **kwargs, &block)
end

alias __mg_keyitem_pbReceiveItem pbReceiveItem unless defined?(__mg_keyitem_pbReceiveItem)
def pbReceiveItem(item, quantity = 1) = MGKeyItem.around(item) { __mg_keyitem_pbReceiveItem(item, quantity) }

alias __mg_keyitem_pbItemBall pbItemBall unless defined?(__mg_keyitem_pbItemBall)
def pbItemBall(item, quantity = 1) = MGKeyItem.around(item) { __mg_keyitem_pbItemBall(item, quantity) }
