#===============================================================================
# Pokemon Metal Gear: colores de texto de las pantallas con estilo codec
# (los graficos se generan con tools/codec_ui.py).
#===============================================================================
module MGUI
  GREEN  = Color.new(170, 255, 190)
  SHADOW = Color.new(18, 60, 34)
  def self.recolor(klass, consts)
    consts.each do |c|
      next if !klass.const_defined?(c)
      col = c.to_s.include?("SHADOW") ? SHADOW : GREEN
      klass.send(:remove_const, c); klass.const_set(c, col)
    end
  end
end

MGUI.recolor(PokemonBag_Scene, [:ITEMLISTBASECOLOR, :ITEMLISTSHADOWCOLOR, :POCKETNAMEBASECOLOR, :POCKETNAMESHADOWCOLOR,
                                :ITEMTEXTBASECOLOR, :ITEMTEXTSHADOWCOLOR])

# Marcos de texto estilo MGS: un unico marco de dialogo y de menu, sin opcion de cambiarlos
class PokemonSystem
  def textskin = 0
  def frame = 0
end
MenuHandlers.remove(:options_menu, :speech_frame)
MenuHandlers.remove(:options_menu, :menu_frame)

# Fuente de DS (Power Clear): dibuja las letras 8 px mas arriba que Power Green, para la que estan pensadas todas
# las posiciones de Essentials; en la primera linea se cortaban "¿", "?" y las tildes. Se baja al dibujar.
# La letra pequena de los susurros (<fs=21> en un mensaje: whisper de tools/evlib.rb) se centra en la linea; se baja un
# poco mas para que apoye en la misma linea que el texto normal (solo por debajo de 24: los rotulos de la intro no cambian).
class Bitmap
  CLEAR_FONT_SHIFT = 8
  alias __mg_clear_draw_text draw_text unless method_defined?(:__mg_clear_draw_text) || private_method_defined?(:__mg_clear_draw_text)
  def draw_text(*args)
    return __mg_clear_draw_text(*args) if !self.font.name.to_s.include?("Power Clear")
    dy = CLEAR_FONT_SHIFT + (self.font.size < 24 ? (MessageConfig::FONT_SIZE - self.font.size) * 2 / 3 : 0)
    if args[0].is_a?(Rect)
      r = args[0]
      return __mg_clear_draw_text(Rect.new(r.x, r.y + dy, r.width, r.height), *args[1..])
    end
    x, y, w, h, *rest = args
    __mg_clear_draw_text(x, y + dy, w, h, *rest)
  end
end
