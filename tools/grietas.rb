# Las grietas del ultraespacio (posjuego, los ultraentes: el autor; su dibujo, tools/grieta_ultra.py): una por ultraente, contra una pared o
# una roca del escenario que le pega, con los pies en la casilla de delante y la raja subiendo por la pared (offset; y, si se da, dx px a la
# derecha, para centrarla en un hueco de dos casillas). Aparecen al acabar el
# juego (SW_GAME_CLEARED) y se cierran al capturar a su ultraente (su A: MGUltra, ultra.rb). Las anaden build_blocks_map y tools/dock.rb al
# montar cada mapa (with_grietas), desde el evento GRIETA_ID0. Solo las de las salas ya hechas (tools/ultra.rb).
require_relative "evlib"
GRIETAS = {
  106 => [[31, 3, :XURKITREE]],                                      # Torre B: la electricidad, en su muro de paneles (sala de cristales)
  140 => [[11, 13, :PHEROMOSA]],                                     # laderas altas de la isla Akun, en la cara del risco (sala de cristales)
  138 => [[40, 10, :BUZZWOLE, 16]],                                  # bosque de la isla Akun, en la cara del risco, en su hueco entre los pinos (sala de roca)
  77  => [[24, 2, :CELESTEELA]],                                     # Helipuerto, en la pared de paneles de arriba (sala de roca)
  126 => [[28, 13, :STAKATAKA], [15, 13, :POIPOLE]],                                     # base de REX, en el muro de franjas (sala de roca); Poipole, a su izquierda (sala de veneno: el agua toxica)
  115 => [[32, 5, :BLACEPHALON]],                                    # alto horno, en la pared gris lisa (sala de roca)
  83  => [[3, 38, :GUZZLORD]],                                       # conducto inundado, arriba a la izquierda, en su pared del fondo (sala de agua)
  88  => [[6, 10, :KARTANA]],                                        # Armeria (las armas: la espada de papel), en los paneles de su pared del fondo (sala natural)
  124 => [[21, 4, :NIHILEGO]]                                        # Pasaje subterraneo (las aguas residuales), en un panel liso de su pared del fondo (sala de veneno)
}
GRIETA_ID0, SW_CLEARED_GAME = 280, 264

def with_grietas(map_id, events)
  (GRIETAS[map_id] || []).each_with_index do |(x, y, sp, dx), i|
    id = GRIETA_ID0 + i
    raise "Grieta: el evento #{id} ya existe en el mapa #{map_id}" if events[id]
    events[id] = event(id, "Grieta offset(#{dx || 0},-18)", x, y, [page, page(graphic: "grieta_ultra", step_anime: true, through: false, switch: SW_CLEARED_GAME,
                                                                     list: cmds { script "MGUltra.enter(:#{sp}, #{id})" }), page(self_sw: "A")])
  end
  events
end
