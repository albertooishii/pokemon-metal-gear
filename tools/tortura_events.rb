# Eventos de la sala de tortura (mapa 100; MGS1, cap. 14 "Los hijos de Big Boss", guion 3335-3356). Bloques: tools/blocks/tortura_blocks.py.
#   - Snake llega capturado tras la emboscada de la puerta 6 (pasillo_events.rb), atado a la maquina. Medio inconsciente (la sala,
#     desenfocada y en el tono de los recuerdos: MGFlash.wake), abre los ojos pestaneando y ve hablar delante de el a Liquid (aun "Voz"),
#     Wolf y Ocelot; va enfocando con cada frase hasta que Ocelot se da cuenta de que se ha despertado: enfoca del todo y vuelve el color
#     (MGFlash.focus).
#   - Pendiente: el resto de la escena (Liquid cara a cara, la llamada de Raven...) y la tortura de Ocelot.
require_relative "evlib"
TORTURA = 100
TP = JSON.parse(File.read("work/blocks/tortura_points.json"))
SNAKE_T, LIQUID_T, WOLF_T, OCELOT_T, WAKE_T = 1, 2, 3, 4, 5
STRAP_Y = -42                                       # (Snake, subido al centro de la maquina, con las munecas en sus abrazaderas: como el Jefe
                                                    #   DARPA en el recuerdo de la fuga, tortura_blocks.py)

def tortura_events
  ev = {}
  mx, my = TP["machine"]
  ev[SNAKE_T] = event(SNAKE_T, "Snake", mx, my, [page(graphic: "snake_atado", through: true)])   # (sin la parte de arriba del traje: tools/snake_atado.py)
  { LIQUID_T => ["Liquid", "liquid", mx], WOLF_T => ["Wolf", "sniper_wolf", mx - 2], OCELOT_T => ["Ocelot", "ocelot", mx + 2] }.each do |id, (name, g, x)|
    ev[id] = event(id, name, x, my + 2, [page(graphic: g, dir: 8)])   # (delante de la maquina, mirandole, como en el recuerdo)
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
    self_switch "A", true
  }), page(self_sw: "A")])
  ev
end
