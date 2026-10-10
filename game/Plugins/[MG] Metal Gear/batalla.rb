#===============================================================================
# Pokemon Metal Gear: interfaz de combate propia (MGS x Blanco/Negro, graficos de tools/battle/ui_mgs.py).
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
      base = TEXT_BASE_COLOR
      base = button.bitmap.get_pixel(10, button.src_rect.y + 34) if GET_MOVE_TEXT_COLOR_FROM_MOVE_BUTTON && moves[i].display_type(@battler)
      base, shadow = @customUI ? [@base_color, @shadow_color] : [base, TEXT_SHADOW_COLOR]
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
