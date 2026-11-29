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

#===============================================================================
# La isla Akun en el viaje rapido (el texto, aprobado por el autor): tras la llamada del Coronel sobre el globo de recogida (MGFulton), la
# primera vez que Snake cambia de zona, el Coronel vuelve a llamar: la unidad del Presidente ha llegado a Akun a por Mewtwo. Al colgar, la
# isla sale como destino de «Pedir recogida» (su costa, el mapa COAST, cuenta como visitada para el mapa de la region)
#===============================================================================
module MGAkun
  COAST = 137
  CALL = ["Campbell: Snake, ¿me recibe?", "Snake: Alto y claro, Coronel.",
          "Campbell: Tenemos noticias de las Aleutianas. Un satélite ha captado un helicóptero sin distintivos aterrizando en la isla Akun, al noreste de Shadow Moses.",
          "Snake: ¿Akun?",
          "Campbell: Una isla volcánica deshabitada: una costa de arena negra, bosque, fuentes termales... y un volcán dormido.",
          "Campbell: El helicóptero es de una unidad de recuperación que responde directamente ante el Presidente.",
          "Snake: ¿Y qué buscan allí?",
          "Campbell: Al Pokémon de Liquid. El clon de Mew: Mewtwo. Huyó del hangar de REX y todo indica que se esconde en esa isla.",
          "Snake: Otra arma que alguien quiere recuperar...",
          "Campbell: Oficialmente, no sé nada de esto. Pero si quiere echar un vistazo, el globo le deja en la costa.",
          "Campbell: La he añadido a su mapa: elija «Isla Akun» cuando pida recogida. Tenga cuidado, Snake."]
  module_function

  def open? = $PokemonGlobal.mg_akun_told
  def update
    return if open?
    g = $PokemonGlobal
    return g.mg_akun_from = $game_map.map_id if g.mg_akun_from.nil?          # (la zona de la llamada del globo; se espera a salir de ella)
    return if g.mg_akun_from == $game_map.map_id
    g.mg_akun_told = true
    MGCodec.call(:campbell, "140.85")
    CALL.each { |l| pbMessage(_INTL(l)) }
    MGCodec.close
    g.visitedMaps[COAST] = true
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_akun_told, :mg_akun_from                               # (la llamada de la isla Akun, ya hecha; y la zona desde la que se espera)
end
