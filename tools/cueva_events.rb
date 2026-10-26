# Eventos de la Cueva (mapa 98; MGS1, cap. 13 "Una loba y su presa"). Plano: work/planos/cueva_plano.py; bloques: tools/blocks/cueva_blocks.py.
# Tras Psycho Mantis, Meryl ha ido delante: espera en la entrada, oye a los lobos (guion, lineas 3025-3029) y se mete la primera por la
# grieta. La cueva esta a oscuras (DarkMap: solo dan luz las linternas; con las gafas de vision nocturna se ve todo) y la patrullan los
# lobos de Sniper Wolf (Mightyena: evlib wolf). Al otro lado de la ultima grieta espera Meryl con un lobo y un cachorro (lineas 3049-3052);
# el cachorro marca la caja de carton y con ella los lobos dejan en paz a Snake (como en MGS1). Puzles: el lago helado (resbala) y la roca
# de Fuerza del callejon de la derecha. Arriba, la puerta 5 al pasillo subterraneo (aun por hacer).
require_relative "evlib"
require_relative "hangar_events"          # item_ball
require_relative "almacen_events"         # COMANDANTE
require "json"
CUEVA = 98
CVP = JSON.parse(File.read("work/blocks/cueva_points.json"))
CMD_CAVE = JSON.parse(File.read("work/blocks/comandante_points.json"))["cave"]   # (el final del pasillo oculto de la Sala del Comandante)
SW_MANTIS_DONE_CAVE = 172                 # (Mantis vencido: comandante_events SW_MANTIS_DONE)
SW_CAVE_SCENT = 177                       # la caja marcada por el cachorro (MGGuard::WOLF_SCENT_SW)
SW_CAVE_EXIT = 178                        # Snake ha llegado hasta Meryl, al otro lado de la cueva
SW_CAVE_IN = 179                          # la escena de la entrada ya vista (Meryl se ha metido por la grieta)
MERYL_IN = [17, 66]                       # Meryl esperando en la entrada (Snake llega por las escaleras, abajo)
MERYL_OUT, WOLF_OUT, PUP_OUT = [57, 30], [58, 29], [57, 31]   # al otro lado de la grieta de la salida, en la antesala
MERYL_DOOR = [57, 6]                      # despues, delante de la puerta 5

def cueva_events
  ev = {}
  CVP["south"].each_with_index do |(x, y), i|                      # bajando las escaleras (4 de ancho): al pasillo oculto (2), delante de su final
    cx, cy = CMD_CAVE[(i - 1).clamp(0, CMD_CAVE.size - 1)]
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit COMANDANTE, cx, cy + 1, 2 })])
  end
  CVP["north"].each_with_index do |(x, y), i|
    n = CVP["south"].size + 1 + i
    ev[n] = event(n, "Puerta", x, y, [page(graphic: "door_block", list: cmds { say "(Continuará: el pasillo subterráneo aún no está hecho.)" })])
  end
  # las linternas: lo unico que da luz en la cueva (oscuridad.rb)
  CVP["lamps"].each_with_index { |(x, y), i| ev[10 + i] = event(10 + i, "Linterna", x, y, [page])}
  # la entrada: Meryl espera, se oyen aullidos y ella se mete la primera por la grieta
  mx, my = MERYL_IN
  ev[30] = event(30, "Meryl", mx, my, [page, page(graphic: "meryl", switch: SW_MANTIS_DONE_CAVE), page(switch: SW_CAVE_IN)])
  gap = [16, 46]                                                    # (la boca de la grieta de Meryl)
  ev[31] = arrival_call(31, "Entrada", cmds {
    if_else("$game_switches[#{SW_MANTIS_DONE_CAVE}] && !$game_switches[#{SW_CAVE_IN}]", proc {
      wait 20
      script "pbSEPlay('Cries/MIGHTYENA', 50, 70)"                  # (a lo lejos, como un eco, unos aullidos)
      wait 30
      script "$game_map.events[30].turn_down"
      say "Meryl: ¿Podría haber lobos por aquí?"
      script "MGDetour.run($game_map.events[30], #{gap[0]}, #{gap[1] + 1}, 2)"   # (echa a andar despacio hacia la grieta mientras hablan)
      say "Snake: Mightyena. Evolucionan de Poochyena y cazan en manada."
      say "Meryl: ¿Cómo es que sabes tanto?"
      say "Snake: Yo llevo trineos de Mightyena. Soy un musher."
      say "Meryl: Yo iré delante."
      say "Meryl: Snake, tú sígueme."
      script "MGDetour.run($game_map.events[30], #{gap[0]}, #{gap[1]}, 5)"   # (y ahi corre, hasta meterse gateando en la grieta)
      wait_moves
      script "MGScene.hide(30)"
      switch SW_CAVE_IN, true
    }, nil)
    self_switch "A", true
  })
  # los lobos de Sniper Wolf: en la camara helada, en el paso de arriba, en la gruta y en la bolsa de abajo
  ev[40] = wolf(40, 4, 38, [:right] * 18 + [[:wait, 40]] + [:left] * 18 + [[:wait, 40]], dir: 6)
  ev[41] = wolf(41, 14, 6, [:right] * 22 + [[:wait, 40]] + [:left] * 22 + [[:wait, 40]], dir: 6)
  ev[42] = wolf(42, 32, 33, [:right] * 13 + [[:wait, 40]] + [:left] * 13 + [[:wait, 40]], dir: 6)
  ev[43] = wolf(43, 33, 46, [:right] * 17 + [[:wait, 40]] + [:left] * 17 + [[:wait, 40]], dir: 6)
  # al otro lado: Meryl con un lobo y un cachorro, que parecen docil a su lado (guion, 3049-3052)
  ox, oy = MERYL_OUT
  ev[50] = event(50, "Meryl", ox, oy, [page, page(graphic: "meryl", dir: 4, switch: SW_MANTIS_DONE_CAVE), page(switch: SW_CAVE_EXIT)])
  ev[51] = event(51, "Mightyena", *WOLF_OUT, [page(graphic: "Followers/MIGHTYENA", dir: 4, step_anime: true,
                                                   list: cmds { script "pbSEPlay('Cries/MIGHTYENA')"; say "Mightyena: ¡Grrr...!" })])
  ev[52] = event(52, "Cachorro", *PUP_OUT, [page(graphic: "Followers/POOCHYENA", dir: 4, step_anime: true, list: cmds {
    script "pbSEPlay('Cries/POOCHYENA')"
    if_else("!$game_switches[#{SW_CAVE_SCENT}] && ($bag.has?(:CARDBOARDBOXA) || $bag.has?(:CARDBOARDBOXB))", proc {
      say "El cachorro olisquea la caja de cartón de Snake... ¡y la marca!"
      say "La caja huele ahora a lobo."
      switch SW_CAVE_SCENT, true
    }, proc { say "Poochyena: ¡Guau!" })
  })])
  ev[53] = event(53, "Encuentro", ox - 4, oy, [page(trigger: 1, switch: SW_MANTIS_DONE_CAVE, list: cmds {
    if_script("!$game_switches[#{SW_CAVE_EXIT}]") {
      script "$game_map.events[50].turn_left"
      say "Meryl: Snake, ¿qué ha pasado? Creía que eras bueno con los perros."
      script "e = $game_map.events[50]; e.through = true; MGDetour.walk(e, #{MERYL_DOOR[0]}, #{MERYL_DOOR[1]}); MGScene.hide(50)"
      switch SW_CAVE_EXIT, true
    }
  })])
  ev[54] = event(54, "Meryl", *MERYL_DOOR, [page, page(graphic: "meryl", dir: 8, switch: SW_CAVE_EXIT,
                                                 list: cmds { script "$game_map.events[54].turn_toward_player"; say "Meryl: Yo iré delante. Snake, tú sígueme." })])
  # los objetos (docs/objetos.md: de la Cueva) y la roca de Fuerza del callejon
  it = CVP["items"]
  ev[60] = item_ball(60, *it["ice"], ":DUSKSTONE")
  ev[61] = item_ball(61, *it["column1"], ":SILVERPOWDER")
  ev[62] = item_ball(62, *it["column2"], ":TM12")
  ev[63] = item_ball(63, *it["platform"], ":TM79")
  ev[64] = event(64, "StrengthBoulder", *CVP["boulder"], [page(graphic: "roca_fuerza", trigger: 1, list: cmds { script "pbPushThisBoulder" })])
  ev
end
