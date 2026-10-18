#===============================================================================
# Pokemon Metal Gear: interfaz de combate propia (Blanco/Negro en los colores del codec, graficos de tools/battle/ui_mgs.py).
# Los paneles son oscuros: texto claro. Se cambian los propios objetos Color de Essentials, asi cambian
# tambien todas las copias (menus, PP, ventana de mensajes, cajas de vida).
#===============================================================================
Battle::Scene::MESSAGE_BASE_COLOR.set(232, 244, 236)
Battle::Scene::MESSAGE_SHADOW_COLOR.set(24, 40, 32)
Battle::Scene::PokemonDataBox::NAME_BASE_COLOR.set(232, 244, 236)
Battle::Scene::PokemonDataBox::NAME_SHADOW_COLOR.set(24, 40, 32)

# "PP: 35/35" no cabe en el recuadro con la fuente de DS: fuente pequena
class Battle::Scene::FightMenu
  alias __mg_ui_initialize initialize unless method_defined?(:__mg_ui_initialize) || private_method_defined?(:__mg_ui_initialize)
  def initialize(*args)
    __mg_ui_initialize(*args)
    pbSetSmallFont(@infoOverlay.bitmap) if @infoOverlay
  end

  # Los nombres largos de movimientos (Tormenta de Arena...) no se cortan con "..." (Deluxe Battle Kit): si no caben en el
  # boton, van con la fuente pequena
  alias __mg_ui_refreshButtonNames refreshButtonNames unless method_defined?(:__mg_ui_refreshButtonNames) || private_method_defined?(:__mg_ui_refreshButtonNames)
  def refreshButtonNames
    return __mg_ui_refreshButtonNames if !USE_GRAPHICS
    moves = (@battler) ? @battler.moves : []
    @overlay.bitmap.clear
    @buttons.each_with_index do |button, i|
      next if !@visibility["button_#{i}"]
      x = button.x - self.x + (button.src_rect.width / 2)
      y = button.y - self.y + 14
      base, shadow = @customUI ? [@base_color, @shadow_color] : [TEXT_BASE_COLOR, TEXT_SHADOW_COLOR]   # (en claro sobre la trama oscura)
      pbSetSystemFont(@overlay.bitmap)
      if @overlay.bitmap.text_size(moves[i].name).width > button.src_rect.width - 16
        pbSetSmallFont(@overlay.bitmap); y += 4
      end
      pbDrawTextPositions(@overlay.bitmap, [[moves[i].name, x, y, :center, base, shadow]])
    end
    pbSetSystemFont(@overlay.bitmap)
  end
end

# La nevada del helipuerto (clima "Snow" de Essentials, categoria granizo) es solo decorado: no se pasa al combate
# como granizo. Los combates empiezan sin clima salvo en los mapas de MG_BATTLE_WEATHER_MAPS (ahi el clima del mapa
# pasa al combate como en Essentials) o si una regla de combate dice otra cosa.
MG_BATTLE_WEATHER_MAPS = []   # p. ej. [90] para que en el mapa 90 la nieve sea granizo en combate
module BattleCreationHelperMethods
  class << self
    alias __mg_weather_prepare_battle prepare_battle unless method_defined?(:__mg_weather_prepare_battle) || private_method_defined?(:__mg_weather_prepare_battle)
    def prepare_battle(battle)
      if $game_temp.battle_rules["defaultWeather"].nil? && !MG_BATTLE_WEATHER_MAPS.include?($game_map.map_id)
        $game_temp.battle_rules["defaultWeather"] = :None
      end
      __mg_weather_prepare_battle(battle)
    end
  end
end

# El veneno hace dano al andar, como en los Pokemon clasicos (y el gas de la puerta de carga, infrarrojos.rb): cada 4
# pasos; no debilita (se queda con 1 PS). La 8.a generacion de Essentials lo trae apagado
Settings.send(:remove_const, :POISON_IN_FIELD); Settings::POISON_IN_FIELD = true

#===============================================================================
# El panel de abajo del combate (el cuadro de mensajes y los menus de ordenes, ataques y objetivo), semitransparente: debajo se ve la sala,
# el suelo del fondo continuado en espejo (empalma con el). La franja del fondo (*_message), que iba debajo de todo, ya no hace falta
#===============================================================================
MG_PANEL_OPACITY = 165

class Battle::Scene
  alias __mg_panel_pbCreateBackdropSprites pbCreateBackdropSprites unless method_defined?(:__mg_panel_pbCreateBackdropSprites)
  def pbCreateBackdropSprites
    __mg_panel_pbCreateBackdropSprites
    bg = @sprites["battle_bg"]&.bitmap or return
    w, h = Graphics.width, Graphics.height - bg.height
    floor = Bitmap.new(w, h)
    h.times { |y| floor.blt(0, y, bg, Rect.new(0, bg.height - 1 - (y % bg.height), w, 1)) }
    s = Sprite.new(@viewport); s.bitmap = floor; s.y = bg.height; s.z = 0          # (al nivel del fondo: los Pokemon, por delante)
    @sprites["mg_floor"] = s
    @sprites["cmdBar_bg"].visible = false if @sprites["cmdBar_bg"]
  end

  # Snake de espaldas, mas abajo: su dibujo acaba donde la pantalla, asi se le ve el cuerpo a traves del panel (no se corta en su borde)
  alias __mg_panel_pbCreateTrainerBackSprite pbCreateTrainerBackSprite unless method_defined?(:__mg_panel_pbCreateTrainerBackSprite)
  def pbCreateTrainerBackSprite(*args)
    __mg_panel_pbCreateTrainerBackSprite(*args)
    t = @sprites["player_#{args[0] + 1}"]
    t.y = Graphics.height if t&.bitmap                                  # (la animacion de entrada fija el origen abajo: se mueve la posicion)
  end

  alias __mg_panel_pbInitSprites pbInitSprites unless method_defined?(:__mg_panel_pbInitSprites)
  def pbInitSprites
    __mg_panel_pbInitSprites
    @sprites["messageBox"].opacity = MG_PANEL_OPACITY if @sprites["messageBox"]
    %w[commandWindow fightWindow targetWindow].each do |k|
      bg = @sprites[k]&.instance_variable_get(:@sprites)&.dig("background")
      bg.opacity = MG_PANEL_OPACITY if bg
    end
  end
end
