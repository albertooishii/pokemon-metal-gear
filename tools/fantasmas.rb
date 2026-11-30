# Los fantasmas de las fotos (MGS1: 42 caras del equipo de Konami que solo salen en las fotos de la Camara, en sitios concretos; lista y
# sitios de las guias: https://samurai-gamers.com/metal-gear-solid/all-ghost-photo-locations-mgs1/). Aqui, en su mismo sitio, un Pokemon
# fantasma (de la Pokedex de Shadow Moses: el que mejor pega con esa persona o con lo que paso alli), con un evento sin dibujo
# "Fantasma(ESPECIE)" que solo se ve en las fotos (MGPhoto, objetos.rb). Los de los mapas que aun no existen, en docs/fantasmas.md
# (pendientes). Los anaden build_blocks_map y tools/dock.rb al montar cada mapa (with_ghosts), desde el evento GHOST_ID0.
require_relative "evlib"
GHOSTS = {                           # (solo formas basicas, salvo Marowak, sin legendarios: es lo que hay a esas alturas de la historia; y solo de la Pokedex de
  #                                    Shadow Moses, tools/pokedex.txt: de los 42 de MGS1 se quedan 20, los que tienen un Pokemon de la lista que
  #                                    les pegue, con Marowak en el Jefe DARPA de la celda: el autor, 30-nov-2026)
  76 => [[29, 37, :MISDREAVUS]],     # 1 Kazuki Muraoka (compositor y sonido): entre los tubos del sureste del Muelle; sus chillidos
  77 => [[34, 6, :LITWICK]],         # 3 Takanari Ishiyama (compositor): el foco de la fachada (la vela)
  78 => [[15, 12, :GASTLY]],         # 7 Atsuko Ito: el ascensor del Hangar, su pared del fondo (el gas que sube)
  89 => [[21, 3, :GASTLY],           # 11 Nobuyoshi Nishimura: el cuerpo de Baker
         [42, 11, :MISDREAVUS]],     # 25 Ryoji Makimura (efectos de sonido): la pared de abajo de la armeria de la Camara (sus chillidos)
  91 => [[32, 11, :HONEDGE]],        # 13 Shigehisa Kozyou: los tubos de acero del noreste (el acero con alma)
  92 => [[5, 22, :GASTLY]],          # 14 Shinji Yamashita: la punta de la cabeza nuclear de la izquierda (el gas toxico)
  95 => [[30, 33, :GASTLY],          # 16 Daizo Shikama: el pasillo del gas (Gastly es gas venenoso)
         [53, 22, :HONEDGE]],        # 17 Yoshikazu Matsuhana: el pasillo de los soldados muertos por la espada del Ninja
  96 => [[12, 1, :GASTLY]],          # 18 Hideo Kojima (director): el cartel de Policenauts (el fantasma de siempre de Kanto)
  94 => [[27, 5, :MISDREAVUS]],      # 21 Yukiko Kaneda: el espejo del aseo de señoras (lo que se ve en el espejo)
  97 => [[9, 8, :LITWICK]],          # 22 Hideki Sasaki: los retratos del despacho del Comandante (la vela de un despacho de lujo)
  98 => [[13, 61, :CORSOLA_1]],      # 24 Shiro Mukaide: el charco, contra la pared de la primera sala (el coral)
  99 => [[13, 35, :MISDREAVUS]],     # 26 Ikuya Nakamura: la sangre de Meryl (se alimenta del miedo)
  100 => [[5, 21, :MAROWAK]],        # 28 Shigeo Okajima: el cuerpo del Jefe DARPA de verdad, en la celda (el fantasma de Marowak de la Torre
  #                                    Pokemon: la madre muerta que no descansa; el autor)
  104 => [[3, 78, :GASTLY]],         # 31 Scott Dolph: la pasarela, tras el rapel: a lo oscuro, entre los barrotes
  110 => [[20, 13, :LITWICK]],       # 32 Takashi Kinbara: la puerta del alto horno, lo alto de su escalera en MGS1 (la llama del horno)
  115 => [[38, 14, :GASTLY]],        # 34 Hiroyuki Togo (compositor): la sala de las tuberias de vapor, la pared del norte (el vapor)
  119 => [[33, 18, :HONEDGE]],       # 36 Motosada Mori (asesor militar): el montacargas, en medio: la pared del sur (la espada del soldado)
  130 => [[16, 27, :GASTLY]]         # 42 Takashi Mizutani: los bidones de PELIGRO del hangar de REX (lo que no conviene destapar)
}
GHOST_ID0 = 240

def with_ghosts(map_id, events)
  (GHOSTS[map_id] || []).each_with_index do |(x, y, sp), i|
    id = GHOST_ID0 + i
    raise "Fantasma: el evento #{id} ya existe en el mapa #{map_id}" if events[id]
    events[id] = event(id, "Fantasma(#{sp})", x, y, [page(through: true)])
  end
  events
end
