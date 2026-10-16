#===============================================================================
# Pokemon Metal Gear: al recibir un objeto clave (tarjetas, llave PAL, megaaro...), como en Blanco/Negro 2: el objeto ampliado en el centro
# de la pantalla sobre un halo (el del kit Essentials-BW, keyitembg, en el verde apagado del codec: Pictures/keyitem_halo) mientras sale el
# mensaje, con la melodia de objeto clave de BW2 (ME/Key item get).
#===============================================================================
module MGKeyItem
  ZOOM = 2                                                             # (los iconos ya van a x2: 96 px, dentro del halo)
  module_function

  def key?(item) = (GameData::Item.try_get(item)&.is_key_item? rescue false)

  def show(item)
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 99_000
    @halo = Sprite.new(@vp); @halo.bitmap = RPG::Cache.picture("keyitem_halo")
    @icon = Sprite.new(@vp); @icon.bitmap = RPG::Cache.load_bitmap("", GameData::Item.icon_filename(item)); @icon.zoom_x = @icon.zoom_y = ZOOM
    cy = (Graphics.height / 2) - 50
    @halo.ox = @halo.bitmap.width / 2; @halo.oy = @halo.bitmap.height / 2; @halo.x = Graphics.width / 2; @halo.y = cy
    @icon.ox = @icon.bitmap.width / 2; @icon.oy = @icon.bitmap.height / 2; @icon.x = Graphics.width / 2; @icon.y = cy
    fade(0, 255)
  end

  def fade(from, to)
    6.times { |k| o = from + ((to - from) * (k + 1) / 6); @halo.opacity = @icon.opacity = o; Graphics.update; pbUpdateSceneMap }
  end

  def hide
    return if !@vp
    fade(255, 0)
    @halo.dispose; @icon.dispose; @vp.dispose; @vp = nil
  end

  def around(item)
    return yield if !key?(item) || @vp
    show(item)
    begin
      yield
    ensure
      hide
    end
  end
end

alias __mg_keyitem_pbReceiveItem pbReceiveItem unless defined?(__mg_keyitem_pbReceiveItem)
def pbReceiveItem(item, quantity = 1) = MGKeyItem.around(item) { __mg_keyitem_pbReceiveItem(item, quantity) }

alias __mg_keyitem_pbItemBall pbItemBall unless defined?(__mg_keyitem_pbItemBall)
def pbItemBall(item, quantity = 1) = MGKeyItem.around(item) { __mg_keyitem_pbItemBall(item, quantity) }
