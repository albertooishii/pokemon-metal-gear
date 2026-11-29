# El crater de la isla Akun, la cima (posjuego, isla de Mewtwo, piso 5 de 5: docs/isla_mewtwo.md), mapa 141, tileset 84, hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/crater_blocks.py; boceto work/planos/crater_plano.py). Su ficha y sus salvajes (los Ditto, a la
# vista), en tools/pbs.rb. Por abajo, el paso del borde: baja a las laderas altas (tools/laderas.rb, su camino a la cima). El manantial y las
# pozas tibias curan poco a poco donde humean (MGHotSpring); su vapor y el de las fumarolas, fumarolas.rb.
# Mewtwo en su roca: la escena y su combate (mewtwo.rb). Por hacer (docs/isla_mewtwo.md): la grieta al corazon del volcan (grieta: el
# pasadizo del legendario).
# Uso: ruby tools/crater.rb (despues de los bloques del crater y de las laderas: cada uno lleva a la llegada del otro)
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

CRATER = 141
CRATER_PTS = JSON.parse(File.read("work/blocks/crater_points.json"))

def crater_events
  ev = {}
  { 1 => ":MAXELIXIR", 2 => ":PPMAX", 3 => ":FULLRESTORE" }.each_with_index do |(id, item), i|   # (junto a la poza del oeste, a la del sureste
    ev[id] = item_ball(id, *CRATER_PTS["items"][i], item)                                         #  y al pie de la roca de Mewtwo)
  end
  ev.merge!(mewtwo_events)
  north = JSON.parse(File.read("work/blocks/laderas_points.json"))["north"]
  crs, ls = map_size("work/blocks/crater_blocks.json"), map_size("work/blocks/laderas_blocks.json")
  CRATER_PTS["south"].each_with_index do |(x, y), i|                 # (el paso del borde: baja a las laderas, a lo alto de su camino; los dos,
    nx, ny = edge_safe(*north[i * north.size / CRATER_PTS["south"].size], ls)   #  lejos del borde: edge_safe, evlib.rb)
    ev[4 + i] = event(4 + i, "A las laderas", *edge_safe(x, y, crs), [page(trigger: 1, list: cmds { transfer 140, nx, ny + 1, 2 })])
  end
  ev
end

# Mewtwo en su roca (el texto, aprobado por el autor): al pisar su cima la primera vez, la escena con la telepatia y el combate (MGMewtwo,
# mewtwo.rb: un legendario que se puede capturar); si no se le captura, vuelve a su roca y, al hablarle, se repite. Abajo, junto al
# manantial, el corro de Ditto (los clones fallidos que huyeron con el): se quedan en el crater
SW_MEWTWO = 273                                                      # Mewtwo capturado (MGMewtwo::SW_CAUGHT)
def mewtwo_fight(id)                                                 # (el combate y lo de despues: capturado, se va de su roca)
  proc {
    script "MGMewtwo.battle"
    if_else("MGMewtwo.caught?", proc {
      say "Mewtwo: Hacía mucho que nadie me miraba sin miedo."
      say "Mewtwo: Iré contigo, Snake. Pero no como un arma."
      say "Mewtwo: En el laboratorio donde nací quedaron dos piedras que llevan mi nombre. Llévame allí."
    }, proc {
      move id, [:turn_up]                                            # (vuelve a su roca, de espaldas, mirando el manantial)
    })
  }
end
def mewtwo_events
  mx, my = CRATER_PTS["mewtwo"]
  ev = {}
  rematch = cmds {
    move 10, [:turn_down]
    script "Pokemon.play_cry(:MEWTWO)"
    say "Mewtwo: Todavía no he visto lo que busco. Otra vez."
    instance_exec(&mewtwo_fight(10))
  }
  ev[10] = event(10, "Mewtwo", mx, my, [page(graphic: "Followers/MEWTWO", dir: 8, step_anime: true, list: rematch),
                                         page(switch: SW_MEWTWO)])
  scene = cmds {
    move -1, [:turn_up]
    wait 20
    move 10, [:turn_down]
    script "Pokemon.play_cry(:MEWTWO)"
    wait 10
    say "Mewtwo: Has subido hasta aquí, Snake. Te esperaba."
    say "Snake: ¿Sabes cómo me llamo?"
    say "Mewtwo: Liquid lo decía cada noche, al otro lado del cristal. «Mi hermano», decía. «El que se lo quedó todo.»"
    say "Mewtwo: Ahora él ya no está. Y los hombres del Presidente suben a por mí, como siempre: a encerrar al arma."
    say "Snake: No he venido a encerrarte."
    say "Mewtwo: Todos dicen eso antes de lanzar una Poké Ball."
    say "Mewtwo: Mira ahí abajo. Los Ditto. Los primeros que salieron de un tanque, los que nadie quiso. Me siguieron hasta este volcán."
    say "Mewtwo: Aquí nadie los obliga a copiar a nadie. Pueden ser lo que quieran ser."
    say "Snake: Tú también."
    say "Snake: Liquid creía que los genes lo deciden todo. Que nacimos para cumplir lo que llevamos dentro."
    say "Snake: Se equivocaba. No somos lo que hicieron de nosotros, sino lo que hacemos con ello."
    say "Mewtwo: Palabras. Liquid también tenía muchas."
    say "Mewtwo: Si de verdad no eres como él... demuéstramelo. Lucha conmigo, Snake. Con todo lo que tienes."
    instance_exec(&mewtwo_fight(10))
    self_switch "A", true
  }
  top = CRATER_PTS["cima_entry"]                                    # (lo alto de la escalera: al pisar la cima)
  ev[11] = zone_call(11, "Mewtwo, la cima", "$game_player.x.between?(#{top[0]}, #{top[1]}) && $game_player.y <= #{top[2]} && !MGMewtwo.caught?", scene)
  CRATER_PTS["dittos"].each_with_index do |(x, y), i|               # (el corro de Ditto, junto al manantial)
    ev[12 + i] = event(12 + i, "Ditto", x, y, [page(graphic: "Followers/DITTO", dir: [2, 4, 6][i % 3], step_anime: true)])
  end
  ev
end

# el vapor del manantial, de las pozas y de las fumarolas (fumarolas.rb): en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]})
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[CRATER] = CRATER_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

build_blocks_map(json: "work/blocks/crater_blocks.json", tileset_id: 84, map_id: CRATER, name: "Akun Island Crater", bgm: "Islands",
                 bgs: ["Viento helado", 35], events: crater_events, switches: { SW_MEWTWO => "Mewtwo capturado" })
