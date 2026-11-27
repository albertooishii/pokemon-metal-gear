# Los fantasmas de las fotos (MGS1: 42 caras del equipo de Konami que solo salen en las fotos de la Camara, en sitios concretos; lista y
# sitios de las guias: https://samurai-gamers.com/metal-gear-solid/all-ghost-photo-locations-mgs1/). Aqui, en su mismo sitio, un Pokemon
# fantasma (de cualquier generacion: el que mejor pega con esa persona o con lo que paso alli), con un evento sin dibujo
# "Fantasma(ESPECIE)" que solo se ve en las fotos (MGPhoto, objetos.rb). Los de los mapas que aun no existen, en docs/fantasmas.md
# (pendientes). Los anaden build_blocks_map y tools/dock.rb al montar cada mapa (with_ghosts), desde el evento GHOST_ID0.
require_relative "evlib"
GHOSTS = {                           # (solo formas basicas, sin legendarios: es lo que hay a esas alturas de la historia)
  76 => [[29, 37, :MISDREAVUS]],     # 1 Kazuki Muraoka (compositor y sonido): entre los tubos del sureste del Muelle; sus chillidos
  77 => [[40, 45, :YAMASK_1],        # 2 Tomokazu Fukushima (guionista, los dialogos del codec): el mar, al sur; la tablilla escrita
         [34, 6, :LITWICK],          # 3 Takanari Ishiyama (compositor): el foco de la fachada (la vela)
         [12, 6, :SHUPPET],          # 4 Nobumitsu Tanaka: la pared, encima del conducto de abajo (cuelga de los aleros)
         [38, 9, :SABLEYE]],         # 5 Kenichiro Shigeno: bajo la escalera, con la camara encima (ojos de gema, como un objetivo)
  82 => [[35, 8, :PUMPKABOO]],       # 6 Ryoko Yoshimura: la Racion del final sin salida del conducto del 2F (la comida)
  78 => [[15, 12, :DRIFLOON]],       # 7 Atsuko Ito: el ascensor del Hangar, su pared del fondo (el globo que sube)
  86 => [[13, 5, :YAMASK],           # 8 Takashi Kitao: el falso Jefe DARPA (Decoy Octopus, el de las caras de otros: la mascara de Yamask)
         [18, 12, :SHEDINJA]],       # 9 Yoshiteru Kobayashi: el guardia que Meryl deja en paños menores (la muda vacia)
  89 => [[19, 6, :GIMMIGHOUL],       # 10 Kohei Onoda: la columna a la que Ocelot ato a Baker (el cofre: lo que Baker escondio)
         [21, 3, :DUSKULL],          # 11 Nobuyoshi Nishimura: el cuerpo de Baker (su linea lleva las almas al mas alla)
         [42, 11, :MISDREAVUS]],     # 25 Ryoji Makimura (efectos de sonido): la pared de abajo de la armeria de la Camara (sus chillidos)
  91 => [[32, 42, :BRAMBLIN],        # 12 Masayuki Kobayashi: la roca del norte de las dos del sureste del Canon (rueda con el viento)
         [32, 11, :GOLETT]],         # 13 Shigehisa Kozyou: los tubos de acero del noreste (el automata)
  92 => [[5, 22, :GASTLY],           # 14 Shinji Yamashita: la punta de la cabeza nuclear de la izquierda (el gas toxico)
         [9, 10, :DRIFLOON]],        # 15 Ikuzo Fujimura: el ascensor del almacen, arriba a la izquierda (el globo que sube)
  95 => [[30, 33, :GASTLY],          # 16 Daizo Shikama: el pasillo del gas (Gastly es gas venenoso)
         [53, 22, :HONEDGE]],        # 17 Yoshikazu Matsuhana: el pasillo de los soldados muertos por la espada del Ninja
  96 => [[12, 1, :MIMIKYU],          # 18 Hideo Kojima (director): el cartel de Policenauts (el disfraz, el cine)
         [28, 7, :ROTOM]],           # 19 Kunio Takabe: los superordenadores del laboratorio, al este (se mete en los aparatos)
  94 => [[2, 9, :FRILLISH],          # 20 Yuji Korekado: los urinarios del aseo de caballeros (Frillish macho, el azul)
         [27, 5, :FRILLISH_female]], # 21 Yukiko Kaneda: el espejo del aseo de señoras (Frillish hembra, la rosa)
  97 => [[9, 8, :SINISTEA]],         # 22 Hideki Sasaki: los retratos del despacho del Comandante (la taza antigua de un despacho de lujo)
  98 => [[18, 69, :SABLEYE],         # 23 Yoriko Shimizu: la pared de la entrada de la cueva (vive en las cuevas)
         [13, 61, :CORSOLA_1]],      # 24 Shiro Mukaide: el charco, contra la pared de la primera sala (el coral)
  99 => [[13, 35, :SHUPPET],         # 26 Ikuya Nakamura: la sangre de Meryl (Shuppet acude al rencor)
         [7, 5, :GREAVARD]],         # 27 Yoji Shinkawa (artista): el escondite de Sniper Wolf (el perro fantasma)
  100 => [[5, 21, :YAMASK],          # 28 Shigeo Okajima: el cuerpo del Jefe DARPA de verdad, en la celda (la mascara del muerto)
          [7, 4, :ROTOM]],           # 29 Makoto Sonoyama: la maquina de tortura, por detras (Rotom, la electricidad)
  103 => [[17, 22, :PHANTUMP]],       # 30 Kumi Sato: la columna partida por los misiles del Hind (el tocon: lo que queda)
  104 => [[3, 78, :DUSKULL]],        # 31 Scott Dolph: la pasarela, tras el rapel: a lo oscuro, entre los barrotes
  110 => [[20, 13, :LITWICK]],       # 32 Takashi Kinbara: la puerta del alto horno, lo alto de su escalera en MGS1 (la llama del horno)
  115 => [[26, 5, :DRIFLOON],        # 33 Motoyuki Yoshioka (productor): el andamio junto al ascensor, la pared oeste (aqui, en el rellano de la
                                     #   escalera de la pasarela de arriba a la derecha, junto al montacargas; el globo que sube, como en los demas ascensores)
          [38, 14, :SINISTEA]],      # 34 Hiroyuki Togo (compositor): la sala de las tuberias de vapor, la pared del norte (el vapor de su te)
  117 => [[12, 4, :DREEPY]],         # 35 Satoshi Hirano: el montacargas, arriba: el hueco del norte, hacia abajo (cae en picado)
  119 => [[33, 18, :GOLETT]],        # 36 Motosada Mori (asesor militar): el montacargas, en medio: la pared del sur (el soldado de barro)
  120 => [[6, 1, :ROTOM]],           # 37 Kazunobu Uehara (programador): el montacargas, abajo: las luces del techo (la electricidad)
  122 => [[23, 18, :MIMIKYU],        # 38 So Toyota: el almacen frigorifico, el monton de contenedores del medio (escondido bajo su disfraz)
          [18, 4, :FRILLISH]],       # 39 Yutaka Negishi: el almacen frigorifico, al norte, junto a la puerta 7 (en MGS1, el chorro de agua de la
  #                                    sala del norte: Frillish, el fantasma del agua)
  128 => [[21, 18, :ROTOM]],         # 41 Ichiro Kutome: la sala de control de REX, la cristalera de detras de los portatiles PAL (los aparatos)
  130 => [[9, 11, :DREEPY],          # 40 Mineshi Kimura: la punta del canon de railes de REX (Dragapult dispara a los Dreepy como proyectiles)
          [16, 27, :SPIRITOMB]]      # 42 Takashi Mizutani: los bidones de PELIGRO del hangar de REX (lo que no conviene destapar)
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
