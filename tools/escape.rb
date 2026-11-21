# Ruta de escape (mapa 132, tileset 75) y salida exterior al amanecer con los dos finales y creditos (mapa 133, tileset 76).
# Fiel a MGS1 (cap. 26-27) y al diseno pendiente (docs/diseno_pendiente.md):
#   - SW_SUBMIT (198) = false -> Final A: escapa con Meryl; Otacon se queda abriendo las compuertas.
#   - SW_SUBMIT (198) = true  -> Final B: escapa con Otacon; junto a la motonieve, Otacon propone fundar Philanthropy.
# Uso: ruby tools/escape.rb
require_relative "blocks/blocks_map"
require_relative "hangar_rex"

ESCAPE_TUNEL = 132
ESCAPE_SALIDA = 133
SW_SUBMIT = 198
SW_GAME_CLEARED = 264
SW_ESCAPE_DONE = 265
SW_LIQUID_FOXDIE = 266
SW_ESC_PARKING = 267
SW_HANGAR_RET = SW_HANGAR_EXIT
EP = JSON.parse(File.read("work/blocks/escape_points.json"))

def escape_tunel_events
  t = EP["tunel"]; ev = {}
  ev[1] = item_ball(1, 5, 8, ":HYPERPOTION")
  ev[2] = item_ball(2, 19, 6, ":HYPERPOTION")
  jx, jy = t["jeep_parked"]
  # Acompañante junto al Jeep segun el resultado de la tortura (Meryl o Otacon)
  ev[3] = event(3, "Acompanante", jx - 1, jy, [
    page(graphic: "meryl", dir: 4),
    page(graphic: "otacon", dir: 4, switch: SW_SUBMIT),
    page(switch: SW_ESCAPE_DONE)
  ])
  # Jeep aparcado + Jeep de Liquid (lo usa MGEscape.start)
  ev[5] = event(5, "Jeep", jx, jy, [page(graphic: "$jeep", dir: 2), page(switch: SW_ESCAPE_DONE)])
  ev[10] = event(10, "Liquid Jeep", 16, 4, [page(through: true)])
  # Escena de entrada al aparcamiento y subida al Jeep
  ev[6] = event(6, "Escena: aparcamiento", 0, 0, [
    page(trigger: 3, list: cmds {
      move -1, [:right] * 8
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Meryl: ¡Snake! ¡Por aquí!"
        script 'MGCodec.call(:otacon, "141.12")'
        say "Otacon: ¡Snake! Me quedaré en la sala de control para abrirte las compuertas de seguridad de la ruta de escape."
        say "Snake: ¡Otacon! Va a caer una bomba nuclear sobre la base, ¡no puedes quedarte!"
        say "Otacon: Alguien tiene que abrirlas desde dentro. Salid de aquí tú y Meryl, Snake. Confío en ti."
        script "MGCodec.close"
        say "Meryl: Yo conduciré. ¡Súbete a la ametralladora trasera, Snake!"
      }, proc {
        say "Otacon: ¡Snake! He encontrado uno de los Jeeps con las llaves puestas."
        say "Snake: Otacon... Meryl no lo consiguió."
        say "Otacon: Lo sé... Pero aún podemos salir de este infierno juntos. ¡Súbete atrás, yo conduzco!"
      })
      script "MGEscape.start(10, 3)"
      transfer ESCAPE_SALIDA, *EP["salida"]["arrive"], 2, fade: false
    }),
    page(switch: SW_ESCAPE_DONE)
  ])
  ev
end

def escape_salida_events
  s = EP["salida"]; ev = {}
  # Dos Jeeps volcados tras el choque en la cornisa nevada
  ev[1] = event(1, "Jeep jugador", *s["jeep_player"], [page(graphic: "$jeep_volcado", dir: 2)])
  ev[2] = event(2, "Jeep Liquid", *s["jeep_liquid"], [page(graphic: "$jeep_volcado", dir: 4)])
  # Liquid tambaleándose con el fusil hasta caer por FoxDie
  lx, ly = s["liquid"]
  ev[3] = event(3, "Liquid", lx, ly, [page(graphic: "liquid", dir: 4), page(switch: SW_LIQUID_FOXDIE)])
  # Acompañante en la salida y luego en la planicie
  ax, ay = s["arrive"]
  ev[4] = event(4, "Acompanante", ax + 1, ay, [
    page(graphic: "meryl", dir: 6),
    page(graphic: "otacon", dir: 6, switch: SW_SUBMIT),
    page(switch: SW_GAME_CLEARED)
  ])
  # Escena final completa: choque -> FoxDie -> Campbell -> Naomi -> bajada a la planicie -> Meryl u Otacon (Philanthropy) -> creditos
  px, py = s["plain"]
  ev[10] = event(10, "Escena final", 0, 0, [
    page(trigger: 3, list: cmds {
      script "$game_player.turn_right"
      wait 20
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Snake: ¡Meryl! ¿Estás bien?"
        say "Meryl: Sí... un poco mareada, pero puedo andar. ¿Y Liquid?"
      }, proc {
        say "Snake: ¡Otacon! ¿Estás entero?"
        say "Otacon: Eso creo... Menudo golpe. Oye, ¿dónde está Liquid?"
      })
      script "pbSEPlay('MGS alert'); e = $game_map.events[3]; e.move_left; e.move_left"; wait 24
      say "Liquid: ¡Snake...! ¡Aún no hemos acabado...!"
      script "pbSEPlay('Battle damage super'); $game_screen.start_shake(2, 10, 12)"; wait 18
      say "Liquid: ¡Ngh...! Fox... Die..."                                  # (MGS1: el virus le alcanza a el tambien; lo dice Liquid)
      whisper "Snake", "FoxDie..."
      script "pbSEPlay('MGS alert'); $game_map.events[3].erase"
      switch SW_LIQUID_FOXDIE, true
      wait 24
      say "Snake: Si ha muerto... ¿qué ha pasado con el ataque aéreo? No veo ningún B-2."
      script 'MGCodec.call(:campbell, "140.85")'
      say "Campbell: ¿Snake? ¿Me está escuchando?"
      say "Snake: ¡Coronel! ¿Qué ha ocurrido?"
      say "Campbell: El Ministro de Defensa ha sido arrestado. Conseguí contactar con el Presidente y las órdenes de ataque nuclear han sido revocadas."
      say "Campbell: El peligro ha pasado, Snake. Mei Ling ha visto una motonieve cerca de su posición en la planicie de abajo. Con ella podrá salir de la isla."
      say "Snake: Ok, Roy. Gracias... por todo."
      script 'MGCodec.open(:naomi, "140.85")'
      say "Naomi: Snake, soy yo... Ya oí lo de mi hermano."
      say "Snake: Lo siento, Naomi. Me pidió que te dijera que le olvidaras y siguieras viviendo tu propia vida."
      say "Naomi: ¿Frankie dijo eso?... Quizá haya encontrado por fin algo de paz."
      say "Snake: FoxDie también mató a Liquid. ¿Cuándo me llegará el fin a mí?"
      say "Naomi: Todos morimos cuando nos llega la hora. De ti depende cómo uses el tiempo que te queda. Vive, Snake."
      script "MGCodec.close"
      wait 16
      # Paso a la planicie blanca frente a la motonieve para el cierre de cada final
      script "MGFade.fade_out(secs: 0.3); $game_player.moveto(#{px}, #{py}); $game_player.turn_down; e = $game_map.events[4]; e.moveto(#{px + 1}, #{py}); e.turn_down"
      wait 20
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Meryl: Mira esa extensión blanca... Ya se ha acabado todo, Snake."
        say "Snake: Sí. Vámonos en esa motonieve antes de que cambie el tiempo."
        say "Meryl: Contigo al menos no hará tanto frío."
        say "Naomi (en off): «Toda persona nace con el destino escrito en su código genético... pero los humanos pueden elegir el tipo de vida que desean vivir.»"
      }, proc {
        say "Otacon: Snake... por fin estamos fuera. No sé qué habría sido de nosotros ahí dentro."
        say "Snake: Aún hay muchos sitios en el mundo donde intentarán construir otro Metal Gear."
        say "Otacon: Entonces iremos tras ellos. Fundaremos nuestra propia organización para combatir armas nucleares como Metal Gear... La llamaremos Philanthropy."
        say "Snake: Philanthropy... No suena mal, Hal. Vámonos de aquí."
      })
      script "MGCredits.play(!$game_switches[#{SW_SUBMIT}])"
      transfer 77, 13, 20, 2, fade: false
      wait 18
      say "¡Has completado Pokémon Metal Gear! El posjuego está disponible en Shadow Moses."
    }),
    page(switch: SW_GAME_CLEARED)
  ])
  ev
end

build_blocks_map(json: "work/blocks/escape_tunel_blocks.json", tileset_id: 75, map_id: ESCAPE_TUNEL, name: "Escape Tunnel", bgm: "Combate jefe",
                 events: escape_tunel_events, switches: {
                   SW_ESCAPE_DONE => "Escape: túnel completado"
                 })
build_blocks_map(json: "work/blocks/escape_salida_blocks.json", tileset_id: 76, map_id: ESCAPE_SALIDA, name: "Escape Exit", bgm: "Muelle",
                 events: escape_salida_events, switches: {
                   SW_LIQUID_FOXDIE => "Escape: Liquid muerto por FoxDie",
                   SW_GAME_CLEARED => "Juego completado (posjuego)"
                 })
