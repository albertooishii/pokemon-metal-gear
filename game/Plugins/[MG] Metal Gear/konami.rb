#===============================================================================
# Pokemon Metal Gear: la frecuencia de Meryl (MGS1: venia en la caja del CD). Aqui, tras la muerte de Baker, se marca el
# codigo Konami en el mapa: arriba, arriba, abajo, abajo, izquierda, derecha, izquierda, derecha, B, A y el boton de
# menu, que abre el codec con Meryl (140.15) ya en la lista de frecuencias.
#===============================================================================
module MGKonami
  SW_BAKER = 131                                                       # Baker ha muerto (b2_events.rb)
  CODE = [Input::UP, Input::UP, Input::DOWN, Input::DOWN, Input::LEFT, Input::RIGHT, Input::LEFT, Input::RIGHT,
          Input::BACK, Input::USE, Input::ACTION]
  # la llamada del cap. 6 (MGS1, resumida y con Pokemon: ella dudo al ordenar el ataque): Meryl con el pasamontanas hasta
  # saber que es Solid Snake (:unmask). Lo de los guardias del hangar, al final (lo que hay que hacer)
  CALL = ["Meryl: ¿Quién es usted?",
          "Snake: Me impresionó la manera en que logró escaparse de ahí.",
          "Meryl: ¿El que estaba en prisión...?",
          "Snake: Es usted Meryl, la sobrina del Coronel, ¿no?",
          "Meryl: ... No es él... ¿Quién es usted realmente?",
          "Snake: Yo soy el idiota que su tío ha enviado sin ayuda a este maldito lugar.",
          "Meryl: ¿Ha venido usted solo? ¿Quién se cree que es, una especie de superhombre? ¿Cómo se llama?",
          "Snake: Mi nombre no importa.",
          "Meryl: ¡Ajá! ¿Es usted [Snake]? ¿Solid Snake? El legendario Solid Snake... ¿¡usted!?",
          "Snake: Sí, así es como me llaman algunos.",
          :unmask,
          "Meryl: Siento lo de antes... No estaba segura de que fuera uno de los buenos.",
          "Snake: Yo sabía que usted sí. Son sus ojos. No son ojos de soldado.",
          "Meryl: Son ojos de novata, ¿no?",
          "Snake: No, son unos ojos preciosos, unos ojos compasivos.",
          "Meryl: ¿No estará intentando seducirme, verdad?",
          "Snake: No se preocupe. La realidad no iguala a la leyenda, lo siento.",
          "Snake: Dígame, ¿por qué se sorprendió tanto al verme la cara?",
          "Meryl: Porque es usted exacto a él, a Liquid Snake, el líder terrorista. ¿No serán ustedes hermanos?",
          "Snake: Yo no tengo familia. Pero primero quiero cierta información. ¿Qué pasó exactamente aquí?",
          "Meryl: En este lugar no se desactivan armas nucleares. La base es de una corporación falsa de ArmsTech, para el desarrollo de Metal Gear.",
          "Snake: ¡El Coronel...!",
          "Meryl: FOX-HOUND y las Fuerzas Especiales Nueva Generación vinieron para la prueba de lanzamiento de una cabeza nuclear falsa. La prueba final antes de aprobar el programa Metal Gear.",
          "Snake: Mmmm... esto huele muy mal... Baker le dio las llaves para anular el código detonador, ¿no?",
          "Meryl: Exactamente. Las mujeres tenemos más escondites que ustedes. ¿Vio a Baker? ¿Cómo le va?",
          "Snake: ... Ha muerto. El corazón... Igual que el Jefe DARPA...",
          "Meryl: ¿¡Qué!? ...",
          "Snake: Yo no creo en coincidencias. ¿Conoce a la persona que diseñó Metal Gear?",
          "Meryl: ¿Al Dr. Emmerich? Debe de estar en el laboratorio, en el sótano del 2.º piso del Almacén de cabezas nucleares, al norte.",
          "Snake: Le necesitan vivo hasta que acaben su labor... Si no podemos anular el código detonador a tiempo, tengo que preguntarle cómo destruir Metal Gear.",
          "Meryl: ¿Planea enfrentarse a esa cosa usted solo, Snake?",
          "Snake: No sería la primera vez... ¿Cuál es la mejor ruta para entrar en ese edificio?",
          "Meryl: La puerta de carga del primer piso de este edificio conduce al norte. Es de nivel cinco, pero tranquilo: tengo una tarjeta de nivel cinco.",
          "Snake: Bien... Tengo que ir a salvar al doctor. Usted vaya a esconderse.",
          "Meryl: ... ¡Yo voy con usted!",
          "Snake: Ni hablar. Está demasiado verde. ¡Si duda tan solo un segundo delante del enemigo, todo habrá acabado! ¡La buena suerte no dura siempre!",
          "Meryl: No sé qué me pasó. En los combates de entrenamiento nunca tuve problemas... Pero al tener delante a esos soldados y a sus Pokémon de verdad, dudé...",
          "Snake: Combatir en un entrenamiento y combatir contra alguien que va a por ti de verdad no es lo mismo.",
          "Meryl: Desde que era una niña, siempre soñé con llegar a ser un soldado...",
          "Snake: Todo el mundo lo pasa mal la primera vez. En la guerra se liberan las peores emociones del ser humano. Por ahora, piense únicamente en mantenerse viva.",
          "Meryl: Si salgo de aquí con vida, pensaré en todas esas cosas.",
          "Snake: Muy bien, se lo diré de otro modo... No me toque las narices.",
          "Meryl: Je je je... es usted un bastardo... tal y como dijo mi tío. Está bien, Snake, seré una buena chica.",
          "Snake: Nos reuniremos cuando tenga al doctor. Y entonces nos encargaremos de anular el código detonador.",
          "Meryl: Bien. Conozco el área mejor que usted. Llámeme si tiene alguna duda.",
          "Snake: Tenga cuidado.",
          "Meryl: Una cosa más: el panel que abre la puerta de carga está en el hangar de tanques. Con los guardias rondando no puedo acercarme sin que me descubran.",
          "Snake: Entendido. Yo me encargaré de ellos.",
          "Meryl: Cuando no quede ninguno en pie, abriré la puerta de carga y contactaré con usted."]
  AGAIN = ["Meryl: Snake... No sea tan impaciente. Tranquilo. Necesito un poco más de tiempo para abrir la puerta de carga.",   # (MGS1)
           "Meryl: Mientras haya guardias en el hangar no puedo acercarme a su panel. En cuanto no quede ninguno en pie, la abriré y contactaré con usted."]
  OPEN = ["Meryl: La puerta de carga ya está abierta. Si sale por ahí y va hacia el norte, llegará al Almacén de cabezas nucleares, donde tienen retenido al Dr. Emmerich."]   # (MGS1)
  SW_CARGA = 132                                                       # Meryl ya ha abierto la puerta de carga (hangar_events.rb)
  SW_MET = 168                                                         # Snake y Meryl ya se han encontrado en el aseo del B1 (almacen_b1_events.rb)
  module_function

  def disguised? = $game_switches[SW_CARGA] && !$game_switches[SW_MET]   # disfrazada de soldado (con el pasamontanas): de la puerta de carga al aseo

  def found? = $PokemonGlobal&.mg_meryl_freq
  # al terminar el codigo, el menu que abre su ultimo boton va directo a la llamada de Meryl (pbShowCommands, pausa.rb)
  def take_pending = (!!@pending).tap { @pending = false }
  def armed? = $game_switches && $game_switches[SW_BAKER] && !found?

  # cada boton pulsado en el mapa: avanza si es el siguiente del codigo; si no, vuelve a empezar
  def update
    @pending = false if @pending && Graphics.frame_count > @pending_frame + 2        # (el menu no se abrio: no vale mas tarde)
    return if !armed? || $game_temp.in_menu || $game_temp.message_window_showing
    key = CODE.find { |k| Input.trigger?(k) } or return
    i = @i || 0
    @i = if key == CODE[i] then i + 1
         elsif key == Input::UP then (i >= 2 && CODE[i] == Input::DOWN ? 2 : 1)   # (un arriba de mas no lo estropea)
         else 0
         end
    return if @i < CODE.length
    @i = 0
    $PokemonGlobal.mg_meryl_freq = true
    @pending = true; @pending_frame = Graphics.frame_count            # (el boton de menu abre el codec, ya llamando a Meryl: suena el
                                                                       #   codec al abrirse, como al llamar; el de "te llaman" no)
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_meryl_freq, :mg_meryl_call                      # (ya sabe su frecuencia / ya hablo con ella: cap. 6)
end

class Scene_Map
  alias __mg_konami_update update unless method_defined?(:__mg_konami_update) || private_method_defined?(:__mg_konami_update)
  def update(*args)
    MGKonami.update
    __mg_konami_update(*args)
  end
end

# Meryl en el codec (cuando se sabe su frecuencia). Desde la zona con interferencias (B2) solo se oye estatica
MenuHandlers.add(:pause_menu, :meryl, {
  "name"      => proc { next _INTL("Meryl  140.15") },
  "order"     => 58,
  "condition" => proc { next MGKonami.found? },
  "effect"    => proc { |menu|
    menu.pbHideMenu
    if MGRadar.static?
      pbMessage(_INTL("Snake: ... Solo se oye estática. Aquí abajo hay demasiadas interferencias."))
    elsif ($game_switches[166] && !$game_switches[168]) ||               # tras cortarse su llamada en el laboratorio, hasta encontrarla,
          ($game_switches[174] && !$game_switches[172]) ||               #   mientras Mantis la controla (o esta inconsciente) y desde que
          $game_switches[MGWolf::SW_SHOT]                                #   la hiere Sniper Wolf en el Pasillo subterraneo: no contesta
      pbMessage(_INTL("Snake: ... No contesta."))
    elsif $game_switches[168] && MGFollow.ev                             # va detras de Snake: le contesta en persona (easter egg nuestro)
      pbMessage(_INTL("Snake: Meryl, ¿me recibes?"))
      menu.mg_face(:meryl); pbWait(0.3)
      pbMessage(_INTL("Meryl: Alto y claro... Snake, estoy justo detrás de ti."))
      pbMessage(_INTL("Snake: ..."))
      pbMessage(_INTL("Meryl: Si quieres hablar conmigo, date la vuelta. Las pilas del códec no son infinitas."))
      pbMessage(_INTL("Snake: <fs=21>La costumbre...</fs>"))
    elsif $PokemonGlobal.mg_meryl_call && (l = MGPause.zone_lines(:meryl))   # lo que dice en esta zona: disfrazada, se quita el
      masked = MGKonami.disguised?                                       #   pasamontanas para hablar y se lo vuelve a poner al colgar
      (menu.mg_face(:meryl); pbWait(0.4)) if masked
      MGPause.say_lines(:meryl, l)
      (menu.mg_face(:meryl_mask); pbWait(0.4)) if masked
    elsif $PokemonGlobal.mg_meryl_call
      ($game_switches[MGKonami::SW_CARGA] ? MGKonami::OPEN : MGKonami::AGAIN).each { |l| pbMessage(_INTL(l)) }
    else
      MGKonami::CALL.each do |l|
        next pbMessage(_INTL(l)) if l != :unmask
        $PokemonGlobal.mg_meryl_call = true                             # se quita el pasamontanas
        menu.instance_variable_set(:@shown, nil); menu.mg_show_contact("Meryl")   # (menu es la escena del codec)
        pbWait(0.6)
      end
    end
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})
