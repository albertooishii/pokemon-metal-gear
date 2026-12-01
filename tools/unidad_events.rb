# Los soldados de la unidad de recuperacion del Presidente en la isla Akun (posjuego; docs/isla_mewtwo.md; la propuesta, aprobada por el
# autor): entrenadores como los de Pokemon (te ven, se acercan y te desafian: el "Trainer(n)" de Essentials en el nombre), Sierra 1 a 12, con
# sus equipos de Siniestro, Bicho, Fantasma y Acero (vienen a por Mewtwo) en tools/pbs.rb (el tipo UNIDAD). Su dibujo, el de
# tools/unidad_soldado.py. Vencidos, se quedan tirados; al volver al mapa ya no estan (sigilo.rb, como los Genoma: "Unidad" en el nombre).
require_relative "evlib"
require_relative "dock_events"                                         # guard, look_after (los soldados, como los Genoma)

UNIT_BASE = 30                                                          # (ids de sus eventos en cada mapa: 30, 31...)
# los soldados de cada mapa (el autor: con las mismas mecanicas que los Genoma: ronda, vision, alerta, estrangularlos, combate doble...):
# [n de Sierra, x, y, ronda, lo que dice antes del combate (lo de despues, LoseText, en tools/pbs.rb)]. La ronda: [:h, a, b] / [:v, a, b], ir y
# venir a casillas a un lado y b al otro (primero a la izquierda o arriba; con :right al final, primero a la derecha), mirando a los lados en cada
# extremo; [:loop, x1, y1], en circulo por el rectangulo hasta (x1, y1),
# patinando (el lago helado de las laderas)
UNIT_GUARDS = {
  137 => [[1, 39, 28, [:h, 6, 6], "¡Alto! Esta isla es zona restringida por orden del Presidente. ¡Date la vuelta!"],
          [2, 54, 21, [:v, 6, 1], "¿Snake? Nos dijeron que te mantendrías al margen... ¡Pues no!"],
          [13, 24, 10, [:h, 3, 4, :right], "Llevo tres días vigilando este acantilado. ¡Por fin pasa algo!"],     # (el 13 y el 14, a los dos lados
          [14, 33, 10, [:h, 4, 3], "Ese del váter de la playa dice que no te conoce. ¡Yo tampoco, pero te detengo igual!"]],   #   de la escalera, en espejo: se
          #                                                                         juntan arriba de ella en cada vuelta, combate doble)
  138 => [[3, 56, 37, [:h, 6, 6], "El objetivo es un Pokémon psíquico. Para cazarlo, hemos traído lo que más teme."],
          [4, 40, 20, [:h, 5, 6], "Dicen que lee la mente. Así que intento no pensar en nada... ¡Vamos!"],
          [5, 40, 12, [:h, 5, 6], "Las órdenes son claras: el activo vuelve vivo a Washington. Tú no entras en las órdenes."],
          [15, 21, 36, [:h, 6, 6], "En este bosque los árboles parecen vigilarte. Y ahora, yo también."],
          [16, 38, 49, [:h, 6, 6], "Tenemos órdenes de llevarnos vivo al Pokémon psíquico. A ti no, a ti no te quiere nadie."]],
  139 => [[6, 16, 12, [:h, 6, 6], "Este calor derrite hasta las botas... ¡Y tú me lo vas a pagar!"],
          [7, 42, 39, [:h, 4, 4], "Nadie sale de estos túneles sin pasar por mí."],
          [17, 55, 57, [:h, 6, 6], "¿Sabes lo que cuesta mantener a los Pokémon frescos aquí abajo? ¡Ni te lo imaginas!"],
          [18, 66, 32, [:v, 4, 6], "Si caes a la lava, no te encontrará nadie. Ni a ti ni a tus Pokémon."]],
  140 => [[8, 28, 47, [:v, 6, 6], "Hemos subido hasta aquí por esa cosa. No vas a quitárnosla ahora."],
          [9, 33, 37, [:loop, 40, 39], "¿Sabes cuánto vale un arma que piensa? Más que tú y que yo juntos."],
          [10, 56, 38, [:h, 6, 6], "¡Intruso en el campamento! ¡Todos a sus puestos!"],
          [11, 46, 20, [:h, 6, 6], "El jefe espera ahí arriba. Antes tendrás que pasar por mí."],
          [12, 52, 54, [:h, 6, 6], "Un clon que se escapa no es un Pokémon libre: es un arma perdida. Y las armas se recuperan."],
          [19, 40, 48, [:h, 6, 6], "El General dice que el frío forja soldados. Yo solo noto que se me congelan los pies."],
          [20, 25, 25, [:h, 6, 6], "Hemos acampado a la vista de la cima. De aquí no pasas."]]
}

def unit_patrol(x, y, (kind, p, q, first))                              # [ronda, direccion inicial]
  case kind
  when :h
    first == :right ? [[:right] * q + look_after(:right) + [:left] * (p + q) + look_after(:left) + [:right] * p, 6]
                    : [[:left] * p + look_after(:left) + [:right] * (p + q) + look_after(:right) + [:left] * q, 4]
  when :v then [[:up] * p + look_after(:up) + [:down] * (p + q) + look_after(:down) + [:up] * q, 8]
  else [[[:speed, 4], :walk_anim_off] + [:right] * (p - x) + [:down] * (q - y) + [:left] * (p - x) + [:up] * (q - y), 6]   # (patinando: sin mover las piernas)
  end
end

# los soldados de la unidad de un mapa, como guardias (dock_events.rb: guard; "Guard(4) Unidad Sierra n": sigilo.rb los trata como a los Genoma)
def unit_soldiers(map)
  ev = {}
  UNIT_GUARDS.fetch(map).each_with_index do |(n, x, y, spec, line), i|
    id = UNIT_BASE + i
    patrol, dir = unit_patrol(x, y, spec)
    skate = spec[0] == :loop ? " patina" : ""                           # (por el hielo: sigilo.rb, mg_skater?)
    ev[id] = guard(id, x, y, "Sierra #{n}", dir, patrol, tag: "Unidad Sierra #{n}#{skate}", type: :UNIDAD, line: line, down: "unidad_down")   # (lo que dice, sin su nombre delante, como los entrenadores de Pokemon: el autor)
  end
  ev
end

# su jefe, el General Hardwick (personaje nuestro: tools/jefe_unidad.py; su equipo de 6, en tools/pbs.rb, el tipo JEFEUNIDAD; el texto,
# aprobado por el autor): delante del camino a la cima (pos, mirando abajo), al pisar Snake la explanada (zone: x0, x1, y maxima) salta su
# escena y el combate; hasta vencerle no se pasa. Vencido, se va por el camino y el equipo se cura (como tras cada jefe). Si se pierde, la
# escena se repite al volver
UNIT_BOSS, UNIT_BOSS_ZONE = 40, 41
def unit_boss(map, pos, zone)
  x0, x1, ymax = zone
  beaten = "$game_self_switches[[#{map}, #{UNIT_BOSS}, 'A']]"
  ev = {}
  ev[UNIT_BOSS] = event(UNIT_BOSS, "Hardwick", *pos, [page(graphic: "trainer_JEFEUNIDAD", dir: 2), page(self_sw: "A")])
  scene = cmds {
    script "$game_player.straighten; pbNoticePlayer($game_map.events[#{UNIT_BOSS}])"
    say "Hardwick: Vaya, vaya. El famoso Solid Snake. El Presidente me dijo que quizá aparecería."
    script "MGScene.come($game_player, #{UNIT_BOSS}, gap: 2)"            # (le llama y Snake va hasta el: delante, a dos casillas; el autor)
    say "Snake: ¿Y qué más le dijo?"
    say "Hardwick: Que es usted un hombre práctico. Ese Pokémon de ahí arriba es propiedad del gobierno de los Estados Unidos: costó más que toda esta isla."
    say "Hardwick: Un arma que piensa, que obedece y que no pide pensión. El sueño de cualquier ejército."
    say "Snake: No es un arma. Es un ser vivo que no pidió nacer."
    say "Hardwick: ¡Ja! Igual que usted, Snake. Y mírese: haciendo justo aquello para lo que le crearon."
    say "Hardwick: Apártese, o le aparto yo. ¡A mis órdenes!"
    if_else('TrainerBattle.start(:JEFEUNIDAD, "Hardwick")', proc {
      say "Hardwick: Imposible... Una unidad entera... vencida por un solo hombre."
      say "Hardwick: Quédese con el clon, Snake. Pero el Presidente no olvida. Siempre habrá otro como yo."
      move UNIT_BOSS, [:through_on, :turn_up, [:wait, 10]] + [:up] * 7      # (se va por el camino a la cima, hacia su helicoptero)
      script "pbSetSelfSwitch(#{UNIT_BOSS}, 'A', true)"
      script "MGVial.boss_heal"
      self_switch "A", true
    }, proc { self_switch "B", false })
  }
  ev[UNIT_BOSS_ZONE] = zone_call(UNIT_BOSS_ZONE, "Hardwick: escena",
                                 "!#{beaten} && $game_player.x.between?(#{x0}, #{x1}) && $game_player.y <= #{ymax}", scene)
  ev
end
