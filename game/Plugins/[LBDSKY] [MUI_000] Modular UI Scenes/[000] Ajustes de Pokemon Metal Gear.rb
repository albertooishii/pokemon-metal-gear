#===============================================================================
# Pokemon Metal Gear: los ajustes que estos plugins de La Base de Sky (Modular UI Scenes, Enhanced Pokemon UI, Pokedex Data Page y
# Lin's IV EV, del repositorio de La Base de Sky; SV Summary, de Pokemon Añil) leen de los ajustes de esa base (004_Settings_Extra_Base y 002_Settings).
#===============================================================================
module Settings
  POKEMON_UI_GRAPHICS_PATH = "Graphics/Plugins/Enhanced Pokemon UI/"
  SHOW_PARTY_BALL          = true    # la Poke Ball de cada Pokemon en el menu del equipo
  SUMMARY_HAPPINESS_METER  = true    # medidor de amistad en el resumen
  SUMMARY_SHINY_LEAF       = true    # hojas brillantes en el resumen y en el PC
  STORAGE_SHINY_LEAF       = true
  SUMMARY_LEGACY_DATA      = true    # datos heredados en el resumen
  SUMMARY_IV_RATINGS       = true    # valoracion de los IV: en el resumen, si; en el PC, no
  STORAGE_IV_RATINGS       = false
  IV_DISPLAY_STYLE         = 0       # 0 = estrellas, 1 = letras
  DISPLAY_ENHANCED_STATS   = false
  SHOW_ADVANCED_STATS      = true    # IV y EV a la vista
  MAX_HAPPINESS            = 255
  CAN_FORGET_HMS           = true
  SHOW_HMS_IN_PARTY_MENU   = false
  ALLOW_RENAMING_POKEMON_IN_SUMMARY_SCREEN = true    # mote desde el resumen
  ALLOW_CHANGING_MOVES_IN_SUMMARY_SCREEN   = true    # recordar y olvidar movimientos y usar MT desde el resumen
  SHOW_STAT_CHANGES_WITH_POKEAPI           = false   # (consulta PokeAPI por internet: no)
  # (los graficos de Dinamax, Movimientos Z y Teracristal solo se usan con esos plugins, que no tenemos)
  DYNAMAX_GRAPHICS_PATH  = "Graphics/Plugins/Dynamax/"
  ZMOVE_GRAPHICS_PATH    = "Graphics/Plugins/Z-Power/"
  TERASTAL_GRAPHICS_PATH = "Graphics/Plugins/Terastallization/"
end

# (el resumen SV pregunta por el debilitado permanente de los modos de desafio, que no tenemos)
class Pokemon
  def perma_faint = false unless method_defined?(:perma_faint)
end
[PokemonSprite, PokemonIconSprite].each { |c| c.class_eval { attr_accessor :make_grey_if_fainted unless method_defined?(:make_grey_if_fainted=) } }

# (Enhanced Pokemon UI de La Base de Sky lee estas medidas del resumen y de las cajas de su base; aqui, con sus mismos valores)
{ PokemonSummary_Scene => { SHINY_CROWN_OFFSET_X: -18, SHINY_CROWN_OFFSET_Y: -3, SHINY_LEAF_SPACING_X: 10, SHINY_LEAF_SPACING_Y: 10,
                            SHINY_LEAF_X: 182, SHINY_LEAF_Y: 124, SHINY_LEAF_BW_X: -18, SHINY_LEAF_BW_Y: 114, HAPPY_METER_WIDTH_MAX: 254.0, HAPPY_METER_X: 242, HAPPY_METER_Y: 340,
                            IV_RATING_ICON_SIZE: 16, IV_RATING_SPACING_X: 16, IV_RATING_SPACING_Y: 32, IV_RATINGS_X: 465, IV_RATINGS_Y: 83,
                            IV_RATINGS_BW_X: 110, IV_RATINGS_BW_Y: 83, IV_RATING_HP_GAP_STD: 12, IV_RATING_HP_GAP_BW: 18 },
  PokemonStorageScene  => { TEAM_TEXT_X: 270, TEAM_TEXT_Y: 334, EXIT_TEXT_X: 446, EXIT_TEXT_Y: 334, POKENAME_TEXT_X: 10, POKENAME_TEXT_Y: 14,
                            GENDER_ICON_TEXT_X: 148, GENDER_ICON_TEXT_Y: 14, LEVEL_ICON_X: 6, LEVEL_ICON_Y: 246, LEVEL_NUMBER_X: 28,
                            LEVEL_NUMBER_Y: 240, ABILITY_NAME_X: 86, ABILITY_NAME_Y: 312, ITEM_NAME_X: 86, ITEM_NAME_Y: 348, SHINY_ICON_X: 156,
                            SHINY_ICON_Y: 198, TYPE_ICON_Y: 272, TYPE_ICON_HEIGHT: 28, TYPE_ICON_X_1: 52, TYPE_ICON_X_2: 18, TYPE_ICON_X_SPACING: 70, TYPE_ICON_RECT_WIDTH: 64,
                            MARKINGS_X: 70, MARKINGS_Y: 240, MARKING_RECT_WIDTH: 128, MARKING_RECT_HEIGHT: 20 } }.each do |klass, consts|
  consts.each { |k, v| klass.const_set(k, v) if !klass.const_defined?(k, false) }
end

# (La Base de Sky renombra estos metodos de Essentials; Enhanced Pokemon UI usa sus nombres)
class ChangelingSprite
  alias change_bitmap changeBitmap unless method_defined?(:change_bitmap)
  alias add_bitmap addBitmap unless method_defined?(:add_bitmap)
end
