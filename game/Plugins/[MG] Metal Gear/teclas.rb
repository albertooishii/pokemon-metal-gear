#===============================================================================
# Pokemon Metal Gear: los controles reales en los textos (el autor: se juega en el ordenador, no en una DS). En los textos van marcas que
# se cambian al mostrarse por la tecla de serie del teclado o, con un mando conectado, por su boton (las de serie del motor, mkxp-z:
# src/input/keybindings.cpp; las cambiadas con F1 no las da el motor, asi que no se leen):
#   [A]  [B]  [Select]  [menu]           -> el nombre solo: "C" / "A"
#   [el A]  [el B]  [el Select]  [el menu]  -> con su articulo: "la tecla C" / "el boton A"
#   [la cruceta]                          -> "las flechas" / "la cruceta"
# A: actuar y confirmar (USE); B: cancelar y agacharse (BACK); Select: usar el objeto equipado (SPECIAL, el menu de uso rapido); menu: el
# menu de pausa (ACTION). Pasan por aqui todos los dialogos (pbMessageDisplay: tambien el codec), las instrucciones de los minijuegos
# (MGIntro.instructions), las descripciones de los objetos y el aviso de accion de encima de Snake (accion.rb)
#===============================================================================
module MGKeys
  KEYS = { "A" => ["C", "A"], "B" => ["X", "B"], "Select" => ["D", "R3"], "menu" => ["Z", "X"] }   # [teclado, mando]
  module_function

  def pad? = (Input::Controller.connected? rescue false)
  def name(k) = KEYS[k][pad? ? 1 : 0]
  def with_article(k) = pad? ? "el botón #{name(k)}" : "la tecla #{name(k)}"

  # el icono del aviso de accion (accion.rb): con mando, el boton redondo de siempre (Pictures/boton_a); con teclado, una tecla con su
  # letra, del mismo tamano y colores: cuadrada con las esquinas redondeadas y su canto de abajo mas oscuro (el frente de la tecla)
  def icon(k = "A")
    return RPG::Cache.picture("boton_a") if pad?
    (@caps ||= {})[name(k)] ||= begin
      b = Bitmap.new(30, 30); dark = Color.new(58, 62, 70)
      b.fill_rect(3, 1, 24, 28, dark); b.fill_rect(1, 3, 28, 24, dark); b.fill_rect(2, 2, 26, 26, dark)
      b.fill_rect(4, 3, 22, 21, Color.new(214, 218, 224)); b.fill_rect(3, 4, 24, 19, Color.new(214, 218, 224))
      b.fill_rect(4, 3, 22, 2, Color.new(246, 248, 250))                                # (la luz de arriba)
      b.fill_rect(3, 23, 24, 4, Color.new(168, 174, 184)); b.fill_rect(4, 27, 22, 1, Color.new(168, 174, 184))   # (su frente)
      pbSetSystemFont(b); b.font.size = 22; b.font.color = dark             # (la fuente del sistema, mas pequena: a 27 no cabia en la tecla)
      b.draw_text(0, 1, 30, 26, name(k), 1)
      b
    end
  end

  def text(s)
    return s if !s.is_a?(String) || !s.include?("[")
    s.gsub(/\[(el |la )?(A|B|Select|menu|cruceta)\]/) do
      art, k = $1, $2
      next(pad? ? "la cruceta" : "las flechas") if k == "cruceta"
      art ? with_article(k) : name(k)
    end
  end
end

alias __mg_keys_pbMessageDisplay pbMessageDisplay unless Object.private_method_defined?(:__mg_keys_pbMessageDisplay) || Object.method_defined?(:__mg_keys_pbMessageDisplay)
def pbMessageDisplay(msgwindow, message, *args) = __mg_keys_pbMessageDisplay(msgwindow, MGKeys.text(message), *args)

module GameData
  class Item
    alias __mg_keys_description description unless method_defined?(:__mg_keys_description) || private_method_defined?(:__mg_keys_description)
    def description = MGKeys.text(__mg_keys_description)
  end
end
