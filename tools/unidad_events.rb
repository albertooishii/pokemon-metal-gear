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
