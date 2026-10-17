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
  ALLOW_CHANGING_MOVES_IN_SUMMARY_SCREEN   = true    # recordar y olvidar movimientos y usar MT desde el resumen (como en Añil)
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
