#===============================================================================
# Pokemon Metal Gear: los controles reales en los textos (el autor: se juega en el ordenador, no en una DS). En los textos van marcas que
# se cambian al mostrarse por la tecla de serie del teclado o, con un mando conectado, por su boton (las de serie del motor, mkxp-z:
# src/input/keybindings.cpp; las cambiadas con F1 no las da el motor, asi que no se leen):
#   [A]  [B]  [Select]  [menu]           -> el nombre solo: "C" / "A"
#   [el A]  [el B]  [el Select]  [el menu]  -> con su articulo: "la tecla C" / "el boton A"
#   [la cruceta]                          -> "las flechas" / "la cruceta"
# Con mando, el Select va en el Y (el autor; de serie es R3, pulsar el stick derecho, y sigue valiendo): el Y deja de pasar pagina arriba
# en las listas (JUMPUP), que era todo lo que hacia (el Input de abajo).
# A: actuar y confirmar (USE); B: cancelar y agacharse (BACK); Select: usar el objeto equipado (SPECIAL, el menu de uso rapido); menu: el
# menu de pausa (ACTION). Pasan por aqui todos los dialogos (pbMessageDisplay: tambien el codec), las instrucciones de los minijuegos
# (MGIntro.instructions), las descripciones de los objetos, las frases sueltas (MGPop.say), los mensajes del combate y el aviso de accion de
# encima de Snake (accion.rb). Por ahi pasa tambien el nombre en clave que eligio el jugador en vez de "Snake" (mg_player_name, codec.rb)
#===============================================================================
module MGKeys
  KEYS = { "A" => ["C", "A"], "B" => ["X", "B"], "Select" => ["D", "Y"], "menu" => ["Z", "X"] }   # [teclado, mando]
  module_function

  # en el movil (JoiPlay, su Ruby es de Android) los botones tactiles son los de un mando: A, B, X e Y (game/gamepad.json, la disposicion que
  # lee JoiPlay de la carpeta del juego). JoiPlay rotula cada boton con la tecla que manda (no lee su "label"), asi que mandan las teclas
  # A, B, X e Y del teclado, y aqui se leen como los botones del mando (el Input de abajo); lo que esas teclas hacen de serie (la X cancela,
  # la A pasa pagina arriba), fuera
  def joiplay? = RUBY_PLATFORM.include?("android")
  def web? = RUBY_PLATFORM.include?("wasm")          # mkxp-z en el navegador (RetroArch web)
  TOUCH = { Input::USE => :A, Input::BACK => :B, Input::ACTION => :X, Input::SPECIAL => :Y }
  TOUCH_OFF = { Input::BACK => :X, Input::JUMPUP => :A }
  # (en el navegador el teclado llega como un mando, con las mismas teclas que en el ordenador: C, X, Z, D... (tools/web, XP_CONTROLS), y el
  # motor da por pulsados todos los botones del mando a la vez al pulsar C: ahi no se mira el mando, ni para los textos ni para el Y)
  # (en el movil, la pagina pone los botones de un mando en la pantalla (A, B, X e Y) y deja el archivo "tactil" en su carpeta: tools/web)
  def web_touch?
    return false if !web?
    @web_touch ||= begin
      dd = (System.data_directory rescue nil)
      hit = ENV["MG_TOUCH"] == "1" ||
            File.exist?("/nostalgist/persistent/tactil") ||
            File.exist?("/nostalgist/persistent/saves/mkxp-z/tactil") ||
            (dd && File.exist?("#{dd}/tactil"))
      puts "[MGKeys] web?=#{web?} touch=#{!!hit} data_dir=#{dd.inspect} env=#{ENV['MG_TOUCH'].inspect}"
      [!!hit]
    end
    @web_touch[0]
  end
  def pad? = joiplay? || web_touch? || (!web? && (Input::Controller.connected? rescue false))
  def name(k) = KEYS[k][pad? ? 1 : 0]
  def with_article(k) = pad? ? "el botón #{name(k)}" : "la tecla #{name(k)}"
  def label(k) = pad? ? "Botón #{name(k)}" : "Tecla #{name(k)}"

  # un boton del combate con la tecla del motor escrita en el grafico (DBK: "ACTION" en el de Megaevolucion, "SPECIAL" en el de cambiar de
  # sitio): se tapa con las filas de una columna limpia del propio boton (su degradado va por filas: casa) y se escribe la de verdad, en
  # blanco con contorno como estaba, centrada en cada fotograma (de frame_h de alto); el bloque dibuja lo que vaya al lado (una vez, al crearlo)
  def button(src, k, x0, x1, ref, frame_h, at: (x0 + x1) / 2)   # (at: el centro de la tecla)
    (@buttons ||= {})[[src.object_id, label(k)]] ||= begin
      b = Bitmap.new(src.width, src.height); b.blt(0, 0, src, src.rect)
      pbSetSystemFont(b)
      (b.height / frame_h).times do |f|
        (16..37).each { |y| b.fill_rect(x0, f * frame_h + y, x1 - x0, 1, b.get_pixel(ref, f * frame_h + y)) }   # (el canto de arriba, intacto)
        pbDrawTextPositions(b, [[label(k), at, f * frame_h + 16, :center, Color.new(248, 248, 248), Color.new(48, 48, 48), :outline]])
      end
      yield b if block_given?
      b
    end
  end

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

  # el de pasar al centro (DBK: "SHIFT", que parece la tecla de mayusculas): "MOVER", en naranja como estaba, y la tecla a su derecha
  def shift_tag(b)
    pbDrawTextPositions(b, [["MOVER", 18, 16, :left, Color.new(248, 184, 48), Color.new(48, 48, 48), :outline]])
  end

  def text(s)
    return s if !s.is_a?(String)
    s = mg_player_name(s)
    return s if !s.include?("[")
    s.gsub(/\[(el |la )?(A|B|Select|menu|cruceta)\]/) do
      art, k = $1, $2
      next(pad? ? "la cruceta" : "las flechas") if k == "cruceta"
      art ? with_article(k) : name(k)
    end
  end
end

# el Y del mando, usar el objeto equipado (Input::SPECIAL) en vez de pasar pagina arriba (Input::JUMPUP): mkxp-z lo da como JUMPUP y no deja
# cambiar los botones de serie desde Ruby, asi que se cambia al preguntar por ellos (y lo mismo con los botones del movil, MGKeys::TOUCH)
module Input
  class << self
    { trigger?: :triggerex?, repeat?: :repeatex?, press?: :pressex?, release?: :releaseex? }.each do |m, ex|
      orig = :"__mg_keys_#{m.to_s.chop}"                                   # (al reiniciar con F12, el de antes)
      alias_method orig, m unless method_defined?(orig) || private_method_defined?(orig)
      define_method(m) do |button|
        y = (button == SPECIAL || button == JUMPUP) && !MGKeys.web? && (Controller.send(ex, :Y) rescue false)
        return true if y && button == SPECIAL
        return false if y
        if MGKeys.joiplay?                                                 # (los botones del movil: MGKeys::TOUCH)
          return true if (k = MGKeys::TOUCH[button]) && (send(ex, k) rescue false)
          return false if (k = MGKeys::TOUCH_OFF[button]) && (pressex?(k) rescue false)
        end
        send(orig, button)
      end
    end
  end
end

alias __mg_keys_pbMessageDisplay pbMessageDisplay unless Object.private_method_defined?(:__mg_keys_pbMessageDisplay) || Object.method_defined?(:__mg_keys_pbMessageDisplay)
def pbMessageDisplay(msgwindow, message, *args) = __mg_keys_pbMessageDisplay(msgwindow, MGKeys.text(message), *args)

# los mensajes del combate (los del motor, los de los jefes y los del DBK, que llaman a la escena directamente)
class Battle::Scene
  %i[pbDisplay pbDisplayMessage pbDisplayPausedMessage pbDisplayConfirmMessage pbShowCommands].each do |m|
    orig = :"__mg_keys_#{m}"
    alias_method orig, m unless method_defined?(orig) || private_method_defined?(orig)
    define_method(m) { |msg, *args, &block| send(orig, MGKeys.text(msg), *args, &block) }
  end
end

module GameData
  class Item
    alias __mg_keys_description description unless method_defined?(:__mg_keys_description) || private_method_defined?(:__mg_keys_description)
    def description = MGKeys.text(__mg_keys_description)
  end
end

# En el navegador (mkxp-z para web, tools/web) no llega el texto que se escribe (Input.gets da "") y, con un juego de XP, las teclas sueltas
# solo se leen por su numero (el de SDL), no por su nombre (:RETURN...): aqui se traducen los nombres y se arma el texto con las teclas
# pulsadas (letras, numeros, espacio, mayusculas, la ñ y la tilde de un teclado espanol), para escribir motes y nombres con el teclado
if MGKeys.web?
  module Input
    SDL_KEYS = { RETURN: 40, ESCAPE: 41, BACKSPACE: 42, TAB: 43, SPACE: 44, HOME: 74, DELETE: 76, END: 77,
                 RIGHT: 79, LEFT: 80, DOWN: 81, UP: 82, LSHIFT: 225, RSHIFT: 229 }
    ("A".."Z").each_with_index { |c, i| SDL_KEYS[c.to_sym] = 4 + i }
    class << self
      %i[triggerex? repeatex? pressex? releaseex?].each do |m|
        next if !method_defined?(m)
        orig = :"__mg_web_#{m.to_s.chop}"
        alias_method orig, m unless method_defined?(orig)
        define_method(m) { |k| send(orig, (k.is_a?(Symbol) && SDL_KEYS[k]) || k) }
      end

      def gets
        s = +""
        shift = pressex?(225) || pressex?(229)
        (4..29).each { |k| s << ((shift ? 65 : 97) + k - 4).chr if repeatex?(k) }        # letras
        (30..39).each { |k| s << ((k - 29) % 10).to_s if repeatex?(k) && !shift }          # numeros (1-9 y 0)
        s << " " if repeatex?(44)
        s << (shift ? "Ñ" : "ñ") if repeatex?(51)                                          # (la tecla de la ñ en un teclado espanol)
        @mg_acute = true if triggerex?(52)                                                  # la tilde: a la vocal que venga
        if @mg_acute && s =~ /[aeiouAEIOU]/
          s = s.tr("aeiouAEIOU", "áéíóúÁÉÍÓÚ"); @mg_acute = false
        end
        s
      end
    end
  end
end

# En movil (web tactil o JoiPlay) no hay teclado fisico: usar el teclado de pantalla (PokemonEntryScene2, textinput = 0)
class PokemonSystem
  alias __mg_keys_init initialize unless method_defined?(:__mg_keys_init) || private_method_defined?(:__mg_keys_init)
  def initialize
    __mg_keys_init
    @textinput = 0 if MGKeys.web_touch? || MGKeys.joiplay?
  end
end

alias __mg_keys_pbEnterText pbEnterText unless Object.private_method_defined?(:__mg_keys_pbEnterText) || Object.method_defined?(:__mg_keys_pbEnterText)
def pbEnterText(helptext, minlength, maxlength, initialText = "", mode = 0, pokemon = nil, nofadeout = false)
  if (MGKeys.web_touch? || MGKeys.joiplay?) && $PokemonSystem && $PokemonSystem.textinput == 1
    $PokemonSystem.textinput = 0
    begin
      return __mg_keys_pbEnterText(helptext, minlength, maxlength, initialText, mode, pokemon, nofadeout)
    ensure
      $PokemonSystem.textinput = 1
    end
  end
  __mg_keys_pbEnterText(helptext, minlength, maxlength, initialText, mode, pokemon, nofadeout)
end
