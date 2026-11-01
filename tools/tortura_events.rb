# Eventos de la sala de tortura (mapa 100; MGS1, cap. 14 "Los hijos de Big Boss", guion 3335-3356). Bloques: tools/blocks/tortura_blocks.py.
#   - Snake llega capturado tras la emboscada de la puerta 6 (pasillo_events.rb), atado a la maquina. Medio inconsciente (la sala,
#     desenfocada y en el tono de los recuerdos: MGFlash.wake), abre los ojos pestaneando y ve hablar delante de el a Liquid (aun "Voz"),
#     Wolf y Ocelot; va enfocando con cada frase hasta que Ocelot se da cuenta de que se ha despertado: enfoca del todo y vuelve el color
#     (MGFlash.focus). Ya como Liquid: al decir "¿O debo decir hermano mayor?" se vuelve hacia la camara y sale su presentacion; al
#     "Somos los ultimos hijos supervivientes de Big Boss", Ocelot y Wolf se dan la vuelta y bajan a su lado, mirandole.
#   - Pendiente: el resto de la escena (la llamada de Raven...) y la tortura de Ocelot.
require_relative "evlib"
TORTURA = 100
TP = JSON.parse(File.read("work/blocks/tortura_points.json"))
TORT_W = 14                                          # (el ancho de la sala, tortura_blocks.py W)
SNAKE_T, LIQUID_T, WOLF_T, OCELOT_T, WAKE_T = 1, 2, 3, 4, 5
STRAP_Y = -42                                       # (Snake, subido al centro de la maquina, con las munecas en sus abrazaderas: como el Jefe
                                                    #   DARPA en el recuerdo de la fuga, tortura_blocks.py)

def tortura_events
  ev = {}
  mx, my = TP["machine"]
  ev[SNAKE_T] = event(SNAKE_T, "Snake", mx, my, [page(graphic: "snake_atado", through: true)])   # (sin la parte de arriba del traje: tools/snake_atado.py)
  cx, cy = TP["console"]                                                       # Liquid, delante de la maquina, mirandole; Ocelot, ante la consola de
  { LIQUID_T => ["Liquid", "liquid", mx, my + 2], OCELOT_T => ["Ocelot", "ocelot", cx, cy + 1],   #   arriba a la izquierda, y Wolf, ante los
    WOLF_T => ["Wolf", "sniper_wolf", TORT_W - cx, cy + 1] }.each do |id, (name, g, x, y)|        #   armarios de arriba a la derecha
    ev[id] = event(id, name, x, y, [page(graphic: g, dir: 8)])
  end
  # al llegar (la pantalla, aun en negro: las voces de la oscuridad, en el Pasillo): Snake no se ve ni se mueve (esta dentro de la
  # maquina, que no se pisa); se le ve atado. Del negro a la sala desenfocada, en el tono de los recuerdos (MGFlash.wake)
  ev[WAKE_T] = event(WAKE_T, "Despierta", 0, 0, [page(trigger: 3, list: cmds {
    script "$game_player.transparent = true; $game_map.events[#{SNAKE_T}].y_offset = #{STRAP_Y}; MGScene.frame(#{SNAKE_T}, 1)"   # (los ojos cerrados)
    wait 30
    script "MGFlash.wake(3.0, lines: 15)"                         # (va enfocando con cada frase, hasta la de Ocelot)
    wait 10                                                        # (abre los ojos: pestanea)
    [[0, 3], [1, 6], [0, 2], [1, 3], [0, 10]].each { |k, w| script "MGScene.frame(#{SNAKE_T}, #{k})"; wait w }
    script "MGTalkHop.cast({ 'Ocelot' => #{OCELOT_T} }, snake: false, quiet: true)"   # (saltito solo de Ocelot, que interrumpe a Liquid y Wolf; sin sonido)
    say "Voz: ¿Puedes oírme Solid Snake?"
    say "Wolf: Es más duro de lo que pensaba..."
    say "Voz: ¿No sabes quién soy yo? Siempre supe que un día u otro te encontraría. El hombre que me robó lo que me pertenecía... El que me robó el nacimiento."
    say "Voz: ¿Yo? Soy al que le robaste todo lo bueno que tenía. Y ahora, tras el sacrificio de nuestros hermanos... después de 30 largos años, finalmente nos encontramos."
    say "Voz: El hermano de la luz, y el de la oscuridad."
    say "Wolf: ¿Necesita también su ADN?"
    say "Voz: Sí, necesito una muestra mientras sigue vivo. Es para corregir las mutaciones de los Soldados Genoma."
    say "Wolf: ¿Y entonces podremos curarlos?"
    say "Voz: No. Aún deberemos hacernos con el ADN de Big Boss."
    say "Wolf: ¿Ya han aceptado nuestras exigencias?"
    say "Voz: Aún no."
    say "Wolf: No las aceptarán. Son todos unos hipócritas. Todos y cada uno."
    say "Voz: ¿Esa es tu opinión como kurda?"
    say "Wolf: Siempre anteponen la política."
    say "Voz: Exacto. Por eso quieren evitar cualquier filtración acerca de su querida nueva arma nuclear."
    say "Ocelot: Jefe, parece que nuestro amigo se ha despertado."
    script "MGFlash.focus"                                        # (ya despierto: enfoca y vuelve el color)
    say "Liquid: Definitivamente sí nos parecemos. ¿No opinas así, hermanito?"
    move LIQUID_T, [:turn_down]; wait 6                            # (se vuelve hacia la camara: su presentacion)
    say "Liquid: ¿O debo decir hermano mayor?"
    script 'MGIntro.location("LIQUID SNAKE", "Operaciones Especiales FOX-HOUND")'
    say "Liquid: No estoy seguro. Pero en fin, no importa. Somos los últimos hijos supervivientes de Big Boss."
    # Ocelot y Wolf se dan la vuelta y bajan a ponerse a dos casillas de el, Ocelot a la izquierda y Wolf a la derecha (MGS1), mirandole
    # (Liquid sigue mirando a la camara)
    move_nowait OCELOT_T, [:turn_down]; move_nowait WOLF_T, [:turn_down]; wait_moves; wait 8
    script "MGDetour.run($game_map.events[#{OCELOT_T}], #{mx - 2}, #{my + 2}, 3, face: 6); MGDetour.run($game_map.events[#{WOLF_T}], #{mx + 2}, #{my + 2}, 3, face: 4)"
    wait_moves
    self_switch "A", true
  }), page(self_sw: "A")])
  ev
end
