# Los fantasmas de las fotos (MGS1: 42 caras del equipo de Konami que solo salen en las fotos de la Camara, en sitios concretos; lista y
# sitios de las guias: https://samurai-gamers.com/metal-gear-solid/all-ghost-photo-locations-mgs1/). Aqui, en su mismo sitio, un Pokemon
# fantasma (de cualquier generacion: el que mejor pega con esa persona o con lo que paso alli), con un evento sin dibujo
# "Fantasma(ESPECIE)" que solo se ve en las fotos (MGPhoto, objetos.rb). Los de los mapas que aun no existen, en docs/fantasmas.md
# (pendientes). Los anaden build_blocks_map y tools/dock.rb al montar cada mapa (with_ghosts), desde el evento GHOST_ID0.
require_relative "evlib"
GHOSTS = {
  76 => [[29, 37, :MISMAGIUS]],      # 1 Kazuki Muraoka (compositor y sonido): entre los tubos del sureste del Muelle; su grito suena a conjuro
  77 => [[40, 45, :RUNERIGUS],       # 2 Tomokazu Fukushima (guionista, los dialogos del codec): el mar, al sur; la tablilla de piedra escrita
         [34, 6, :LAMPENT],          # 3 Takanari Ishiyama (compositor): el foco de la fachada
         [12, 6, :HAUNTER],          # 4 Nobumitsu Tanaka: la pared, encima del conducto de abajo (Haunter atraviesa paredes)
         [38, 9, :SABLEYE]],         # 5 Kenichiro Shigeno: bajo la escalera, con la camara encima (ojos de gema, como un objetivo)
  82 => [[35, 8, :PUMPKABOO]],       # 6 Ryoko Yoshimura: la Racion del final sin salida del conducto del 2F
  78 => [[15, 12, :DRIFLOON]],       # 7 Atsuko Ito: el ascensor del Hangar, su pared del fondo (el globo que sube)
  86 => [[13, 5, :YAMASK],           # 8 Takashi Kitao: el falso Jefe DARPA (Decoy Octopus, el de las caras de otros: la mascara de Yamask)
         [18, 12, :SHEDINJA]],       # 9 Yoshiteru Kobayashi: el guardia que Meryl deja en paños menores (la muda vacia)
  89 => [[19, 6, :BANETTE],          # 10 Kohei Onoda: la columna a la que Ocelot ato a Baker (el muneco atado)
         [21, 3, :DUSKNOIR],         # 11 Nobuyoshi Nishimura: el cuerpo de Baker (Dusknoir se lleva las almas)
         [42, 11, :MISDREAVUS]],     # 25 Ryoji Makimura (efectos de sonido): la pared de abajo de la armeria de la Camara (sus chillidos)
  91 => [[32, 42, :GOLETT],          # 12 Masayuki Kobayashi: la roca del norte de las dos del sureste del Canon
         [32, 11, :HONEDGE]],        # 13 Shigehisa Kozyou: los tubos de acero del noreste
  92 => [[5, 22, :DRAGAPULT],        # 14 Shinji Yamashita: la punta de la cabeza nuclear de la izquierda (lanza Dreepy como misiles)
         [9, 10, :DRIFBLIM]],        # 15 Ikuzo Fujimura: el ascensor del almacen, arriba a la izquierda (el globo que sube)
  95 => [[30, 33, :GASTLY],          # 16 Daizo Shikama: el pasillo del gas (Gastly es gas venenoso)
         [53, 22, :AEGISLASH]],      # 17 Yoshikazu Matsuhana: el pasillo de los soldados muertos por la espada del Ninja
  96 => [[12, 1, :GIRATINA],         # 18 Hideo Kojima (director): el cartel de Policenauts (el señor del mundo distorsion, el del otro lado)
         [28, 7, :GOLURK]],          # 19 Kunio Takabe: los superordenadores del laboratorio, al este (el autómata)
  94 => [[2, 9, :FRILLISH],          # 20 Yuji Korekado: los urinarios del aseo de caballeros (Frillish macho, el azul)
         [27, 5, :FROSLASS]],        # 21 Yukiko Kaneda: el espejo del aseo de señoras (la yuki-onna; Yukiko)
  97 => [[9, 8, :CHANDELURE]],       # 22 Hideki Sasaki: los retratos de la pared del despacho del Comandante
  98 => [[18, 69, :DUSKULL],         # 23 Yoriko Shimizu: la pared de la entrada de la cueva
         [13, 61, :CURSOLA]],        # 24 Shiro Mukaide: el charco, contra la pared de la primera sala
  99 => [[13, 35, :SHUPPET],         # 26 Ikuya Nakamura: la sangre de Meryl (Shuppet acude al rencor)
         [7, 5, :DECIDUEYE]],        # 27 Yoji Shinkawa (artista): el escondite de Sniper Wolf (el arquero francotirador)
  100 => [[5, 21, :COFAGRIGUS],      # 28 Shigeo Okajima: el cuerpo del Jefe DARPA de verdad, en la celda (el sarcofago)
          [7, 4, :ROTOM]]            # 29 Makoto Sonoyama: la maquina de tortura, por detras (Rotom, la electricidad)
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
