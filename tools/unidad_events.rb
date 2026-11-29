# Los soldados de la unidad de recuperacion del Presidente en la isla Akun (posjuego; docs/isla_mewtwo.md; la propuesta, aprobada por el
# autor): entrenadores como los de Pokemon (te ven, se acercan y te desafian: el "Trainer(n)" de Essentials en el nombre), Sierra 1 a 12, con
# sus equipos de Siniestro, Bicho, Fantasma y Acero (vienen a por Mewtwo) en tools/pbs.rb (el tipo UNIDAD). Su dibujo, el de
# tools/unidad_soldado.py. Vencidos, se quedan tirados; al volver al mapa ya no estan (sigilo.rb, como los Genoma: "Unidad" en el nombre).
require_relative "evlib"

UNIT_BASE = 30                                                          # (ids de sus eventos en cada mapa: 30, 31...)
# lo que dice cada uno antes del combate (lo de despues, LoseText, en tools/pbs.rb), en el orden de los sitios de cada mapa
UNIT_INTROS = {
  137 => ["¡Alto! Esta isla es zona restringida por orden del Presidente. ¡Date la vuelta!",
          "¿Snake? Nos dijeron que te mantendrías al margen... ¡Pues no!"],
  138 => ["El objetivo es un Pokémon psíquico. Para cazarlo, hemos traído lo que más teme.",
          "Dicen que lee la mente. Así que intento no pensar en nada... ¡Vamos!",
          "Las órdenes son claras: el activo vuelve vivo a Washington. Tú no entras en las órdenes."],
  139 => ["Este calor derrite hasta las botas... ¡Y tú me lo vas a pagar!",
          "Nadie sale de estos túneles sin pasar por mí."],
  140 => ["Hemos subido hasta aquí por esa cosa. No vas a quitárnosla ahora.",
          "¿Sabes cuánto vale un arma que piensa? Más que tú y que yo juntos.",
          "¡Intruso en el campamento! ¡Todos a sus puestos!",
          "El jefe espera ahí arriba. Antes tendrás que pasar por mí.",
          "Un clon que se escapa no es un Pokémon libre: es un arma perdida. Y las armas se recuperan."]
}
UNIT_FIRST = { 137 => 1, 138 => 3, 139 => 6, 140 => 8 }               # (Sierra n del primero de cada mapa)

# los soldados de un mapa en sus sitios (pts), mirando hacia por donde se llega (arrive)
def unit_soldiers(map, pts, arrive)
  ev = {}
  pts.each_with_index do |(x, y), i|
    id = UNIT_BASE + i; n = "Sierra #{UNIT_FIRST[map] + i}"
    dx, dy = arrive[0] - x, arrive[1] - y
    dir = dx.abs > dy.abs ? (dx < 0 ? 4 : 6) : (dy < 0 ? 8 : 2)
    battle = cmds {
      script "pbTrainerIntro(:UNIDAD)"
      script "pbNoticePlayer(get_self)"
      say "#{n}: #{UNIT_INTROS.fetch(map)[i]}"
      if_script("TrainerBattle.start(:UNIDAD, \"#{n}\")") { self_switch "A", true }
      script "pbTrainerEnd"
    }
    ev[id] = event(id, "Unidad #{n} Trainer(4)", x, y, [
      page(graphic: "trainer_UNIDAD", dir: dir, trigger: 2, list: battle),
      page(graphic: "unidad_down", dir: 2, list: cmds {}, self_sw: "A", through: true, step_anime: true, dir_fix: true),   # (vencido, tirado)
      page(self_sw: "B")                                                                                                    # (al volver, ya no esta)
    ])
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
