# Eventos del pasillo largo (mapa 125) y de la planta baja de la base subterranea de mantenimiento de REX (mapa 126; MGS1, cap. 22), de
# tools/blocks/base_blocks.py (boceto work/planos/base_plano.py). Los dos mapas, unidos sin carga (PBS/map_connections.txt, de tools/base.rb).
#   - El pasillo: abajo, la puerta 7 del Pasaje (su hueco): se sale pulsando abajo, delante de la puerta 7 del Pasaje.
#   - La base: el puente (2F de puentes.rb: Data/mg_bridges.rxdata, de tools/base.rb), los objetos del original (chaff, racion -> Hiperpocion,
#     municion -> Ultra Ball), salvajes que se ven en vez de su camara (el autor) y, al pie de la escalerilla al nivel medio, la llamada de
#     Otacon (MGS1, la primera de la base; los textos del juego, cd1_radio.txt, resumidos); la escalerilla sube al nivel medio.
#   - El nivel medio (127): el anillo de pasarelas alrededor de REX; la escalerilla del brazo baja a la planta baja; la segunda llamada de Otacon
#     al pie de la escalerilla de arriba a la derecha; la municion (Ultra Ball) en la mitad de la izquierda. Las de arriba, sin uso hasta que
#     exista el nivel de arriba.
require_relative "pasaje_events"
BASE_PASILLO, BASE, BASE_MEDIO = 125, 126, 127
BP = JSON.parse(File.read("work/blocks/base_points.json"))
SW_BASE_OTACON, SW_BASE_OTACON2 = 239, 240                            # la primera y la segunda llamada de Otacon en la base, hechas

def base_pasillo_events
  ev = {}
  px, py = PSP["door"]
  BP["corridor"]["exit"].each_with_index do |(x, y), i|               # la salida, por abajo: al Pasaje, delante de su puerta 7 (la columna de al lado)
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit PASAJE, px + i, py + 1, 2 })])
  end
  ev
end

def base_events
  b = BP["base"]
  ev = {}
  ev[1] = item_ball(1, *b["chaff"], ":CHAFFGRENADE", 2)
  ev[2] = item_ball(2, *b["ration"], ":HYPERPOTION")
  b["ammo"].each_with_index { |(x, y), i| ev[3 + i] = item_ball(3 + i, x, y, ":ULTRABALL", 2) }
  ox, oy = b["otacon"]
  ev[10] = zone_call(10, "Llamada de Otacon", "!$game_switches[#{SW_BASE_OTACON}] && $game_player.y <= #{oy} && $game_player.x.between?(#{ox - 1}, #{ox + 2})", cmds {
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: Snake... soy yo."
    say "Snake: ¿Qué pasa? ¿Has dado con un buen escondite?"
    say "Otacon: Sí, gracias al camuflaje óptico. Por lo visto ya han terminado de preparar a Metal Gear: les he oído hablar."
    say "Snake: Estoy justo delante de él... pero es raro. Aquí no hay nadie: ni guardias ni patrullas. Demasiado tranquilo."
    say "Otacon: Quizá porque ya está todo listo. Dicen que ya han introducido los códigos PAL."
    say "Snake: ¿Y qué hago?"
    say "Otacon: Solo nos queda el sistema de anulación del que habló el presidente Baker."
    say "Snake: Pero solo tengo una de las tres llaves. Y, como dijo Ocelot, hay algún truco para usarlas."
    say "Otacon: Déjamelo a mí. Estoy en la sala de ordenadores, intentando entrar en los archivos privados de Baker."
    say "Snake: ¿No hace falta una contraseña?"
    say "Otacon: Claro. Pero hay maneras..."
    say "Snake: ¿Eres un pirata?"
    say "Otacon: Sí, todo un pirata informático. Aún no sé si podré entrar, pero lo intentaré."
    say "Snake: Confío en ti."
    script "MGCodec.close"
    switch SW_BASE_OTACON, true; self_switch "A", true
  })
  la = BP["medio"]["arrive"]
  b["ladder"].each_with_index do |(x, y), i|                         # la escalerilla del muro del fondo: sube al nivel medio, al final del brazo
    ev[11 + i] = event(11 + i, "Escalerilla", x, y - 1, [page(list: cmds { script "MGLadder.climb"; transfer BASE_MEDIO, *la, 8 })])
  end
  ev
end

def base_medio_events
  m = BP["medio"]
  lx, ly = BP["base"]["ladder"][0]
  ev = {}
  m["down"].each_with_index do |(x, y), i|                           # la escalerilla del brazo: baja a la planta baja, al pie de la del muro
    ev[1 + i] = event(1 + i, "Escalerilla", x, y, [page(list: cmds { script "$game_temp.mg_ladder = true"; transfer BASE, lx + i, ly, 8 })])
  end
  ev[3] = item_ball(3, *m["ammo"], ":ULTRABALL", 2)
  ox, oy = m["otacon"]
  ev[10] = zone_call(10, "Llamada de Otacon", "!$game_switches[#{SW_BASE_OTACON2}] && $game_player.y == #{oy} && $game_player.x.between?(#{ox - 1}, #{ox})", cmds {
    script 'MGCodec.call(:otacon, "141.12")'                          # (MGS1: la segunda de la base, al subir; cd1_radio.txt, resumida)
    say "Otacon: Snake... soy yo otra vez."
    say "Snake: ¿Cómo va eso?"
    say "Otacon: Tirando. Acabo de pasar el tercer nivel de seguridad. Baker era un tipo muy cuidadoso."
    say "Snake: ¿Crees que entrarás pronto?"
    say "Otacon: Para mí no hay sistema impenetrable."
    say "Snake: Bien. Sigue intentándolo."
    script "MGCodec.close"
    switch SW_BASE_OTACON2, true; self_switch "A", true
  })
  ev
end
