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
# El panel de abajo del combate (el cuadro de mensajes y los menus de ordenes, ataques y objetivo), semitransparente: los fondos son de
# pantalla completa (512x384, como en Pokemon Añil: tools/battle/fondo_completo.py) y debajo se ve la sala. La franja del fondo (*_message),
# que iba debajo de todo, ya no hace falta. Tu plataforma, mas abajo: que tu Pokemon la pise
#===============================================================================
MG_PANEL_OPACITY = 165

class Battle::Scene
  MG_PLAYER_BASE_DROP = 80                                            # (tu plataforma, mas abajo: tu Pokemon la pisa)

  alias __mg_panel_pbCreateBackdropSprites pbCreateBackdropSprites unless method_defined?(:__mg_panel_pbCreateBackdropSprites)
  def pbCreateBackdropSprites
    __mg_panel_pbCreateBackdropSprites
    @sprites["cmdBar_bg"].visible = false if @sprites["cmdBar_bg"]
    @sprites["base_0"].y += MG_PLAYER_BASE_DROP if @sprites["base_0"]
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

# El DBK, con un texto de entrada propio (battleIntroText: el Hind D), escribe a mano y en ingles el mensaje de sacar a los Pokemon ("Go! A, B
# and C!"): se traduce con las frases de serie
class Battle
  SEND_OUT_GO = ["Go! {1}!", "Go! {1} and {2}!", "Go! {1}, {2} and {3}!"]
  SEND_OUT_FOE = ["{1} sent out {2}!", "{1} sent out {2} and {3}!", "{1} sent out {2}, {3} and {4}!"]
  alias __mg_dbk_pbDisplayBrief pbDisplayBrief unless method_defined?(:__mg_dbk_pbDisplayBrief)
  def pbDisplayBrief(msg)
    msg = msg.gsub(/^Go! (.+)!$/) { n = $1.split(/, | and /); _INTL(SEND_OUT_GO[n.size - 1], *n) }
             .gsub(/^(.+) sent out (.+)!$/) { t = $1; n = $2.split(/, | and /); _INTL(SEND_OUT_FOE[n.size - 1], t, *n) }
    __mg_dbk_pbDisplayBrief(msg)
  end
end

# El tono de los Pokemon super shiny sin uno propio (Animated Pokemon System: randomized_hue), fijo por especie, calculado de su nombre: el plugin
# lo sorteaba cada vez que se compilaban los datos y species_metrics.dat cambiaba en cada compilacion aunque no cambiase nada (el autor)
class GameData::SpeciesMetrics
  alias __mg_hue_initialize initialize unless method_defined?(:__mg_hue_initialize)
  def initialize(hash)
    __mg_hue_initialize(hash)
    @randomized_hue = (1 + (@id.to_s.each_byte.reduce(7) { |h, b| ((h * 31) + b) % 1_000_003 } % 7)) * 45   # (de los mismos siete que sorteaba)
  end
end

# Los entrenadores de las VR Missions (vr.rb) cuyo sprite de combate esta a la escala de la DS: en pantalla, a doble (el autor: todos al
# mismo tamano, como los que ya lo estan en su archivo: Aura y Bruno, y Rojo y Oak, los de Anil), cada pixel de 2x2. Crecen hacia arriba,
# desde los pies
module MGTrainerZoom
  ZOOM = 2
  DOUBLE = %i[VR_AZUL VR_CINTIA VR_ECO VR_GIOVANNI VR_HILBERT VR_HILDA VR_IRIS VR_KRIS VR_LANCE VR_MAXIMO VR_MIRTO VR_N VR_NATE VR_OAK
              VR_PLUBIO VR_ROJO VR_ROSA VR_VERDE]
end

class Battle::Scene
  alias __mg_zoom_trainer_sprite pbCreateTrainerFrontSprite unless method_defined?(:__mg_zoom_trainer_sprite)
  def pbCreateTrainerFrontSprite(idxTrainer, trainerType, numTrainers = 1)
    __mg_zoom_trainer_sprite(idxTrainer, trainerType, numTrainers)
    s = @sprites["trainer_#{idxTrainer + 1}"]
    s.zoom_x = s.zoom_y = MGTrainerZoom::ZOOM if s&.bitmap && s.bitmap.height <= 128 && MGTrainerZoom::DOUBLE.include?(trainerType.to_sym)   # (los de lienzo
    #   mayor, como el Oak de Anil, de 160, ya estan a su tamano)
  end
end
