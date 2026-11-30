#===============================================================================
# Pokemon Metal Gear: Mewtwo en la cima del crater de la isla Akun (posjuego; docs/isla_mewtwo.md; la escena, tools/crater.rb, el texto
# aprobado por el autor). El combate, como el de un legendario: Mewtwo a nivel 70, con la musica de los legendarios, y se puede capturar. Si
# se le debilita sin capturarlo o se huye, vuelve a su roca y se repite; si se pierde, GAME OVER, como con los jefes. Capturado, desaparece
# de su roca (el interruptor SW_CAUGHT)
#===============================================================================
module MGMewtwo
  SW_CAUGHT = 273                                                         # Mewtwo capturado
  LEVEL = 70
  BGM = "Combate legendario"
  module_function

  def caught? = $game_switches[SW_CAUGHT]

  # el combate: devuelve el resultado de Essentials (1 vencido, 2 perdido, 3 huido, 4 capturado) y lo deja en last
  def battle
    $PokemonGlobal.nextBattleBGM = BGM
    @last = WildBattle.start_core(Pokemon.new(:MEWTWO, LEVEL))
    ($game_switches[SW_CAUGHT] = true; $game_map.need_refresh = true) if @last == 4   # (se va de su roca)
    @last
  end

  def last = @last
end

