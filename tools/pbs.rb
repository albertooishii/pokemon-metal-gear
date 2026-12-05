# Aplica todos los cambios de PBS del juego partiendo de tools/orig/. Uso: ruby tools/pbs.rb
O = "tools/orig"; P = "game/PBS"
def rd(f) = File.read("#{O}/#{f}", encoding: "UTF-8")
def wr(f, s) = File.binwrite("#{P}/#{f}", s)
def add(s, block) = s.sub(/\r?\n?\z/, "\r\n") + "#-------------------------------\r\n" + block.gsub(/\r?\n/, "\r\n")

md = rd("metadata.txt").sub("Home = 3,7,5,8", "Home = 76,8,44,8").sub("StorageCreator = Bill", "StorageCreator = Mei Ling")   # (ella guarda los datos:
                                                                                                                             #   tambien a los Pokemon)
md = md.sub("WildBattleBGM = Battle wild", "WildBattleBGM = Combate salvaje")   # "Ninja Mode" de MGS VR Missions (MIDI de fans, tools/mid_src/Ninja_Mode.mid)
md = md.sub("TrainerType = POKEMONTRAINER_Red", "TrainerType = SNAKE").sub("WalkCharset = trainer_POKEMONTRAINER_Red", "WalkCharset = snake_walk").sub("RunCharset = boy_run", "RunCharset = snake_crouch")
md = md.sub("SurfCharset = boy_surf", "SurfCharset = snake_walk").sub("DiveCharset = boy_surf", "DiveCharset = snake_walk")   # (surfeando, Snake de pie
#                                                                                 sobre el Pokemon de agua que lo lleva: surf.rb)
wr("metadata.txt", md)

wr("map_metadata.txt", add(rd("map_metadata.txt"), <<~T))
  [076]   # Shadow Moses Dock
  Name = Muelle de Shadow Moses
  Outdoor = false
  ShowArea = true
  BattleBack = dock
  MapPosition = 0,13,12
  #-------------------------------
  [077]   # Shadow Moses Heliport
  Name = Helipuerto de Shadow Moses
  Outdoor = true
  ShowArea = true
  Weather = MGColdSnow,100
  BattleBack = heliport
  MapPosition = 0,13,11
  #-------------------------------
  [080]   # Heliport Store
  Name = Almacén del helipuerto
  Outdoor = false
  ShowArea = false
  MapPosition = 0,13,11
  #-------------------------------
  [079]   # Heliport Truck
  Name = Camión del helipuerto
  Outdoor = false
  ShowArea = false
  MapPosition = 0,13,11
  #-------------------------------
  [081]   # Heliport Medical Tent
  Name = Carpa médica
  Outdoor = false
  ShowArea = false
  MapPosition = 0,13,11
  #-------------------------------
  [082]   # Heliport Duct Up
  Name = Conducto de ventilación
  Outdoor = false
  ShowArea = true
  BattleBack = duct
  DarkMap = true
  MapPosition = 0,13,11
  #-------------------------------
  [083]   # Heliport Duct Low
  Name = Conducto de ventilación
  Outdoor = false
  ShowArea = true
  BattleBack = duct
  DarkMap = true
  MapPosition = 0,13,11
  #-------------------------------
  [078]   # Tank Hangar
  Name = Hangar de tanques
  Outdoor = false
  ShowArea = true
  BattleBack = hangar
  MapPosition = 0,13,10
  #-------------------------------
  [086]   # Basement B1
  Name = Sótano B1
  Outdoor = false
  ShowArea = true
  BattleBack = b1
  MapPosition = 0,13,10
  #-------------------------------
  [087]   # Basement B1 Duct
  Name = Conducto de ventilación
  Outdoor = false
  ShowArea = true
  BattleBack = duct
  DarkMap = true
  MapPosition = 0,13,10
  #-------------------------------
  [088]   # Basement B2 (Armory)
  Name = Armería
  Outdoor = false
  ShowArea = true
  BattleBack = b2
  MapPosition = 0,13,10
  #-------------------------------
  [089]   # Basement B2 South
  Name = Armería Sur
  Outdoor = false
  ShowArea = true
  BattleBack = b2
  MapPosition = 0,13,10
  #-------------------------------
  [090]   # Cargo Door
  Name = Puerta de carga
  Outdoor = false
  ShowArea = true
  BattleBack = hangar
  MapPosition = 0,13,10
  #-------------------------------
  [091]   # Shadow Moses Canyon
  Name = Cañón
  Outdoor = true
  ShowArea = true
  Weather = Snow,100
  BattleBack = heliport
  MapPosition = 0,13,9
  #-------------------------------
  [092]   # Nuke Storage 1F
  Name = Almacén de cabezas nucleares
  Outdoor = false
  ShowArea = true
  BattleBack = hangar
  MapPosition = 0,13,8
  #-------------------------------
  [093]   # Nuke Storage Truck
  Name = Camión del almacén
  Outdoor = false
  ShowArea = false
  MapPosition = 0,13,8
  #-------------------------------
  [095]   # Nuke Storage B2
  Name = Almacén de cabezas nucleares, B2
  Outdoor = false
  ShowArea = true
  BattleBack = oficina                       # (el de oficina, como el B1 y el laboratorio de Otacon: el autor)
  Flags = Magnetic
  MapPosition = 0,13,8
  #-------------------------------
  [097]   # Commander Room
  Name = Sala del Comandante
  Outdoor = false
  ShowArea = true
  BattleBack = comandante
  MapPosition = 0,13,8
  #-------------------------------
  [098]   # Cave
  Name = Cueva
  Outdoor = false
  ShowArea = true
  DarkMap = true
  BattleBack = cueva
  MapPosition = 0,13,7
  #-------------------------------
  [099]   # Underground Passage
  Name = Pasillo subterráneo
  Outdoor = true
  ShowArea = true
  Weather = MGColdWind,100
  BattleBack = heliport
  MapPosition = 0,13,6
  #-------------------------------
  [101]   # Comm Tower A
  Name = Torre de comunicaciones A
  Outdoor = false
  ShowArea = true
  BattleBack = torre
  MapPosition = 0,13,6
  #-------------------------------
  [102]   # Comm Tower A Stairs
  Name = Torre de comunicaciones A
  Outdoor = false
  ShowArea = false
  BattleBack = torre
  MapPosition = 0,13,6
  #-------------------------------
  [103]   # Comm Tower A Roof
  Name = Torre de comunicaciones A
  Outdoor = true
  ShowArea = true
  Weather = MGColdSnow,100
  BattleBack = heliport
  MapPosition = 0,13,6
  #-------------------------------
  [104]   # Comm Tower A Wall (la fachada del rapel y la pasarela que rodea la Torre B)
  Name = Pasarela entre torres
  Outdoor = true
  ShowArea = true
  Weather = MGColdSnow,100
  BattleBack = torre
  MapPosition = 0,13,6
  #-------------------------------
  [105]   # Comm Tower B
  Name = Torre de comunicaciones B
  Outdoor = false
  ShowArea = true
  BattleBack = torre
  MapPosition = 0,12,6
  #-------------------------------
  [106]   # Comm Tower B Stairs
  Name = Torre de comunicaciones B
  Outdoor = false
  ShowArea = false
  BattleBack = torre
  MapPosition = 0,12,6
  #-------------------------------
  [107]   # Comm Tower B Medical Tent
  Name = Carpa médica
  Outdoor = false
  ShowArea = false
  MapPosition = 0,12,6
  #-------------------------------
  [108]   # Comm Tower B Base (sin luz: la oscuridad de la Cueva)
  Name = Torre de comunicaciones B
  Outdoor = false
  ShowArea = true
  DarkMap = true
  BattleBack = torre
  MapPosition = 0,12,6
  #-------------------------------
  [109]   # Comm Tower B Passage (el pasillo al campo nevado, sin luz)
  Name = Torre de comunicaciones B
  Outdoor = false
  ShowArea = false
  DarkMap = true
  BattleBack = torre
  MapPosition = 0,12,6
  #-------------------------------
  [110]   # Snowfield (el campo nevado: fuera, de noche, con la nieve y el viento helado)
  Name = Campo nevado
  Outdoor = true
  ShowArea = true
  Weather = MGColdSnow,100
  BattleBack = campo
  MapPosition = 0,12,5
  #-------------------------------
  [111]   # Snowfield Hut A (una caseta por dentro)
  Name = Campo nevado
  Outdoor = false
  ShowArea = false
  BattleBack = hangar
  MapPosition = 0,12,5
  #-------------------------------
  [112]   # Snowfield Hut B (una caseta por dentro)
  Name = Campo nevado
  Outdoor = false
  ShowArea = false
  BattleBack = hangar
  MapPosition = 0,12,5
  #-------------------------------
  [113]   # Snowfield Hut C (una caseta por dentro)
  Name = Campo nevado
  Outdoor = false
  ShowArea = false
  BattleBack = hangar
  MapPosition = 0,12,5
  #-------------------------------
  [114]   # Snowfield Hut D (una caseta por dentro)
  Name = Campo nevado
  Outdoor = false
  ShowArea = false
  BattleBack = hangar
  MapPosition = 0,12,5
  #-------------------------------
  [134]   # Snowfield Hut E (el edificio de nivel 6 del norte, a la derecha, por dentro)
  Name = Campo nevado
  Outdoor = false
  ShowArea = false
  BattleBack = hangar
  MapPosition = 0,12,5
  #-------------------------------
  [135]   # Snowfield Hut F (el edificio de nivel 7 del norte, en medio, por dentro)
  Name = Campo nevado
  Outdoor = false
  ShowArea = false
  BattleBack = hangar
  MapPosition = 0,12,5
  #-------------------------------
  [115]   # Blast Furnace (el alto horno; su fondo de combate, el fondo 2 y la base 1 de Gemini: work/gemini/gen_fondo_horno.sh)
  Name = Alto horno
  Outdoor = false
  ShowArea = true
  Weather = MGHeat,100
  BattleBack = horno
  MapPosition = 0,12,4
  #-------------------------------
  [116]   # Blast Furnace Stairs (el pasillo de escaleras de su entrada)
  Name = Alto horno
  Outdoor = false
  ShowArea = false
  BattleBack = horno
  MapPosition = 0,12,4
  #-------------------------------
  [117]   # Cargo Elevator (el montacargas, piso 1: la sala en U del ascensor 1; su fondo de combate, de Gemini: work/gemini/gen_fondo_montacargas.sh)
  Name = Montacargas
  Outdoor = false
  ShowArea = true
  BattleBack = montacargas
  SnapEdges = true
  MapPosition = 0,12,4
  #-------------------------------
  [118]   # Cargo Elevator Shaft (la bajada: la plataforma en medio del pozo)
  Name = Montacargas
  Outdoor = false
  ShowArea = false
  BattleBack = montacargas
  SnapEdges = true
  MapPosition = 0,12,4
  #-------------------------------
  [119]   # Cargo Elevator Stop (piso 2: el punto de parada entre los dos ascensores)
  Name = Montacargas
  Outdoor = false
  ShowArea = false
  BattleBack = montacargas
  SnapEdges = true
  MapPosition = 0,12,4
  #-------------------------------
  [120]   # Cargo Elevator Bottom (piso 3: escarchado, con la puerta al almacen de Raven; frio: la bruma del Pasillo, el autor)
  Name = Montacargas
  Outdoor = false
  ShowArea = false
  Weather = MGColdWind,100
  BattleBack = montacargas
  SnapEdges = true
  MapPosition = 0,12,4
  #-------------------------------
  [121]   # Cargo Elevator Medical Tent (la carpa del descanso de antes de Raven, por dentro: la de la Torre B)
  Name = Carpa médica
  Outdoor = false
  ShowArea = false
  MapPosition = 0,12,4
  #-------------------------------
  [122]   # Cold Storage (el almacen frigorifico de Vulcan Raven: tools/almacen_raven.rb; frio: la bruma del Pasillo; su fondo de combate, de Gemini: work/gemini/gen_fondo_frigorifico.sh)
  Name = Almacén frigorífico
  Outdoor = false
  ShowArea = true
  Weather = MGColdWind,100
  BattleBack = frigorifico
  SnapEdges = true
  MapPosition = 0,12,4
  #-------------------------------
  [131]   # Sewer Medical Tent (la carpa del descanso del Pasaje subterraneo, antes de REX: tools/pasaje.rb)
  Name = Carpa médica
  Outdoor = false
  ShowArea = false
  MapPosition = 0,12,4
  #-------------------------------
  [124]   # Sewer Passage (el Pasaje subterraneo, del almacen de Raven a la base: tools/pasaje.rb; su fondo de combate, el del montacargas)
  Name = Pasaje subterráneo
  Outdoor = false
  ShowArea = true
  BattleBack = montacargas
  SnapEdges = true
  MapPosition = 0,12,4
  #-------------------------------
  [125]   # REX Corridor (el pasillo largo de la base, unido sin carga con ella: tools/base.rb)
  Name = Base subterránea
  Outdoor = false
  ShowArea = true
  BattleBack = montacargas
  MapPosition = 0,12,4
  #-------------------------------
  [126]   # REX Base (la planta baja de la base de mantenimiento de REX: tools/base.rb; el mismo nombre que su pasillo: al pasar, no sale otra vez)
  Name = Base subterránea
  Outdoor = false
  ShowArea = true
  BattleBack = montacargas
  MapPosition = 0,12,4
  #-------------------------------
  [127]   # REX Scaffold (el nivel medio de la base de REX, por la escalerilla: tools/base.rb)
  Name = Base subterránea
  Outdoor = false
  ShowArea = false
  BattleBack = montacargas
  MapPosition = 0,12,4
  #-------------------------------
  [128]   # REX Catwalks (el nivel de arriba de la base de REX, por las escalerillas: tools/base.rb)
  Name = Base subterránea
  Outdoor = false
  ShowArea = false
  BattleBack = montacargas
  MapPosition = 0,12,4
  #-------------------------------
  [123]   # Secret Lab (el laboratorio secreto de Mew, tras la puerta de nivel 7 de la Cueva: tools/lab_secreto.rb; su fondo de combate, de Gemini: work/gemini/gen_fondo_lab.sh)
  Name = Laboratorio secreto
  Outdoor = false
  ShowArea = true
  BattleBack = lab
  MapPosition = 0,12,4
  #-------------------------------
  [129]   # Mew Lake Forest (el bosque de los lagos de la vision de Mew, 1968: solo en el recuerdo, tools/bosque_mew.rb)
  Name = Bosque de los Lagos
  Outdoor = false
  ShowArea = false
  BattleBack = forest
  MapPosition = 0,12,4
  #-------------------------------
  [132]   # Escape Tunnel (el tunel de escape tras Liquid: tools/escape.rb)
  Name = Túnel de escape
  Outdoor = false
  ShowArea = true
  BattleBack = tunel
  MapPosition = 0,12,4
  #-------------------------------
  [133]   # Escape Exit (el exterior al amanecer y los dos finales: tools/escape.rb)
  Name = Exterior de Shadow Moses
  Outdoor = true
  ShowArea = true
  BattleBack = campo
  Weather = MGColdSnow,100                    # (noche fria, como los demas exteriores: nieve, frio y el vaho de Snake)
  MapPosition = 0,12,4
  #-------------------------------
  [136]   # Snow Slope (la ladera del trineo, unida sin carga por debajo de la llanura de la salida: tools/ladera.rb)
  Name = Exterior de Shadow Moses
  Outdoor = true
  BattleBack = campo
  Weather = MGColdSnow,100
  MapPosition = 0,12,4
  #-------------------------------
  [142]   # Akun Medical Tent (la carpa medica de la unidad en la costa de la isla Akun, como las demas: tools/costa.rb)
  Name = Carpa médica
  Outdoor = false
  ShowArea = false
  #-------------------------------
  [143]   # Akun Slopes Medical Tent (la carpa medica del campamento de la unidad en las laderas: tools/laderas.rb)
  Name = Carpa médica
  Outdoor = false
  ShowArea = false
  #-------------------------------
  [144]   # Akun Slopes Command Tent (la carpa de mando del General Hardwick, en el campamento de las laderas: tools/carpas_unidad_events.rb)
  Name = Carpa de mando
  Outdoor = false
  ShowArea = false
  #-------------------------------
  [145]   # Akun Slopes Barracks (el barracon de la unidad, en el campamento de las laderas: tools/carpas_unidad_events.rb)
  Name = Barracón
  Outdoor = false
  ShowArea = false
  #-------------------------------
  [137]   # Akun Island Coast (posjuego: la isla de Mewtwo, piso 1, tools/costa.rb; su fondo de combate propio, por hacer: de momento, el del Muelle)
  Name = Isla Akun: costa
  Outdoor = true
  ShowArea = true
  BattleBack = costa
  #-------------------------------
  [138]   # Akun Island Forest (posjuego: la isla de Mewtwo, piso 2, tools/bosque.rb; su fondo de combate propio, por hacer: de momento, el de bosque)
  Name = Isla Akun: bosque
  Outdoor = true
  ShowArea = true
  BattleBack = bosque
  Flags = MossRock
  #-------------------------------
  [139]   # Akun Island Lava Tunnels (posjuego: la isla de Mewtwo, piso 3, tools/tuneles.rb; su fondo de combate, el de lava: work/gemini/gen_fondo_tuneles.sh)
  Name = Isla Akun: túneles de lava
  ShowArea = true
  BattleBack = tuneles
  Weather = MGHeat,100                       # (el calor de la lava: el tono y las ascuas del alto horno, calor_horno.rb)
  #-------------------------------
  [140]   # Akun Island Slopes (posjuego: la isla de Mewtwo, piso 4, tools/laderas.rb; su fondo de combate, el del campo nevado: el autor)
  Name = Isla Akun: laderas altas
  Outdoor = true
  ShowArea = true
  Weather = MGColdSnow,100
  BattleBack = campo
  Flags = IceRock
  #-------------------------------
  [141]   # Akun Island Crater (posjuego: la isla de Mewtwo, piso 5, la cima, tools/crater.rb; su fondo de combate, el de lava de los tuneles)
  Name = Isla Akun: cráter
  Outdoor = true
  ShowArea = true
  BattleBack = crater
  Weather = MGColdWind,100                   # (la cima: el viento helado y su bruma, sin nevar; el vaho de Snake)
  #-------------------------------
  [153]   # Zapdos Lair (posjuego, la isla Akun: la guarida de Zapdos, la de cristales, tools/guaridas.rb)
  Name = Guarida de Zapdos
  Outdoor = false
  ShowArea = true
  BattleBack = crater                          # (su fondo de combate, uno de la isla: el autor)
  #-------------------------------
  [154]   # Ho-Oh Lair (posjuego, la isla Akun: la guarida de Ho-Oh, el santuario con las piezas de la torre de Vitro, tools/guaridas.rb)
  Name = Guarida de Ho-Oh
  Outdoor = false
  ShowArea = true
  BattleBack = crater                          # (su fondo de combate, uno de la isla: el autor)
  #-------------------------------
  [155]   # Lugia Lair (posjuego, la isla Akun: la guarida de Lugia, la de agua, tools/guaridas.rb)
  Name = Guarida de Lugia
  Outdoor = false
  ShowArea = true
  BattleBack = costa                          # (su fondo de combate, uno de la isla: el autor)
  #-------------------------------
  [156]   # Celebi Lair (posjuego, la isla Akun: la guarida de Celebi, la natural, tools/guaridas.rb)
  Name = Guarida de Celebi
  Outdoor = false
  ShowArea = true
  BattleBack = bosque                          # (su fondo de combate, uno de la isla: el autor)
  #-------------------------------
  [157]   # Moltres Lair (posjuego, la isla Akun: la guarida de Moltres, la de lava, tools/guaridas.rb)
  Name = Guarida de Moltres
  Outdoor = false
  ShowArea = true
  BattleBack = tuneles                          # (su fondo de combate, uno de la isla: el autor)
  Weather = MGHeat,100                       # (el calor: su tono y las ascuas que suben de la lava, calor_horno.rb)
  #-------------------------------
  [158]   # Articuno Lair (posjuego, la isla Akun: la guarida de Articuno, la de hielo, tools/guaridas.rb)
  Name = Guarida de Articuno
  Outdoor = false
  ShowArea = true
  BattleBack = cueva                          # (su fondo de combate, uno de la isla: el autor)
  Weather = MGColdSnow,100                   # (la nevada con viento y el vaho de Snake)
  #-------------------------------
  [152]   # VR Missions Summit (posjuego: la cima de Rojo, el ultimo piso de las VR Missions, tools/cima.rb)
  Name = VR Missions
  Outdoor = false
  ShowArea = false
  Weather = MGColdWind,100                   # (el viento helado y su bruma (el autor); sin el tono del reloj: es la VR)
  BattleBack = cima                          # (su fondo de combate: Gemini, work/gemini/fondo_cima/2 y base_cima/2, el autor)
  #-------------------------------
  [151]   # VR Missions Room (posjuego: la sala de combate de las VR Missions, tools/vr.rb)
  Name = VR Missions
  Outdoor = false
  ShowArea = false
  BattleBack = vr                            # (su fondo de combate: redibujado en pixeles desde el de Gemini, tools/battle/fondo_vr.py; el autor)
T

# El mapa de la region de Shadow Moses (tools/mapa_region.py: el dibujo y las casillas de cada sitio, work/blocks/region_points.json): sus
# puntos (las zonas, con su viaje rapido del posjuego: donde se llega a ellas desde la anterior; las salas y la ruta de escape, solo con
# nombre, salvo el laboratorio de Otacon, que tambien se vuela) y, en cada mapa, su casilla (MapPosition: el mapa del juego y la Pokedex marcan donde estas)
require "json"
RG = JSON.parse(File.read("work/blocks/region_points.json"))
FLY = { "muelle" => [76, 8, 44], "heli" => [77, 19, 46], "hangar" => [78, 26, 21], "canon" => [91, 23, 56], "almacen" => [92, 33, 39],
        "cueva" => [98, 17, 70], "pasillo" => [99, 13, 49], "torreA" => [101, 18, 16], "torreB" => [105, 18, 16], "campo" => [110, 37, 40],
        "horno" => [115, 18, 32], "monta" => [117, 12, 17], "raven" => [122, 23, 30], "pasaje" => [124, 6, 32], "base" => [125, 4, 28],
        "rex" => [130, 16, 18],                                          # (la ruta de escape y el exterior, solo con nombre: no se vuela)
        "akun" => [137, 37, 18],                                         # (la isla Akun: a la costa; sale tras la llamada del Coronel, MGFulton.explain)
        "lab" => [96, 3, 16] }                                           # (y el laboratorio de Otacon, una sala: en el felpudo de su entrada; su
#                                                                          Liga y el petate, en el posjuego: el autor)
SPOT_MAPS = { "muelle" => [76], "heli" => [77, 79, 80, 81, 82, 83], "hangar" => [78, 90], "celda" => [86, 87, 88, 89, 100], "canon" => [91],
              "almacen" => [92, 94, 95], "lab" => [96], "comandante" => [97], "cueva" => [98], "secreto" => [123, 129], "pasillo" => [99],
              "torreA" => [101, 102, 103, 104], "torreB" => [105, 106, 107, 108, 109], "campo" => [110, 111, 112, 113, 114, 134, 135],
              "horno" => [115, 116], "monta" => [117, 118, 119, 120, 121], "raven" => [122], "pasaje" => [124, 131], "base" => [125, 126, 127, 128],
              "rex" => [130], "escape" => [132], "salida" => [133],
              "akun" => [137, 138, 139, 140, 141, 142, 143, 144, 145] }
NO_METADATA = { 94 => "Almacén de cabezas nucleares", 96 => "Laboratorio de Otacon", 100 => "Sala de tortura", 130 => "Hangar de REX" }   # (no tenian)
pts = RG["zones"].map { |k, (x, y, name)| "Point = #{x},#{y},#{name}" + (FLY[k] ? ",,#{FLY[k].join(",")}" : "") } +
      RG["rooms"].map { |k, (x, y, name)| "Point = #{x},#{y},#{name}" + (FLY[k] ? ",,#{FLY[k].join(",")}" : "") } + RG["road"].map { |x, y| "Point = #{x},#{y},Ruta de escape" }
wr("town_map.txt", ["# Shadow Moses (tools/pbs.rb, de tools/mapa_region.py)", "#-------------------------------", "[0]", "Name = Shadow Moses",
                    "Filename = mapRegion0.png", *pts].join("\r\n") + "\r\n")
# la Pokedex de Shadow Moses (el autor, 30-nov-2026: docs/pokedex.md), la unica regional: tools/pokedex.txt, en su orden
DEX = File.readlines("tools/pokedex.txt", chomp: true).reject { |l| l.empty? || l.start_with?("#") }
wr("regional_dexes.txt", ["# La Pokedex de Shadow Moses (tools/pbs.rb, de tools/pokedex.txt)", "#-------------------------------", "[0]",
                          *DEX.each_slice(10).map { |l| l.join(",") }].join("\r\n") + "\r\n")
mm = File.read("#{P}/map_metadata.txt", encoding: "UTF-8")
SPOT_MAPS.each do |k, maps|
  x, y = (RG["zones"][k] || RG["rooms"][k]).first(2)
  maps.each do |id|
    re = /^\[0*#{id}\][^\r\n]*\r?\n(?:(?!\[|#---)[^\r\n]*\r?\n)*/
    if (blk = mm[re])
      nb = blk =~ /^\s*MapPosition = / ? blk.sub(/^(\s*)MapPosition = [^\r\n]*/, "\\1MapPosition = 0,#{x},#{y}") : blk.sub(/\r?\n\z/, "\r\nMapPosition = 0,#{x},#{y}\r\n")
      mm = mm.sub(blk, nb)
    else
      mm = add(mm, "[#{format("%03d", id)}]   # (#{NO_METADATA.fetch(id)})\nName = #{NO_METADATA[id]}\nOutdoor = false\nShowArea = false\nMapPosition = 0,#{x},#{y}\n")
    end
  end
end
# fondos de combate de los mapas sin metadatos propios: las oficinas del B1 del almacen (Oscar y Xray) y el laboratorio de Otacon (el
# Ninja), el de oficina (work/gemini/gen_fondo_oficina.sh: el 5, con la base 1; el autor)
{ 94 => "oficina", 96 => "oficina" }.each do |id, bb|
  blk = mm[/^\[0*#{id}\][^\r\n]*\r?\n(?:(?!\[|#---)[^\r\n]*\r?\n)*/] or next
  nb = blk =~ /^\s*BattleBack = / ? blk.sub(/^(\s*)BattleBack = [^\r\n]*/, "\\1BattleBack = #{bb}") : blk.sub(/\r?\n\z/, "\r\nBattleBack = #{bb}\r\n")
  mm = mm.sub(blk, nb)
end
wr("map_metadata.txt", mm)

# Los entrenadores de las VR Missions (vr.rb): los campeones y quienes los vencieron, y las leyendas; sus sprites, Trainers/VR_*.png y
# Characters/trainer_VR_*.png. Cada uno, con su cancion de combate (las de Pokemon Anil que eligio el autor) en cuanto este en
# game/Audio/BGM; mientras no, la de campeon de Essentials.
VR_TYPES = [%w[VR_AZUL Campeón Male], %w[VR_VERDE Leyenda Female], %w[VR_LANCE Campeón Male], %w[VR_ECO Leyenda Male],
            %w[VR_KRIS Leyenda Female], %w[VR_MAXIMO Campeón Male], %w[VR_PLUBIO Campeón Male], %w[VR_BRUNO Leyenda Male],
            %w[VR_AURA Leyenda Female], %w[VR_CINTIA Campeona Female], %w[VR_MIRTO Campeón Male], %w[VR_HILBERT Leyenda Male],
            %w[VR_HILDA Leyenda Female], %w[VR_N Leyenda Male], %w[VR_IRIS Campeona Female], %w[VR_NATE Leyenda Male],
            %w[VR_ROSA Leyenda Female], ["VR_GIOVANNI", "Jefe Rocket", "Male"], %w[VR_OAK Profesor Male], %w[VR_ROJO Leyenda Male]]
VR_MUSIC = { "VR_AZUL" => "Campeon Azul", "VR_OAK" => "Campeon Azul", "VR_VERDE" => "Entrenador", "VR_ROJO" => "CombateContraFinal",
             "VR_LANCE" => "BatallaCampeon", "VR_ECO" => "Battle! (Bosses Johto)", "VR_KRIS" => "Battle! (Bosses Johto)",
             "VR_MAXIMO" => "CombateMaximo", "VR_PLUBIO" => "CombateHoenn", "VR_BRUNO" => "CombateRival",
             "VR_AURA" => "CombateRival", "VR_CINTIA" => "CombateCintia", "VR_MIRTO" => "CombateMirto",
             "VR_HILBERT" => "Battle! (Gym Leader Unova)", "VR_HILDA" => "Battle! (Gym Leader Unova)",
             "VR_N" => "CombateN", "VR_IRIS" => "Battle! (Champion Unova 2)", "VR_NATE" => "Battle! (Gym Leader Unova)",
             "VR_ROSA" => "Battle! (Gym Leader Unova)", "VR_GIOVANNI" => "CombateGiovanni" }
vr_types = VR_TYPES.map do |t, n, g|
  m = VR_MUSIC[t]; m = "Battle Champion" if !m || !File.exist?("game/Audio/BGM/#{m}.ogg")
  "#-------------------------------\n[#{t}]\nName = #{n}\nGender = #{g}\nBaseMoney = 100\nBattleBGM = #{m}\nVictoryBGM = Battle victory leader\n"
end.join.chomp
wr("trainer_types.txt", add(rd("trainer_types.txt"), <<~T))
  [SNAKE]
  Name = Agente
  Gender = Male
  BaseMoney = 60
  #-------------------------------
  [GENOMESOLDIER]
  Name = Soldado Genoma
  Gender = Male
  BaseMoney = 40
  BattleBGM = Combate Genoma
  #-------------------------------
  [UNIDAD]
  Name = Soldado de la Unidad
  Gender = Male
  BaseMoney = 80
  BattleBGM = Combate Genoma
  #-------------------------------
  [JEFEUNIDAD]
  Name = General
  Gender = Male
  BaseMoney = 120
  BattleBGM = Combate jefe
  #{vr_types}
  #-------------------------------
  [MERYL]
  Name = Mujer
  Gender = Female
  BaseMoney = 0
  #-------------------------------
  [OTACON]
  Name = Ingeniero
  Gender = Male
  BaseMoney = 0
  #-------------------------------
  [OCELOT]
  Name = Revolver
  Gender = Male
  BaseMoney = 100
  BattleBGM = Combate jefe
  #-------------------------------
  [RAVEN]
  Name = Vulcan
  Gender = Male
  BaseMoney = 100
  BattleBGM = Combate jefe
  #-------------------------------
  [NINJA]
  Name = Cyborg
  Gender = Male
  BaseMoney = 100
  BattleBGM = Combate jefe
  #-------------------------------
  [PSYCHOMANTIS]
  Name = Psycho
  Gender = Male
  BaseMoney = 100
  BattleBGM = Combate jefe
  #-------------------------------
  [MERYLMANTIS]
  Name = Meryl
  Gender = Female
  BaseMoney = 0
  BattleBGM = Mantis
  #-------------------------------
  [MERYLFINAL]
  Name = Meryl
  Gender = Female
  BaseMoney = 0
  #-------------------------------
  [MERYLCUEVA]
  Name = Meryl
  Gender = Female
  BaseMoney = 0
  #-------------------------------
  [SNIPERWOLF]
  Name = Sniper
  Gender = Female
  BaseMoney = 100
  BattleBGM = Combate jefe
  #-------------------------------
  [LIQUID]
  Name = Liquid
  Gender = Male
  BaseMoney = 100
  BattleBGM = Combate jefe
T

wr("trainers.txt", add(rd("trainers.txt"), <<~T))
  [GENOMESOLDIER,Alfa]
  LoseText = ¡Ugh...! ¿Qué ha sido eso...?
  Pokemon = ZUBAT,2
  #-------------------------------
  [GENOMESOLDIER,Bravo]
  LoseText = Tenía que haber pedido refuerzos...
  Pokemon = KRABBY,2
  #-------------------------------
  [GENOMESOLDIER,Charlie]
  LoseText = Zzz... ¿eh? ¿Qué...?
  Pokemon = ZUBAT,2
  #-------------------------------
  [GENOMESOLDIER,Delta]
  LoseText = ¡La puerta...! Tenía que vigilar la puerta...
  Pokemon = MAGNEMITE,4
  #-------------------------------
  [GENOMESOLDIER,Eco]
  LoseText = ¿Cómo has llegado hasta aquí...?
  Pokemon = SWINUB,3
  #-------------------------------
  [GENOMESOLDIER,Foxtrot]
  LoseText = Con este frío no se puede pelear...
  Pokemon = SNEASEL,4
  #-------------------------------
  [GENOMESOLDIER,Golf]
  LoseText = Me he quedado helado...
  Pokemon = SNOVER,4
  #-------------------------------
  [GENOMESOLDIER,Hotel]
  LoseText = Desde ahí arriba no te vi venir...
  Pokemon = SWINUB,4
  #-------------------------------
  [GENOMESOLDIER,India]
  LoseText = ¿Cómo has subido sin que te viera...?
  Pokemon = ZUBAT,3
  #-------------------------------
  [GENOMESOLDIER,Juliet]
  LoseText = Solo estaba descansando los ojos...
  Pokemon = DROWZEE,4
  #-------------------------------
  [GENOMESOLDIER,Kilo]
  LoseText = ¿Cómo has entrado en el hangar...?
  Pokemon = MACHOP,6
  #-------------------------------
  [GENOMESOLDIER,Lima]
  LoseText = Tenía que haber vigilado los tanques...
  Pokemon = MAGNEMITE,6
  #-------------------------------
  [GENOMESOLDIER,Mike]
  LoseText = Nadie pasa por el portón... salvo tú.
  Pokemon = KOFFING,7
  #-------------------------------
  [GENOMESOLDIER,Papa]
  LoseText = ¡Mi Geodude...! Nadie nos dijo que el intruso llevaba Pokémon.
  Pokemon = GEODUDE,9
  #-------------------------------
  [GENOMESOLDIER,Quebec]
  LoseText = Nos dijeron que solo había una prisionera...
  Pokemon = MACHOP,9
  #-------------------------------
  [GENOMESOLDIER,Tango]
  LoseText = Imposible... ¡son dos!
  Pokemon = ELEKID,10
  #-------------------------------
  [GENOMESOLDIER,Uniform]
  LoseText = Había que haber traído más hombres...
  Pokemon = BRONZOR,10
  #-------------------------------
  [GENOMESOLDIER,Romeo]
  LoseText = ¿Cómo has bajado hasta la Armería?
  Pokemon = MACHOP,11
  Pokemon = MAGNEMITE,11
  #-------------------------------
  [GENOMESOLDIER,Sierra]
  LoseText = Aquí abajo nadie me oye pedir refuerzos...
  Pokemon = ZUBAT,11
  Pokemon = KOFFING,12
  #-------------------------------
  [GENOMESOLDIER,Victor]
  LoseText = Mi máscara... ¿cómo has pasado entre las pasarelas?
  Pokemon = KOFFING,13
  Pokemon = MAGNEMITE,14
  #-------------------------------
  [GENOMESOLDIER,Whiskey]
  LoseText = Aquí abajo nadie debía entrar...
  Pokemon = GRIMER,13
  Pokemon = ZUBAT,14
  #-------------------------------
  [GENOMESOLDIER,Yankee]
  LoseText = Se suponía que el gas te frenaría...
  Pokemon = EKANS,13
  Pokemon = KOFFING,14
  #-------------------------------
  [GENOMESOLDIER,Oscar]
  LoseText = ¿Cómo has llegado hasta las oficinas?
  Pokemon = MAGNEMITE,14
  Pokemon = ZUBAT,15
  #-------------------------------
  [GENOMESOLDIER,Xray]
  LoseText = ¡Ni en el servicio le dejan a uno tranquilo!
  Pokemon = GRIMER,14
  Pokemon = KOFFING,15
  #-------------------------------
  [GENOMESOLDIER,Zulu]
  LoseText = Los rayos te han delatado... pero no ha bastado.
  Pokemon = MAGNEMITE,24
  Pokemon = GOLBAT,24
  #-------------------------------
  [GENOMESOLDIER,November]
  LoseText = ¿Otra vez los rayos? Esta armería está maldita...
  Pokemon = HOUNDOOM,24
  Pokemon = KOFFING,24
  #-------------------------------
  [GENOMESOLDIER,Omega]
  LoseText = Tres ya... Que apaguen esos rayos de una vez.
  Pokemon = FLAAFFY,24
  Pokemon = GOLBAT,25
  #-------------------------------
  [GENOMESOLDIER,Kappa]
  LoseText = Saltó la alarma... y aun así...
  Pokemon = MAGNEMITE,12
  Pokemon = ZUBAT,13
  #-------------------------------
  [GENOMESOLDIER,Lambda]
  LoseText = ¿Otra vez los rayos de la armería?
  Pokemon = KOFFING,13
  Pokemon = MACHOP,13
  #-------------------------------
  [GENOMESOLDIER,Sigma]
  LoseText = Que alguien apague esos rayos, por favor...
  Pokemon = GRIMER,13
  Pokemon = HOUNDOUR,13
  #-------------------------------
  [GENOMESOLDIER,Gamma]
  LoseText = Da igual... de aquí no vas a salir.
  Pokemon = SNEASEL,26
  #-------------------------------
  [GENOMESOLDIER,Zeta]
  LoseText = Ríete ahora, intruso...
  Pokemon = MACHOKE,26
  #-------------------------------
  [GENOMESOLDIER,Upsilon]
  LoseText = Desde aquí... no debías llegar...
  Pokemon = STARAVIA,31
  Pokemon = SNOVER,31
  #-------------------------------
  [GENOMESOLDIER,Psi]
  LoseText = ¿Desde tan lejos? Imposible...
  Pokemon = SNEASEL,32
  Pokemon = MAGNETON,31
  #-------------------------------
  [GENOMESOLDIER,Rho]
  LoseText = Ya ha saltado la alarma. No llegarás ni al primer piso.
  Pokemon = VOLTORB,28
  #-------------------------------
  [GENOMESOLDIER,Chi]
  LoseText = Da igual... por la escalera vienen más.
  Pokemon = GOLBAT,28
  #-------------------------------
  [GENOMESOLDIER,Theta]
  LoseText = ¡La cámara te ha visto! No vas a salir de esta torre...
  Pokemon = MAGNEMITE,28
  #-------------------------------
  [GENOMESOLDIER,Beta]
  LoseText = Esta torre tiene muchos pisos, intruso...
  Pokemon = SNEASEL,28
  #-------------------------------
  [GENOMESOLDIER,Iota]
  LoseText = Arriba no hay salida, ¿lo sabías?
  Pokemon = MACHOKE,29
  #-------------------------------
  [GENOMESOLDIER,Mu]
  LoseText = Sube, sube... Arriba te esperan más.
  Pokemon = ELEKID,29
  #-------------------------------
  [GENOMESOLDIER,Nu]
  LoseText = ¡Uf! Tantas escaleras... y para esto.
  Pokemon = MAGNETON,30
  #-------------------------------
  [GENOMESOLDIER,Epsilon]
  LoseText = Arriba te esperan más...
  Pokemon = GOLBAT,29
  #-------------------------------
  [GENOMESOLDIER,Xi]
  LoseText = No me quedan fuerzas ni para subir otro tramo.
  Pokemon = SNEASEL,30
  #-------------------------------
  [GENOMESOLDIER,Pi]
  LoseText = Te he seguido piso a piso... y aun así.
  Pokemon = VOLTORB,30
  #-------------------------------
  [GENOMESOLDIER,Quebec 2]
  LoseText = Con el camuflaje de nieve no deberías haberme visto...
  Pokemon = SWINUB,24
  Pokemon = SNEASEL,25
  #-------------------------------
  [GENOMESOLDIER,Romeo 2]
  LoseText = Nos mandaron a peinar el Cañón por si volvías...
  Pokemon = SEEL,24
  Pokemon = DELIBIRD,25
  #-------------------------------
  [GENOMESOLDIER,Sierra 2]
  LoseText = Esta agua verde no es buena para nadie... ni para mí.
  Pokemon = MUK,40
  Pokemon = TENTACRUEL,41
  #-------------------------------
  [GENOMESOLDIER,Tango 2]
  LoseText = Desde el puente se ve todo... menos a ti, por lo visto.
  Pokemon = QUAGSIRE,40
  Pokemon = LANTURN,41
  #-------------------------------
  [GENOMESOLDIER,Tau]
  LoseText = Este frío se mete hasta en las Poké Ball...
  Pokemon = MAGNETON,31
  #-------------------------------
  [GENOMESOLDIER,Phi]
  LoseText = ¿Al tejado? Allí arriba no tienes adónde ir.
  Pokemon = ELECTABUZZ,31
  #-------------------------------
  [GENOMESOLDIER,Alfa 2]
  LoseText = ¿Cómo... nos has visto?
  Pokemon = DITTO,34
  #-------------------------------
  [GENOMESOLDIER,Bravo 2]
  LoseText = Era un camuflaje perfecto...
  Pokemon = MISDREAVUS,29
  Pokemon = HAUNTER,33
  #-------------------------------
  [GENOMESOLDIER,Charlie 2]
  LoseText = Ni siendo invisibles...
  Pokemon = YANMA,33
  Pokemon = MURKROW,33
  #-------------------------------
  [GENOMESOLDIER,Delta 2]
  LoseText = Sigue, Snake... En el campo nevado te espera ella.
  Pokemon = HAUNTER,34
  #-------------------------------
  [OCELOT,Ocelot]
  LoseText = Mmm, no está nada mal...
  Pokemon = SHINX,12
  Pokemon = CLAUNCHER,12
  Pokemon = SNEASEL,12
      Moves = SCRATCH,AERIALACE,TAUNT,QUICKATTACK
  Pokemon = GLAMEOW,12
  Pokemon = LIEPARD,12
      Moves = AERIALACE,SANDATTACK,FAKEOUT,FURYSWIPES
  Pokemon = MEOWTH,14
      Moves = FAKEOUT,AERIALACE,SCRATCH,PAYDAY
  #-------------------------------
  [NINJA,Ninja]
  LoseText = ¡Ugh...!
  Pokemon = GRENINJA,16
  Pokemon = AEGISLASH,16
      Moves = SHADOWCLAW,FURYCUTTER,SHADOWSNEAK,AUTOTOMIZE
  Pokemon = KINGAMBIT,17
  Pokemon = IRONVALIANT,17
  Pokemon = ARMAROUGE,18
  Pokemon = CERULEDGE,20
      Moves = SHADOWCLAW,FIRESPIN,WILLOWISP,NIGHTSHADE
  #-------------------------------
  [MERYL,misteriosa]
  Pokemon = GROWLITHE,14
  Pokemon = PAWNIARD,11
  Pokemon = NIDORANfE,11
  Pokemon = STARLY,11
  #-------------------------------
  [MERYLMANTIS,controlada]
  LoseText = ...
  Pokemon = ARCANINE,22
      Shadow = yes
  Pokemon = PAWNIARD,20
      Shadow = yes
  Pokemon = NIDORINA,20
      Shadow = yes
  Pokemon = STARAVIA,20
      Shadow = yes
  #-------------------------------
  [PSYCHOMANTIS,Mantis]
  LoseText = ¡¡No!! ¡¡Imposible!! ¡¡Noo!!
  Items = MEGARING
  Pokemon = HYPNO,20
  Pokemon = MALAMAR,21
  Pokemon = BRONZONG,21
  Pokemon = HATTERENE,22
  Pokemon = SLOWKING,22
  Pokemon = ALAKAZAM,24
      Item = ALAKAZITE
  #-------------------------------
  [RAVEN,Raven]
  LoseText = Tu espíritu ha volado más alto que el mío...
  Items = MEGARING
  Pokemon = HONCHKROW,40
  Pokemon = MAMOSWINE,40
  Pokemon = WEAVILE,40
  Pokemon = ABOMASNOW,40
  Pokemon = AVALUGG,40
  Pokemon = CORVIKNIGHT,40
      Item = GIGANTAITE
  #-------------------------------
  [SNIPERWOLF,Wolf]
  LoseText = Yo... he esperado este momento...
  Items = MEGARING
  Pokemon = LYCANROC,34
      Form = 1
  Pokemon = MIGHTYENA,34
  Pokemon = HOUNDOOM,35
  Pokemon = LYCANROC,35
      Form = 0
  Pokemon = LYCANROC,36
      Form = 2
  Pokemon = INTELEON,38
      Ability = SNIPER
      Item = GIGANTAITE
      Moves = SNIPESHOT,ICEBEAM,UTURN,SUCKERPUNCH
  #-------------------------------
  [GENOMESOLDIER,Eta]
  LoseText = ¡Qué calor...! Aquí dentro no hay quien vigile.
  Pokemon = GROWLITHE,35
  Pokemon = FORRETRESS,36
  #-------------------------------
  [GENOMESOLDIER,Ómicron]
  LoseText = Ni la grúa ni yo hemos podido contigo...
  Pokemon = MAGNETON,36
  Pokemon = MAGMAR,37
  #-------------------------------
  [GENOMESOLDIER,Eco 2]
  LoseText = ¿Ni con toda esta armadura...?
  Pokemon = GRAVELER,36
  Pokemon = MACHOKE,36
  #-------------------------------
  [GENOMESOLDIER,Foxtrot 2]
  LoseText = No tenías que llegar abajo...
  Pokemon = METANG,37
  Pokemon = SNEASEL,36
  #-------------------------------
  [GENOMESOLDIER,Golf 2]
  LoseText = Llevamos el blindaje más pesado de la base...
  Pokemon = FORRETRESS,36
  Pokemon = PAWNIARD,36
  #-------------------------------
  [LIQUID,Snake]
  LoseText = ¡Imposible...! ¡No puedes vencerme... hermano!
  Items = MEGARING
  Pokemon = GYARADOS,50
      Ability = INTIMIDATE
      Item = GYARADOSITE
      Moves = DRAGONDANCE,WATERFALL,CRUNCH,ICEFANG
  Pokemon = SERPERIOR,50
      Ability = CONTRARY
      Moves = LEAFSTORM,DRAGONPULSE,LEECHSEED,COIL
  Pokemon = CHARIZARD,50
      Ability = BLAZE
      Item = LIFEORB
      Moves = FLAMETHROWER,AIRSLASH,DRAGONPULSE,FOCUSBLAST
  Pokemon = GARCHOMP,51
      Ability = ROUGHSKIN
      Moves = EARTHQUAKE,DRAGONCLAW,STONEEDGE,SWORDSDANCE
  Pokemon = METAGROSS,51
      Ability = CLEARBODY
      Moves = METEORMASH,ZENHEADBUTT,BULLETPUNCH,ICEPUNCH
  Pokemon = MEWTWO,50
      Form = 3
      Ability = PRESSURE
      Moves = PSYCHIC,AURASPHERE,ICEBEAM,RECOVER
  #-------------------------------
  [GENOMESOLDIER,Hotel 2]
  LoseText = Sigue bajando, Snake... Abajo te espera Raven.
  Pokemon = SKARMORY,37
  Pokemon = BRONZOR,35
  Pokemon = NIDOKING,37
  #-------------------------------
  [GENOMESOLDIER,India 2]
  LoseText = No... la sala de control no es sitio para ti.
  Pokemon = MAGNETON,41
  Pokemon = HITMONCHAN,41
  #-------------------------------
  [GENOMESOLDIER,Juliett 2]
  LoseText = Desde aquí arriba se ve todo... menos a ti.
  Pokemon = SKARMORY,41
  Pokemon = AMPHAROS,42
  Pokemon = WEEZING,41
  #-------------------------------
  [GENOMESOLDIER,Kilo 2]
  LoseText = El jefe está ahí dentro... No pasarás.
  Pokemon = METANG,42
  Pokemon = WEEZING,41
  Pokemon = MACHOKE,41
  #-------------------------------
  # la huida (tools/escape.rb): Meryl u Otacon, de compañeros en los controles del tunel (2 contra 2), y los soldados de cada control.
  # Meryl, con los suyos ya evolucionados; Otacon, con los lobos de Sniper Wolf (se los dejo a el: campo_events.rb)
  # la Cueva (tools/cueva_events.rb): Meryl, a tu lado contra el Lycanroc dominante que la acosa a ella y a los cachorros; su equipo, ya sin el
  # aura de Mantis (el de la Sala del Comandante, algo crecido)
  [MERYLCUEVA,Silverburgh]
  Pokemon = ARCANINE,25
  Pokemon = PAWNIARD,23
  Pokemon = NIDORINA,23
  Pokemon = STARAVIA,23
  #-------------------------------
  [MERYLFINAL,Silverburgh]
  Pokemon = ARCANINE,48
  Pokemon = BISHARP,46
  Pokemon = NIDOQUEEN,46
  Pokemon = STARAPTOR,46
  #-------------------------------
  [OTACON,Otacon]
  Pokemon = LYCANROC,46
      Form = 1
  Pokemon = MIGHTYENA,46
  Pokemon = HOUNDOOM,47
  Pokemon = LYCANROC,47
      Form = 0
  Pokemon = LYCANROC,48
      Form = 2
  #-------------------------------
  [GENOMESOLDIER,Lima 2]
  LoseText = ¡No pasaréis el control!
  Pokemon = MAGNEZONE,46
  Pokemon = SKARMORY,45
  Pokemon = HOUNDOOM,45
  #-------------------------------
  [GENOMESOLDIER,Mike 2]
  LoseText = ¡Avisad al siguiente control!
  Pokemon = HITMONLEE,45
  Pokemon = ELECTABUZZ,46
  #-------------------------------
  [GENOMESOLDIER,Oscar 2]
  LoseText = Liquid... no os dejará salir...
  Pokemon = METANG,46
  Pokemon = WEEZING,46
  #-------------------------------
  [GENOMESOLDIER,Papa 2]
  LoseText = Este túnel será vuestra tumba...
  Pokemon = STEELIX,46
  Pokemon = BRONZONG,47
  Pokemon = MAGNEZONE,46
  #-------------------------------
  # la unidad de recuperacion del Presidente en la isla Akun (posjuego: tools/unidad_events.rb): Siniestro, Bicho, Fantasma y Acero, a por Mewtwo
  #-------------------------------
  [UNIDAD,Sierra 1]
  LoseText = No eras un pescador perdido, ¿eh?
  Pokemon = MIGHTYENA,52
  Pokemon = ARIADOS,52
  Pokemon = CROBAT,53
  #-------------------------------
  [UNIDAD,Sierra 2]
  LoseText = Informaré de esto... si me queda radio.
  Pokemon = HONCHKROW,53
  Pokemon = JOLTEON,53
  Pokemon = KINGLER,54
  #-------------------------------
  [UNIDAD,Sierra 3]
  LoseText = Se suponía que esto era para él, no para ti...
  Pokemon = SCIZOR,54
  Pokemon = LIEPARD,54
  Pokemon = MAROWAK,55
  #-------------------------------
  [UNIDAD,Sierra 4]
  LoseText = Me has leído la mente, ¿verdad? Tú también...
  Pokemon = UMBREON,55
  Pokemon = BEEDRILL,55
  Pokemon = VICTREEBEL,56
  #-------------------------------
  [UNIDAD,Sierra 5]
  LoseText = ...Perder tampoco entraba en las órdenes.
  Pokemon = EXEGGUTOR,55
  Pokemon = HERACROSS,55
  Pokemon = MISMAGIUS,56
  #-------------------------------
  [UNIDAD,Sierra 6]
  LoseText = Al menos aquí abajo nadie me ha visto perder.
  Pokemon = HOUNDOOM,57
  Pokemon = CHANDELURE,57
  Pokemon = STEELIX,58
  #-------------------------------
  [UNIDAD,Sierra 7]
  LoseText = Bueno... tú sí sales.
  Pokemon = DONPHAN,57
  Pokemon = GENGAR,57
  Pokemon = FORRETRESS,58
  #-------------------------------
  [UNIDAD,Sierra 8]
  LoseText = Ni el frío me había dolido tanto.
  Pokemon = WEAVILE,58
  Pokemon = JYNX,58
  Pokemon = NIDOKING,59
  #-------------------------------
  [UNIDAD,Sierra 9]
  LoseText = Pues yo, ahora mismo, no valgo mucho...
  Pokemon = MALAMAR,59
  Pokemon = CURSOLA,59
  Pokemon = PINSIR,60
  #-------------------------------
  [UNIDAD,Sierra 10]
  LoseText = ¿Todos a sus puestos? Si solo quedaba yo...
  Pokemon = BISHARP,59
  Pokemon = GENGAR,59
  Pokemon = MUK,60
  #-------------------------------
  [UNIDAD,Sierra 11]
  LoseText = Sube, sube. Ya verás lo que te espera.
  Pokemon = AEGISLASH,60
  Pokemon = VENOMOTH,60
  Pokemon = GOLEM,61
  #-------------------------------
  [UNIDAD,Sierra 12]
  LoseText = Quizá... no todas.
  Pokemon = UMBREON,60
  Pokemon = HERACROSS,60
  Pokemon = AEGISLASH,61
  #-------------------------------
  [UNIDAD,Sierra 13]
  LoseText = Vuelvo a mi acantilado... a seguir vigilando.
  Pokemon = SKARMORY,52
  Pokemon = PARASECT,52
  Pokemon = HAUNTER,53
  #-------------------------------
  [UNIDAD,Sierra 14]
  LoseText = Me voy al váter de Johnny... a llorar un rato.
  Pokemon = MAGNETON,53
  Pokemon = SHUCKLE,53
  Pokemon = KABUTOPS,54
  #-------------------------------
  [UNIDAD,Sierra 15]
  LoseText = Prefería a los árboles.
  Pokemon = SCYTHER,55
  Pokemon = YANMEGA,55
  Pokemon = URSARING,56
  #-------------------------------
  [UNIDAD,Sierra 16]
  LoseText = Esto me lo van a descontar del sueldo.
  Pokemon = SNEASEL,55
  Pokemon = BUTTERFREE,55
  Pokemon = TANGROWTH,56
  #-------------------------------
  [UNIDAD,Sierra 17]
  LoseText = Me voy a refrescar... a la superficie.
  Pokemon = MAGNEZONE,57
  Pokemon = MAGCARGO,57
  Pokemon = ELECTRODE,58
  #-------------------------------
  [UNIDAD,Sierra 18]
  LoseText = Tranquilo, no pensaba empujarte... mucho.
  Pokemon = NINETALES,57
  Pokemon = GLISCOR,57
  Pokemon = ARCANINE,58
  #-------------------------------
  [UNIDAD,Sierra 19]
  LoseText = Pies helados y encima sin victoria.
  Pokemon = MAMOSWINE,59
  Pokemon = CLOYSTER,59
  Pokemon = TYRANITAR,60
  #-------------------------------
  [UNIDAD,Sierra 20]
  LoseText = Desde aquí se ve la cima... Sube, si te atreves.
  Pokemon = DEWGONG,60
  Pokemon = LAPRAS,60
  Pokemon = KINGDRA,61
  #-------------------------------
  [JEFEUNIDAD,Hardwick]
  LoseText = Imposible... Una unidad entera... vencida por un solo hombre.
  Pokemon = GENGAR,64
  Pokemon = TYPHLOSION,65
  Pokemon = KINGAMBIT,65
  Pokemon = DRAGONITE,65
  Pokemon = KINGDRA,66
  Pokemon = TYRANITAR,67
T
# Las VR Missions (vr.rb, docs/ideas.md): un piso por entrenador, en este orden (vr.rb los saca de aqui: MGVR.floors), a nivel 50: los
# campeones y quienes los vencieron, por generacion, con N, Giovanni, Oak y, el ultimo, Rojo (20: el autor). Un piso sin sus dos
# sprites (Trainers/VR_*.png y Characters/trainer_VR_*.png) no sale en la torre hasta que los tenga.
# [tipo, nombre, megapiedra (o nil), equipo]: los campeones con su equipo de los juegos; los protagonistas, con su Pokemon de Pokemon Masters
# EX y Pokemon de su region (el autor). Todos a nivel 50; quien puede, con su mega y el Megaaro.
# la torre VR, en 4 ligas de 5, con el campeon de cada una al final (el autor, 30-nov-2026): Kanto y Johto, Hoenn y Sinnoh, Teselia y los
# maestros (Rojo, el ultimo); sus niveles, adaptados de sus juegos (VR_LEVELS: cada uno, algo por encima del anterior; su as, el primero
# de su lista, el que megaevoluciona, 2 niveles mas, y sale el ultimo: la IA, con su maxima habilidad, lo guarda para el final)
VR_FLOORS = [
  ["VR_VERDE", "Verde", "VENUSAURITE", %w[VENUSAUR CLEFABLE GENGAR KANGASKHAN VICTREEBEL NINETALES]],   # (la de Let's Go, en vez de Hoja; su
  #                                                                       inicial, Venusaur: Azul, Blastoise, y Rojo, Charizard; el autor)
  ["VR_ECO", "Eco", "HERACRONITE", %w[HERACROSS TYPHLOSION AMPHAROS STEELIX CROBAT URSARING]],
  ["VR_KRIS", "Cris", "FERALIGITE", %w[FERALIGATR AZUMARILL ESPEON LANTURN XATU MILTANK]],   # (Cris, de Cristal: su Totodile, el que deja Eco)
  ["VR_AZUL", "Azul", "BLASTOISINITE", %w[BLASTOISE TAUROS AERODACTYL ALAKAZAM EXEGGUTOR GYARADOS]],   # (el de Let's Go, con su inicial,
  #                                                                       Blastoise, en vez de Charizard, que es de Rojo; el autor)
  ["VR_LANCE", "Lance", "DRAGONINITE", %w[DRAGONITE GYARADOS AERODACTYL CHARIZARD KINGDRA SALAMENCE]],
  ["VR_BRUNO", "Bruno", "SCEPTILITE", %w[SCEPTILE SWELLOW MANECTRIC BRELOOM AGGRON SALAMENCE]],
  ["VR_AURA", "Aura", "BLAZIKENITE", %w[BLAZIKEN LOPUNNY GARDEVOIR ALTARIA ABSOL FLYGON]],
  ["VR_MAXIMO", "Máximo", "METAGROSSITE", %w[METAGROSS SKARMORY CLAYDOL AGGRON CRADILY ARMALDO]],
  ["VR_PLUBIO", "Plubio", "GYARADOSITE", %w[GYARADOS WAILORD TENTACRUEL LUDICOLO WHISCASH MILOTIC]],
  ["VR_CINTIA", "Cintia", "GARCHOMPITE", %w[GARCHOMP SPIRITOMB ROSERADE TOGEKISS LUCARIO MILOTIC]],
  ["VR_HILBERT", "Hilbert", "EXCADRITE", %w[EXCADRILL SAMUROTT MIGHTYENA ZOROARK GALVANTULA MANDIBUZZ]],
  ["VR_HILDA", "Hilda", "EMBOARITE", %w[EMBOAR KROOKODILE REUNICLUS MIENSHAO COFAGRIGUS EELEKTROSS]],
  ["VR_N", "N", nil, %w[ZOROARK CARRACOSTA VANILLUXE ARCHEOPS KLINKLANG ZEKROM]],
  ["VR_MIRTO", "Mirto", nil, %w[ACCELGOR BOUFFALANT DRUDDIGON VANILLUXE ESCAVALIER VOLCARONA]],
  ["VR_IRIS", "Iris", "AGGRONITE", %w[AGGRON HYDREIGON DRUDDIGON ARCHEOPS LAPRAS HAXORUS]],
  ["VR_NATE", "Nate", "GOLURKITE", %w[GOLURK BRAVIARY HAXORUS BISHARP ZEBSTRIKA GIGALITH]],
  ["VR_ROSA", "Rosa", "CHANDELURITE", %w[CHANDELURE SERPERIOR SAWSBUCK MUSHARNA GOTHITELLE CINCCINO]],
  ["VR_GIOVANNI", "Giovanni", "KANGASKHANITE", %w[KANGASKHAN NIDOKING NIDOQUEEN RHYPERIOR DUGTRIO PERSIAN]],
  ["VR_OAK", "Oak", "VENUSAURITE", %w[VENUSAUR TAUROS EXEGGUTOR ARCANINE GYARADOS DRAGONITE]],
  ["VR_ROJO", "Rojo", "CHARIZARDITEX", %w[CHARIZARD PIKACHU LAPRAS SNORLAX MACHAMP ARCANINE]]]   # (el de Let's Go, con su inicial, Charizard, en
#                                                                       vez de Venusaur: los otros dos iniciales, de Verde y Azul; el autor)
VR_LEVELS = [60, 61, 62, 63, 65, 64, 65, 66, 67, 70, 68, 69, 70, 72, 74, 72, 73, 75, 77, 80]
# sus objetos (el autor: que curen a sus Pokemon, como en una liga): el Megaaro, si megaevoluciona, y Restaurar Todo, 2 (3 el campeon de
# cada liga, el ultimo de sus 5)
vr_items = ->(stone, f) { "Items = " + ([("MEGARING" if stone)] + ["FULLRESTORE"] * (f % 5 == 4 ? 3 : 2)).compact.join(",") + "\n" }
vr = VR_FLOORS.each_with_index.map do |(type, name, stone, team), f|   # (el que megaevoluciona, el primero de su lista: lleva la megapiedra)
  "[#{type},#{name}]\nLoseText = Datos de combate superados.\n" + vr_items.(stone, f) +
    (stone ? team.rotate(1) : team).each_with_index.map { |sp, k| ace = k == team.size - 1   # (su as, el ultimo: el autor, como en los
      #                                                                   juegos; sin mega, el ultimo de su lista: Zekrom de N, Volcarona de Mirto)
      "Pokemon = #{sp},#{VR_LEVELS[f] + (ace ? 2 : 0)}\n" + (ace && stone ? "    Item = #{stone}\n" : "") }.join
end.join("#-------------------------------\n")
vr += "#-------------------------------\n" + VR_FLOORS.each_with_index.map do |(type, name, stone, team), f|   # la vuelta dificil (el autor):
  "[#{type},#{name},1]\nLoseText = Datos de combate superados.\n" + vr_items.(stone, f) +   #   los 20 seguidos, a nivel 100 (version 1)
    (stone ? team.rotate(1) : team).each_with_index.map { |sp, k| "Pokemon = #{sp},100\n" + (k == team.size - 1 && stone ? "    Item = #{stone}\n" : "") }.join
end.join("#-------------------------------\n")
wr("trainers.txt", add(File.read("#{P}/trainers.txt", encoding: "UTF-8"), vr))

# los salvajes por etapas de la historia (el autor; docs/diseno_pendiente.md, seccion 3; MGWild.stage, salvajes.rb): la etapa = los jefes
# vencidos (1 Ocelot, 2 el tanque, 3 el Ninja, 4 Mantis, 5 Wolf en el Pasillo, 6 el Hind, 7 Wolf en el campo nevado, 8 Raven, 9 Liquid,
# 10 el posjuego). Cada zona: las de siempre al llegar (las de abajo, [mapa]); tras los jefes siguientes, alguna mas a su nivel ([mapa,etapa],
# acumulando); en el posjuego, todas las de su tema, evolucionadas, a nivel 50-60 (los raros, 58-60). Las formas de Alola: MGWild::FORMS
MG_STAGES = {
  76  => ["Land,7", [[40, :ZUBAT, 2, 3], [30, :KRABBY, 2, 3], [20, :SHELLDER, 2, 3], [10, :PSYDUCK, 3, 3]],   # (el tutorial: nada que paralice ni
          { 1 => [[15, :TENTACOOL, 2, 3]], 2 => [[15, :HORSEA, 2, 3]] },                                    #   envenene al empezar, el autor)
          [[15, :CLOYSTER], [15, :TENTACRUEL], [15, :SEADRA], [5, :LAPRAS]]],   # (en el agua y los charcos; los de tierra, MG_FLOOR)
  77  => ["Land,21", [[30, :SMOOCHUM, 5, 6], [30, :SWINUB, 5, 6], [20, :SNOVER, 5, 6], [10, :SNEASEL, 6, 6], [10, :DELIBIRD, 6, 6]],
          { 1 => [[15, :TEDDIURSA, 5, 6]], 2 => [[15, :SEEL, 5, 6]] },
          [[15, :JYNX], [15, :URSARING], [15, :PILOSWINE], [15, :ABOMASNOW], [15, :WEAVILE], [20, :DEWGONG], [5, :MAMOSWINE]]],
  82  => ["Cave,5", [[60, :RATTATA, 6, 8], [40, :EKANS, 6, 8]], { 1 => [[20, :KOFFING, 6, 8]] },
          [[40, :RATICATE], [30, :ARBOK], [30, :WEEZING]]],
  83  => ["Cave,5", [[60, :RATTATA, 6, 8], [40, :GRIMER, 6, 8]], { 1 => [[20, :KOFFING, 6, 8]] },
          [[40, :RATICATE], [30, :MUK], [30, :WEEZING]]],
  87  => ["Cave,4", [[100, :ZUBAT, 8, 9]], { 1 => [[40, :GLIGAR, 8, 9]] },
          [[60, :GOLBAT], [35, :GLISCOR], [5, :CROBAT]]],
  91  => ["Land,21", [[25, :TEDDIURSA, 14, 16], [20, :SMOOCHUM, 14, 16], [20, :SNEASEL, 14, 16], [15, :SNOVER, 14, 16], [10, :SWINUB, 14, 16], [10, :DELIBIRD, 14, 16],
                      [8, :UNOWN, 14, 16]],                             # (Unown: las tablillas de las ruinas del canon)
          { 3 => [[15, :BERGMITE, 14, 16]], 4 => [[15, :SEEL, 14, 16]] },
          [[20, :URSARING], [20, :JYNX], [20, :WEAVILE], [20, :ABOMASNOW], [15, :AVALUGG], [5, :MAMOSWINE], [8, :UNOWN]]],
  89  => ["Cave,8", [[30, :MAGNEMITE, 11, 13], [25, :GEODUDE, 12, 14], [25, :PINECO, 12, 14], [20, :ONIX, 12, 14],   # (11-14: el equipo
                     [10, :MEOWTH_2, 11, 13]],                          #   llega hacia el 11, antes de Ocelot; docs/equilibrio.md)
          { 3 => [[20, :BRONZOR, 12, 14]] },                            # (Meowth de Galar, de acero, en la armeria; el normal, en el conducto)                            # (Porygon, solo en el canje de placas de las VR Missions: el autor)
          [[20, :MAGNEZONE], [20, :GOLEM], [20, :FORRETRESS], [15, :STEELIX], [15, :BRONZONG], [10, :PERRSERKER]]],
  98  => ["Cave,6", [[30, :ZUBAT, 22, 24], [25, :POOCHYENA, 22, 24], [20, :GLIGAR, 22, 24], [20, :ONIX, 22, 25], [5, :ROCKRUFF, 23, 25]],
          { 5 => [[15, :DUNSPARCE, 22, 24]], 6 => [[15, :GOLBAT, 24, 25]] },
          [[25, :MIGHTYENA], [20, :STEELIX], [20, :GLISCOR], [15, :LYCANROC], [15, :DUDUNSPARCE], [5, :CROBAT]]],
  106 => ["Cave,8", [[30, :MAGNEMITE, 29, 31], [25, :VOLTORB, 29, 31], [20, :ELEKID, 29, 31], [20, :MAGNETON, 31, 32], [5, :MAREEP, 31, 31]],
          { 7 => [[15, :PICHU, 29, 31]] },
          [[25, :MAGNEZONE], [25, :ELECTRODE], [20, :ELECTIVIRE], [25, :RAICHU], [5, :AMPHAROS]]],
  110 => ["Land,21", [[15, :BERGMITE, 33, 35], [15, :PILOSWINE, 33, 35], [15, :ROCKRUFF, 33, 35], [15, :VULPIX, 33, 35], [15, :JYNX, 33, 35],
                      [10, :STANTLER, 33, 34], [5, :LYCANROC, 35, 36], [5, :URSARING, 35, 36], [5, :SNEASEL, 35, 36]],
          { 8 => [[15, :SANDSHREW, 33, 35]] },
          [[20, :AVALUGG], [20, :MAMOSWINE], [15, :NINETALES], [15, :WYRDEER], [15, :JYNX], [15, :SANDSLASH]]],
  115 => ["Cave,8", [[30, :PONYTA, 35, 37], [25, :SLUGMA, 35, 37], [20, :MAGBY, 35, 37], [15, :HOUNDOUR, 35, 37], [5, :MAGCARGO, 38, 38], [5, :MAGMAR, 38, 38]],
          { 8 => [[15, :LITWICK, 35, 37]] },
          [[25, :RAPIDASH], [25, :HOUNDOOM], [25, :MAGMORTAR], [25, :CHANDELURE]]],
  124 => ["Cave,8", [[25, :MUK, 39, 41], [25, :WEEZING, 39, 41], [20, :TENTACRUEL, 39, 41], [15, :ARBOK, 39, 41], [10, :QWILFISH, 39, 41], [5, :GOLBAT, 41, 41],
                      [10, :CORSOLA_1, 39, 41]],                        # (Corsola de Galar, el coral muerto, junto al rio contaminado; el
          { 9 => [[15, :GRIMER, 39, 41]] },                             #   normal, en la costa de la isla Akun)
          [[25, :MUK], [20, :WEEZING], [15, :TENTACRUEL], [15, :ARBOK], [15, :QWILFISH], [10, :CROBAT], [10, :CURSOLA]]],
  126 => ["Cave,8", [[25, :MUK, 40, 42], [25, :WEEZING, 40, 42], [20, :TENTACRUEL, 40, 42], [15, :ARBOK, 40, 42], [10, :QWILFISH, 40, 42], [5, :GOLBAT, 42, 42]],
          { 9 => [[15, :GRIMER, 40, 42]] },
          [[25, :MUK], [20, :WEEZING], [15, :TENTACRUEL], [15, :ARBOK], [15, :QWILFISH], [10, :CROBAT]]],
  123 => ["Cave,8", [[100, :DITTO, 38, 41]], {}, [[100, :DITTO]]]
}
# el pasillo electrificado del almacen B2 (el autor): cuando se corta la corriente, salvajes electricos y magneticos en vez de sus torretas,
# solo en el suelo electrificado (MGWild::ZONES, salvajes.rb); su campo magnetico (Flags = Magnetic) hace evolucionar a Magneton al subir de nivel
MG_STAGES[95] = ["Cave,8", [[30, :MAGNEMITE, 15, 17], [25, :ELECTABUZZ, 15, 17], [20, :PIKACHU, 15, 17], [15, :SHINX, 15, 17], [10, :VOLTORB, 15, 17]],
                 {}, [[25, :MAGNEZONE], [20, :ELECTIVIRE], [20, :RAICHU], [20, :LUXRAY], [15, :ELECTRODE]]]
MG_STAGES[108] = ["Cave,8", [[30, :GOLBAT, 31, 33], [25, :SNEASEL, 31, 33], [20, :MURKROW, 31, 33], [20, :MISDREAVUS, 31, 32], [5, :HOUNDOUR, 33, 33]],
                  { 7 => [[15, :SNOVER, 31, 33]] }, [[25, :CROBAT], [25, :WEAVILE], [25, :HONCHKROW], [20, :MISMAGIUS], [5, :HOUNDOOM]]]
MG_STAGES[109] = MG_STAGES[108]
MG_STAGES[118] = ["Cave,10", [[60, :MURKROW, 36, 38], [30, :CORVISQUIRE, 36, 38], [10, :HONCHKROW, 39, 39]],
                  { 8 => [[20, :ROOKIDEE, 36, 38]] }, [[50, :HONCHKROW], [50, :CORVIKNIGHT]]]
MG_STAGES[120] = MG_STAGES[118]
# la costa de la isla Akun (posjuego, isla de Mewtwo: tools/costa.rb): solo en el posjuego, los de costa y volcan (el autor), de los que ya salen
# en el posjuego
MG_STAGES[137] = ["Land,21", [], {}, [[15, :SEADRA], [12, :KINGLER], [12, :CLOYSTER], [10, :SLOWBRO], [10, :MAGCARGO], [10, :RAPIDASH],
                                      [8, :STARMIE], [8, :GOLEM], [6, :DUGTRIO], [5, :LAPRAS], [4, :CORSOLA]]]
# y el reparto de todos los demas Pokemon (sin legendarios, singulares, ultraentes ni paradojas: el autor), por tipo en la zona que les pega,
# tras los jefes y en el posjuego: tools/salvajes_reparto.py -> tools/salvajes_reparto.json (y docs/salvajes.md, para revisarlo)
require "json"
REPARTO = JSON.parse(File.read("tools/salvajes_reparto.json"))
# el bosque de la isla Akun (posjuego, isla de Mewtwo: tools/bosque.rb): las familias que no pegan con Shadow Moses (planta, bicho, hada o dragon),
# evolucionadas (las muy fuertes, raras)
MG_STAGES[138] = ["Land,21", [], {}, REPARTO["waiting"].map { |w, sp| [w, sp.to_sym] }]
# los tuneles de lava de la isla Akun (posjuego, isla de Mewtwo: tools/tuneles.rb): solo en el posjuego, los de fuego, roca y tierra (el autor),
# evolucionados; en toda la cueva
MG_STAGES[139] = ["Cave,10", [], {}, [[12, :MAGCARGO], [12, :GRAVELER], [10, :ARCANINE], [10, :HOUNDOOM], [10, :STEELIX], [9, :DONPHAN],
                                      [9, :MAGMAR], [8, :RHYDON], [8, :SANDSLASH], [6, :MAROWAK], [6, :PUPITAR]]]
# las laderas altas de la isla Akun (posjuego, isla de Mewtwo: tools/laderas.rb): solo en el posjuego, los de hielo y montana (el autor),
# evolucionados; en la hierba nevada
MG_STAGES[140] = ["Land,21", [], {}, [[12, :MAMOSWINE], [12, :ABOMASNOW], [10, :URSARING], [10, :AVALUGG], [9, :JYNX], [9, :WEAVILE],
                                      [8, :DELIBIRD], [8, :DEWGONG], [8, :PILOSWINE], [6, :WYRDEER], [8, :CLOYSTER]]]
# el crater (la cima de la isla Akun): los Ditto, los clones fallidos de Mew que huyeron con Mewtwo (como los del laboratorio secreto), a la vista
MG_STAGES[141] = ["Cave,8", [], {}, [[100, :DITTO]]]
REPARTO.each do |map, d|
  next if map == "waiting"
  z = MG_STAGES[map.to_i] or next
  d["adds"].each { |st, l| (z[2][st.to_i] ||= []).concat(l.map { |w, sp, lo, hi| [w, sp.to_sym, lo, hi] }) }
  z[3].concat(d["post"].map { |w, sp| [w, sp.to_sym] })
end
# los fosiles no salen salvajes (el autor): se encuentran enterrados (tools/fosiles.rb) y se reviven en la maquina de Otacon (maquinas.rb)
FOSSIL_LINES = %i[OMANYTE OMASTAR KABUTO KABUTOPS AERODACTYL]
MG_STAGES.each_value do |z|
  z[1].reject! { |e| FOSSIL_LINES.include?(e[1]) }
  z[2].each_value { |l| l.reject! { |e| FOSSIL_LINES.include?(e[1]) } }
  z[3].reject! { |e| FOSSIL_LINES.include?(e[1]) }
end
mg_enc = ->(list) { list.map { |w, sp, lo, hi| "    #{w},#{sp},#{lo}#{hi && hi != lo ? ",#{hi}" : ""}" }.join("\n") }
# surfeando (el autor: surf.rb, con cualquier Pokemon de tipo Agua; solo en el posjuego, en la isla Akun): los peces que no salian en ningun
# sitio y alguno de los que entran y salen del agua, evolucionados como los demas del posjuego (los raros, 58-60): el mar de la costa, el rio
# del bosque y la poza y el arroyo de las laderas
MG_WATER = {
  137 => [[20, :TENTACRUEL], [15, :SEADRA], [15, :STARMIE], [10, :OCTILLERY], [10, :LANTURN], [10, :CLOYSTER], [5, :CORSOLA], [5, :QWILFISH],
          [5, :MANTINE], [3, :KINGDRA], [2, :LAPRAS], [3, :CLAWITZER], [3, :WARTORTLE], [2, :FROGADIER]],   # (los de agua de la Pokedex que no
#                                                                       salian: el surf, el autor; los iniciales, a medio evolucionar)
  138 => [[25, :MAGIKARP], [15, :SEAKING], [10, :QUAGSIRE], [10, :GOLDUCK], [10, :POLIWHIRL], [10, :AZUMARILL], [5, :YANMEGA], [5, :GYARADOS],
          [5, :POLITOED], [5, :SLOWBRO], [3, :CROCONAW], [2, :DRIZZILE]],
  140 => [[25, :MAGIKARP], [20, :DEWGONG], [20, :QUAGSIRE], [15, :SLOWBRO], [10, :SEAKING], [5, :SLOWKING], [5, :GYARADOS]]
}
# en el posjuego, los de tierra de un mapa de interior: por el suelo seco, a la vista (Cave: salen en cualquier casilla; los charcos y el agua
# siguen con los suyos; el autor)
MG_FLOOR = { 76 => [[30, :GOLBAT], [35, :MAGNETON], [35, :KINGLER]],
             101 => (ta = [[25, :SKARMORY], [25, :STARAPTOR], [20, :NOCTOWL], [20, :FORRETRESS], [10, :MAGNEZONE]]), 102 => ta }   # (la Torre A: sin
#   salvajes en la historia, con sus soldados; en el posjuego, Acero y Volador de su torre de antenas, solo de la Pokedex: el autor)
# los niveles del posjuego (el autor; docs/equilibrio.md): en la isla Akun, 50-56 (los raros, 58-60); en las zonas de la base, el primer
# escalon al acabar la historia (el equipo, hacia el 46), 45-51 (los raros, 53-55)
mg_post_lv = ->(map, rare) { isl = (137..141).cover?(map); rare ? (isl ? [58, 60] : [53, 55]) : (isl ? [50, 56] : [45, 51]) }
MG_STAGED_ENCOUNTERS = MG_STAGES.sort.map do |map, (type, base, adds, post)|
  acc = base.dup
  secs = adds.sort.map { |st, l| acc += l; "[#{format('%03d', map)},#{st}] # etapa #{st}\n#{type}\n#{mg_enc.(acc)}" }
  pj = post.map { |w, sp| [w, sp, *mg_post_lv.(map, w <= 5)] }
  wa = (MG_WATER[map] || []).map { |w, sp| [w, sp, *mg_post_lv.(map, w <= 5)] }
  fl = (MG_FLOOR[map] || []).map { |w, sp| [w, sp, *mg_post_lv.(map, false)] }
  secs << "[#{format('%03d', map)},10] # posjuego\n#{type}\n#{mg_enc.(pj)}" + (wa.empty? ? "" : "\nWater,2\n#{mg_enc.(wa)}") + (fl.empty? ? "" : "\nCave,5\n#{mg_enc.(fl)}")
  secs.join("\n#-------------------------------\n")
end.join("\n#-------------------------------\n") + "\n" +
  (MG_FLOOR.keys - MG_STAGES.keys).sort.map { |map|                     # (los que solo tienen salvajes en el posjuego)
    "#-------------------------------\n[#{format('%03d', map)},10] # posjuego\nCave,5\n#{mg_enc.(MG_FLOOR[map].map { |w, sp| [w, sp, *mg_post_lv.(map, false)] })}\n" }.join

wr("encounters.txt", add(add(rd("encounters.txt"), <<~T), MG_STAGED_ENCOUNTERS))
  [076] # Shadow Moses Dock
  Land,7
      40,ZUBAT,2,3
      30,KRABBY,2,3
      20,SHELLDER,2,3
      10,PSYDUCK,3
  #-------------------------------
  [077] # Shadow Moses Heliport (hierba alta nevada a la derecha)
  Land,21
      30,SMOOCHUM,5,6
      30,SWINUB,5,6
      20,SNOVER,5,6
      10,SNEASEL,6
      10,DELIBIRD,6
  #-------------------------------
  [082] # Heliport Duct Up (los conductos estan sin fumigar: Rattata y Ekans)
  Cave,5
      60,RATTATA,6,8
      40,EKANS,6,8
  #-------------------------------
  [083] # Heliport Duct Low (el conducto inundado: Rattata y Grimer)
  Cave,5
      60,RATTATA,6,8
      40,GRIMER,6,8
  #-------------------------------
  [091] # Shadow Moses Canyon (la zona de captura: hierba alta nevada a la izquierda de las rocas)
  Land,21
      25,TEDDIURSA,14,16
      20,SMOOCHUM,14,16
      20,SNEASEL,14,16
      15,SNOVER,14,16
      10,SWINUB,14,16
      10,DELIBIRD,14,16
  #-------------------------------
  [087] # Basement B1 Duct
  Cave,4
      100,ZUBAT,8,9
  #-------------------------------
  [098] # Cave (la cueva de los lobos de Sniper Wolf: pocas especies por ahora, mas al avanzar la historia; Rockruff, el raro)
  Cave,6
      30,ZUBAT,22,24
      25,POOCHYENA,22,24
      20,GLIGAR,22,24
      20,ONIX,22,25
      5,ROCKRUFF,23,25
  #-------------------------------
  [089] # Basement B2 South (en los pasillos, no en la sala de Ocelot: salvajes.rb)
  Cave,8
      30,MAGNEMITE,11,13
      25,GEODUDE,12,14
      25,PINECO,12,14
      20,ONIX,12,14
  #-------------------------------
  [095] # Nuke Storage B2 (el pasillo electrificado, cuando se corta la corriente: en vez de sus torretas, salvajes.rb; se ven por el mapa)
  Cave,8
      30,MAGNEMITE,15,17
      25,ELECTABUZZ,15,17
      20,PIKACHU,15,17
      15,SHINX,15,17
      10,VOLTORB,15,17
  #-------------------------------
  [106] # Comm Tower B Stairs (sin soldados: salvajes de antenas y electricidad, que se ven por el mapa; Rotom, el raro)
  Cave,8
      30,MAGNEMITE,29,31
      25,VOLTORB,29,31
      20,ELEKID,29,31
      20,MAGNETON,31,32
      5,MAREEP,31
  #-------------------------------
  [108] # Comm Tower B Base (la planta baja, sin luz: salvajes de lo oscuro y del frio del campo nevado, que se ven por el mapa; Absol, el raro)
  Cave,8
      30,GOLBAT,31,33
      25,SNEASEL,31,33
      20,MURKROW,31,33
      20,MISDREAVUS,31,32
      5,HOUNDOUR,33
  #-------------------------------
  [109] # Comm Tower B Passage (el pasillo al campo nevado: los mismos)
  Cave,8
      30,GOLBAT,31,33
      25,SNEASEL,31,33
      20,MURKROW,31,33
      20,MISDREAVUS,31,32
      5,HOUNDOUR,33
  #-------------------------------
  [110] # Snowfield (las tres zonas de hierba alta nevada; no durante la caza de Sniper Wolf: Rockruff, el lobo (el autor: algun lobo, que no
  Land,21 #   se repita); Vulpix de Alola (salvajes.rb FORMS), Bergmite y Snom en vez de Sneasel, Snover y Cubchoo, que ya salen en el
  #         Helipuerto y el Canon; Lycanroc (Nocturno: fuera es de noche, noche.rb), Beartic y Glalie, los raros)
      15,BERGMITE,33,35
      15,PILOSWINE,33,35
      15,ROCKRUFF,33,35
      15,VULPIX,33,35
      15,JYNX,33,35
      10,STANTLER,33,34
      5,LYCANROC,35,36
      5,URSARING,35,36
      5,SNEASEL,35,36
  #-------------------------------
  [115] # Blast Furnace (el alto horno, el mapa siguiente: salvajes industriales de carbon y lava, que se ven por el mapa, solo en el suelo;
  Cave,8 #   Magcargo y Magmar, los raros)
      30,PONYTA,35,37
      25,SLUGMA,35,37
      20,MAGBY,35,37
      15,HOUNDOUR,35,37
      5,MAGCARGO,38
      5,MAGMAR,38
  #-------------------------------
  [118] # Cargo Elevator Shaft (los cuervos de la bajada del ascensor 2, MGS1: llegan volando y se quedan en la plataforma, MGCargo.crows,
  Cave,10 #   montacargas.rb; sin encuentros al andar, salvajes.rb; Honchkrow, el raro)
      60,MURKROW,36,38
      30,CORVISQUIRE,36,38
      10,HONCHKROW,39
  #-------------------------------
  [120] # Cargo Elevator Bottom (piso 3: los mismos cuervos que en la bajada, el autor; llegan volando por donde se ve, MGCargo.crows)
  Cave,10
      60,MURKROW,36,38
      30,CORVISQUIRE,36,38
      10,HONCHKROW,39
  #-------------------------------
  [124] # Sewer Passage (el Pasaje subterraneo: en vez de sus camaras con ametralladora, el autor; aguas residuales radiactivas, que se
  Cave,8 #   ven por el mapa, por las pasarelas)
      25,MUK,39,41
      25,WEEZING,39,41
      20,TENTACRUEL,39,41
      15,ARBOK,39,41
      10,QWILFISH,39,41
      5,GOLBAT,41
  #-------------------------------
  [126] # REX Base (el foso de aguas radiactivas de la base: en vez de su camara, el autor; los del Pasaje, que se ven por el mapa)
  Cave,8
      25,MUK,40,42
      25,WEEZING,40,42
      20,TENTACRUEL,40,42
      15,ARBOK,40,42
      10,QWILFISH,40,42
      5,GOLBAT,42
  #-------------------------------
  [123] # Secret Lab (los clones fallidos de Mew: Ditto, solo en la sala de investigacion, MGWild::ZONES; se ven por el mapa)
  Cave,8
      100,DITTO,38,41
T
# objetos de Metal Gear (nombres ya en espanol: no estan en los textos traducidos)
# las MT se pueden usar las veces que se quiera (como en Blanco/Negro): sin tiendas, gastarlas seria perderlas
items = rd("items.txt").gsub(/(\[TM\d+\][^\[]*?FieldUse = )TR/) { "#{$1}TM" }
wr("items.txt", add(items, <<~T))
  [CARDBOARDBOXA]
  Name = Caja de cartón A
  NamePlural = Cajas de cartón A
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Una caja de cartón. Si te metes dentro y no te mueves, los guardias no te ven. Úsala otra vez para salir.
  #-------------------------------
  [PALKEY]
  Name = Llave PAL
  NamePlural = Llaves PAL
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = La llave que Baker le dio a Meryl. Es una de las tres que hacen falta para anular el código de lanzamiento de las cabezas nucleares. Úsala para sacarla o guardarla: solo en la mano le afecta la temperatura.
  #-------------------------------
  [PALKEY_COLD]
  Name = Llave PAL fría
  NamePlural = Llaves PAL frías
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = La Llave PAL, helada: con el frío ha cambiado de forma y se ha vuelto azul. Si se calienta, volverá a la de antes. Úsala para sacarla o guardarla: solo en la mano le afecta la temperatura.
  #-------------------------------
  [PALKEY_HOT]
  Name = Llave PAL caliente
  NamePlural = Llaves PAL calientes
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = La Llave PAL, al rojo: con el calor ha cambiado de forma y se ha vuelto roja. Si se enfría, volverá a la de antes. Úsala para sacarla o guardarla: solo en la mano le afecta la temperatura.
  #-------------------------------
  [CARDBOARDBOXB]
  Name = Caja de cartón B
  NamePlural = Cajas de cartón B
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Otra caja de cartón, de las del almacén. Si te metes dentro y no te mueves, los guardias no te ven. Úsala otra vez para salir.
  #-------------------------------
  [CARDBOARDBOXC]
  Name = Caja de cartón C
  NamePlural = Cajas de cartón C
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = La caja de cartón de las casetas del campo nevado. Si te metes en ella en el camión, te llevan hasta allí. Úsala otra vez para salir.
  #-------------------------------
  [CHAFFGRENADE]
  Name = Granada chaff
  NamePlural = Granadas chaff
  Pocket = 1
  Price = 0
  FieldUse = Direct
  Description = Esparce láminas metálicas que bloquean durante un rato cámaras, puertas electrónicas... y tu radar.
  #-------------------------------
  [STUNGRENADE]
  Name = Granada aturdidora
  NamePlural = Granadas aturdidoras
  Pocket = 1
  Price = 0
  FieldUse = Direct
  Description = Un fogonazo cegador. Los guardias cercanos que la vean quedan aturdidos unos segundos.
  #-------------------------------
  [CIGARETTES]
  Name = Cigarrillos
  NamePlural = Cigarrillos
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Tabaco de contrabando, colado en la misión. El humo deja ver cosas que a simple vista no se ven...
  #-------------------------------
  [BINOCULARS]
  Name = Prismáticos
  NamePlural = Prismáticos
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Permiten mirar a lo lejos. Mueve la vista con [la cruceta].
  #-------------------------------
  [VIAL]
  Name = Vial
  NamePlural = Viales
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Jeringa de primeros auxilios: cura a todo el equipo. Se rellena descansando en un catre.
  #-------------------------------
  [C4]
  Name = C4
  NamePlural = C4
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Explosivo plástico. Vuela las paredes tapadas con cemento y el hielo de las puertas: ponte delante y pulsa [el A].
  #-------------------------------
  [OPTICALDISC]
  Name = Disco óptico
  NamePlural = Discos ópticos
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Se lo dio Baker. La única copia de todos los datos del ejercicio de Metal Gear.
  #-------------------------------
  [THERMALGOGGLES]
  Name = Gafas térmicas
  NamePlural = Gafas térmicas
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Gafas de visión térmica. Muestran el calor: rayos infrarrojos, trampas y Pokémon enterrados. Úsalas para ponértelas o quitártelas.
  #-------------------------------
  [MINEDETECTOR]
  Name = Detector de minas
  NamePlural = Detectores de minas
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Al llevarlo, los Voltorb y Electrode enterrados se muestran en la pantalla del radar.
  #-------------------------------
  [NIGHTVISIONGOGGLES]
  Name = Gafas de visión nocturna
  NamePlural = Gafas de visión nocturna
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Amplifican la poca luz que haya para ver en la oscuridad. Úsalas para ponértelas o quitártelas.
  #-------------------------------
  [INCUBATOR]
  Name = Kit de cría
  NamePlural = Kits de cría
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Seis cápsulas para Huevos, que eclosionan mientras caminas, y una guardería para dos Pokémon que pueden dejar Huevos.
  #-------------------------------
  [GASMASK]
  Name = Máscara de gas
  NamePlural = Máscaras de gas
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Filtra el aire: con ella puesta, Snake no gasta oxígeno en las zonas con gas. Úsala para ponértela o quitártela.
  #-------------------------------
  [KETCHUP]
  Name = Ketchup
  NamePlural = Ketchups
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Un bote de ketchup que te trajo Otacon a la celda. Espeso y rojo... casi como la sangre.
  #-------------------------------
  [WOLFSCARF]
  Name = Pañuelo de Wolf
  NamePlural = Pañuelos de Wolf
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = El pañuelo que Sniper Wolf le dio a Otacon. Aún conserva su olor. Úsalo para ponértelo o quitártelo.
  #-------------------------------
  [TIMEBOMB]
  Name = Bomba con temporizador
  NamePlural = Bombas con temporizador
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Una bomba con temporizador escondida entre tus cosas. Úsala para lanzarla lejos antes de que estalle.
  #-------------------------------
  [CLIMBROPE]
  Name = Cuerda de escalada
  NamePlural = Cuerdas de escalada
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Cuerda larga y resistente, con su mosquetón. Sirve para bajar haciendo rápel.
  #-------------------------------
  [STINGER]
  Name = Stinger
  NamePlural = Stinger
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Lanzamisiles portátil con guía por infrarrojos. Un arma eficaz contra el Hind... aunque esto sea un juego de Pokémon.
  #-------------------------------
  [CAMERA]
  Name = Cámara
  NamePlural = Cámaras
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = ¡Toma fotos siempre que quieras! Apunta con [la cruceta] y dispara con [el A].
  #-------------------------------
  [OUTFITBAG]
  Name = Petate
  NamePlural = Petates
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = La bolsa militar de Snake, con sus trajes. Úsala para cambiarte: la capucha del Muelle, el traje de infiltración, sin camiseta o el camuflaje óptico de Otacon (como un repelente: no te salen los Pokémon escondidos en la hierba).
  #-------------------------------
  [GIGANTAITE]
  Name = Gigamaxita
  NamePlural = Gigamaxitas
  Pocket = 1
  Price = 0
  Flags = MegaStone,Fling_80
  Description = Una megapiedra misteriosa cargada de energía Gigamax. Si la lleva un Pokémon que puede gigamaxizarse, megaevoluciona a su forma Gigamax.
  # las ofrendas de los legendarios de la isla Akun (el autor: premio de la torre VR; MGGuarida, guarida.rb; sus iconos, tools/ofrendas_iconos.py)
  [SILVERWING]
  Name = Ala Plateada
  NamePlural = Alas Plateadas
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Una pluma plateada que brilla como el mar de noche. Dicen que la deja un Pokémon que duerme en lo hondo del océano. Es una ofrenda.
  #-------------------------------
  [RAINBOWWING]
  Name = Ala Arcoíris
  NamePlural = Alas Arcoíris
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Una pluma que cambia de color con la luz, como un arcoíris. Dicen que la deja un Pokémon que vuela sobre las torres antiguas. Es una ofrenda.
  #-------------------------------
  [GSBALL]
  Name = GS Ball
  NamePlural = GS Balls
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Una Poké Ball dorada y plateada que no se puede abrir. Dicen que guarda el tiempo de los bosques. Es una ofrenda.
  #-------------------------------
  [ICEFEATHER]
  Name = Pluma Helada
  NamePlural = Plumas Heladas
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Una pluma fría como el hielo eterno. Dicen que la deja un pájaro que trae la nieve. Es una ofrenda.
  #-------------------------------
  [THUNDERFEATHER]
  Name = Pluma Trueno
  NamePlural = Plumas Trueno
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Una pluma que chisporrotea al tocarla. Dicen que la deja un pájaro que vive entre las tormentas. Es una ofrenda.
  #-------------------------------
  [FLAMEFEATHER]
  Name = Pluma Ígnea
  NamePlural = Plumas Ígneas
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Una pluma que nunca se enfría. Dicen que la deja un pájaro que duerme en los volcanes. Es una ofrenda.
  #-------------------------------
T
cards = (1..7).map do |n|
  <<~C
    [KEYCARD#{n}]
    Name = Tarjeta Nv#{n}
    NamePlural = Tarjetas Nv#{n}
    Pocket = 8
    Price = 0
    Flags = KeyItem
    Description = Tarjeta de seguridad de nivel #{n}. Abre las puertas de nivel #{n} o inferior.
  C
end
wr("items.txt", add(File.read("#{P}/items.txt", encoding: "UTF-8"), cards.join("#-------------------------------\n")))
puts "PBS aplicados"

# Pokemon Oscuros (los de Colosseum/XD, de serie en Essentials, que los deja aparte en "Shadow Pokémon backup"): solo el tipo Oscuro, para
# el equipo de Meryl controlada por Psycho Mantis (docs/mantis.md): con el aura y el tipo Oscuro en combate, pero con sus movimientos de
# siempre (sin los movimientos oscuros ni sus repertorios, Essentials les deja los suyos). Sin purificacion. (El compilador carga solos los types_*.)
require "fileutils"
FileUtils.cp("#{P}/Shadow Pokémon backup/types_shadow_pkmn.txt", "#{P}/types_shadow_pkmn.txt")
%w[moves_shadow_pkmn shadow_pokemon].each { |f| FileUtils.rm_f("#{P}/#{f}.txt") }

# El Hind D (MGS1, la azotea de la Torre B): un jefe unico, inventado para su combate (3 de tus Pokemon contra el; hind.rb), con su sprite de
# frente animado (tools/hind_combate.py) y movimientos que ya existen: Pin Misil (la ametralladora; con Encadenado, siempre 5 golpes), Bomba
# Iman (los misiles) y Tajo Aereo (el rotor); en sus fases, Vuelo y Onda Ignea (hind.rb). No se captura ni sale en la Pokedex
# (Flags = MGNoDex: hind.rb). En archivos aparte: el compilador lee tambien pokemon_*.txt y pokemon_metrics_*.txt
File.binwrite("#{P}/pokemon_mg.txt", <<~T.gsub(/\r?\n/, "\r\n"))
  # Especies propias de Pokémon Metal Gear (tools/pbs.rb)
  #-------------------------------
  [MISSINGNO]
  Name = MissingNo.
  Types = QMARKS
  BaseStats = 33,136,1,29,6,6
  GenderRatio = Genderless
  GrowthRate = Medium
  BaseExp = 3
  CatchRate = 29
  Happiness = 0
  Abilities = RUNAWAY
  Moves = 1,WATERGUN,1,SKYATTACK
  EggGroups = Undiscovered
  HatchSteps = 30720
  Height = 3.0
  Weight = 1590.8
  Color = White
  Shape = Head
  Category = ???
  Pokedex = Restos de los Pokémon que se borraron antes de que naciera el mundo. Nadie sabe qué aspecto tenían ni cuántos eran.
  Generation = 1
  Flags = Mythical
  #-------------------------------
  [HINDD]
  Name = Hind D
  Types = STEEL,FLYING
  BaseStats = 110,115,100,100,90,75
  GenderRatio = Genderless
  GrowthRate = Slow
  BaseExp = 270
  EVs = DEFENSE,3
  CatchRate = 3
  Happiness = 0
  Abilities = SKILLLINK
  Moves = 1,PINMISSILE,1,MAGNETBOMB,1,AIRSLASH
  EggGroups = Undiscovered
  HatchSteps = 30720
  Height = 17.5
  Weight = 999.9
  Color = Brown
  Shape = Winged
  Category = Cañonero
  Pokedex = Helicóptero de ataque Mil Mi-24 que Liquid Snake pilota en Shadow Moses. Su ametralladora y sus misiles barren cualquier azotea.
  Generation = 9
  Flags = MGNoDex
  #-------------------------------
  [REX]
  Name = Metal Gear REX
  Types = STEEL,ELECTRIC
  BaseStats = 120,125,130,55,110,90
  GenderRatio = Genderless
  GrowthRate = Slow
  BaseExp = 300
  EVs = DEFENSE,3
  CatchRate = 3
  Happiness = 0
  Abilities = FILTER
  Moves = 1,ZAPCANNON,1,MAGNETBOMB,1,EARTHQUAKE,1,FLASHCANNON
  EggGroups = Undiscovered
  HatchSteps = 30720
  Height = 25.0
  Weight = 999.9
  Color = Gray
  Shape = Bipedal
  Category = Andador nuclear
  Pokedex = El arma definitiva de ArmsTech: un andador blindado que dispara cabezas nucleares con su Railgun. Lo diseñaron para que ningún Pokémon pudiera pararlo.
  Generation = 9
  Flags = MGNoDex
T
File.binwrite("#{P}/pokemon_metrics_mg.txt", <<~T.gsub(/\r?\n/, "\r\n"))
  # Medidas de los sprites de las especies propias (tools/pbs.rb)
  #-------------------------------
  [MISSINGNO]
  BackSprite = 0,0
  FrontSprite = -6,5
  ShadowSprite = 0,0,0
  AnimationSpeed = 1,1
  #-------------------------------
  [HINDD]
  BackSprite = 0,0
  FrontSprite = 6,0
  FrontSpriteAltitude = 9
  ShadowSprite = 0,0,3
  AnimationSpeed = 1,1
  #-------------------------------
  [REX]
  BackSprite = 0,0
  FrontSprite = 0,0
  ShadowSprite = 0,0,0
  AnimationSpeed = 1,1
  #-------------------------------
  [MEWTWO,3]
  BackSprite = -12,48
  FrontSprite = 6,12
  ShadowSprite = 0,0,1
  AnimationSpeed = 1,1
T
File.binwrite("#{P}/pokemon_forms_mg.txt", <<~T.gsub(/\r?\n/, "\r\n"))
  # Formas propias de Pokémon Metal Gear (tools/pbs.rb)
  #-------------------------------
  [MEWTWO,3]
  FormName = Acorazado
  Generation = 8
T

# Las formas Gigamax como megaevoluciones (el Gigantamax Megas Pack de 4AllNighterGrinder64: CREDITOS.md), con una sola piedra, la Gigamaxita:
# sus datos, en los numeros de forma de los sprites Gigamax que ya trae el juego (pokemon_metrics_gmax.txt); sin las tres megas inventadas del
# pack (Greninja Ash, Marshadow y Zarude) y con Toxtricity Grave y Urshifu Fluido desde su forma 1
File.binwrite("#{P}/pokemon_forms_gigamax.txt", <<~T.gsub(/\r?\n/, "\r\n"))
  # Las formas Gigamax como megaevoluciones, con una sola piedra para todas, la Gigamaxita (tools/pbs.rb). Datos del Gigantamax Megas
  # Pack de 4AllNighterGrinder64 (CREDITOS.md), en los numeros de forma de los sprites Gigamax que ya trae el juego (pokemon_metrics_gmax.txt);
  # Toxtricity Grave y Urshifu Fluido, desde su forma 1 (UnmegaForm)
  #-------------------------------
  [VENUSAUR,2]
  FormName = Venusaur Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 80,122,123,40,130,130
  BaseExp = 313
  Abilities = LONGREACH
  HiddenAbilities = LONGREACH
  Height = 24.0
  Weight = 9999.9
  Pokedex = En combate, agita dos gruesas lianas. Si golpearan un edificio de diez plantas, lo derribarían sin ningún problema.
  Generation = 8
  #-------------------------------
  [CHARIZARD,3]
  FormName = Charizard Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 78,109,103,50,159,135
  BaseExp = 317
  Abilities = FLAMEBODY
  HiddenAbilities = FLAMEBODY
  Height = 28.0
  Weight = 9999.9
  Pokedex = La energía Gigamax ha dado lugar a este colosal Charizard de alas de fuego.
  Generation = 8
  #-------------------------------
  [BLASTOISE,2]
  FormName = Blastoise Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 79,100,127,30,149,145
  BaseExp = 315
  Abilities = STAMINA
  HiddenAbilities = STAMINA
  Height = 25.0
  Weight = 9999.9
  Pokedex = El agua que dispara su cañón central tiene potencia suficiente para abrir un agujero en una montaña.
  Generation = 8
  #-------------------------------
  [BUTTERFREE,1]
  FormName = Butterfree Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 60,25,80,100,120,100
  BaseExp = 284
  Abilities = TINTEDLENS
  HiddenAbilities = TINTEDLENS
  Height = 17.0
  Weight = 9999.9
  Pokedex = Sus escamas, de un brillo cegador y resistentes al veneno, están hechas de energía Gigamax cristalizada.
  Generation = 8
  #-------------------------------
  [PIKACHU,17]
  FormName = Pikachu Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 35,80,50,120,75,60
  BaseExp = 198
  Abilities = TRANSISTOR
  HiddenAbilities = TRANSISTOR
  Height = 21.0
  Weight = 9999.9
  Pokedex = Cuando golpea al rival con su cola en forma de rayo, le transmite una descarga como la de un relámpago.
  Generation = 8
  #-------------------------------
  [MEOWTH,3]
  FormName = Meowth Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 40,75,35,125,75,40
  BaseExp = 198
  Abilities = GOODASGOLD
  HiddenAbilities = GOODASGOLD
  Height = 33.0
  Weight = 9999.9
  Pokedex = Se cree que el dibujo que ha aparecido en su moneda gigante es la clave para desvelar los secretos del fenómeno Dinamax.
  Generation = 8
  #-------------------------------
  [MACHAMP,1]
  FormName = Machamp Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 90,170,105,55,75,110
  BaseExp = 303
  Abilities = PARENTALBOND
  HiddenAbilities = PARENTALBOND
  Height = 25.0
  Weight = 9999.9
  Pokedex = La energía Gigamax que recorre sus brazos hace que sus puñetazos golpeen como bombas.
  Generation = 8
  #-------------------------------
  [GENGAR,2]
  FormName = Gengar Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 60,170,95,130,65,80
  BaseExp = 300
  Abilities = EARTHEATER
  HiddenAbilities = EARTHEATER
  Height = 20.0
  Weight = 9999.9
  Pokedex = Se rumorea que su gigantesca boca no lleva a su cuerpo, lleno de energía maldita, sino directamente al más allá.
  Generation = 8
  #-------------------------------
  [KINGLER,1]
  FormName = Kingler Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 55,170,135,100,30,85
  BaseExp = 232
  Abilities = TOUGHCLAWS
  HiddenAbilities = TOUGHCLAWS
  Height = 19.0
  Weight = 9999.9
  Pokedex = La energía Gigamax ha hecho crecer su pinza izquierda hasta un tamaño descomunal. Puede pulverizar cualquier cosa.
  Generation = 8
  #-------------------------------
  [LAPRAS,1]
  FormName = Lapras Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 130,105,110,50,125,115
  BaseExp = 274
  Abilities = LIQUIDVOICE
  HiddenAbilities = LIQUIDVOICE
  Height = 24.0
  Weight = 9999.9
  Pokedex = Más de 5000 personas pueden viajar a la vez sobre su caparazón. Y es un viaje muy cómodo, sin el menor balanceo.
  Generation = 8
  #-------------------------------
  [EEVEE,2]
  FormName = Eevee Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 55,75,70,75,65,85
  BaseExp = 130
  Abilities = FURCOAT
  HiddenAbilities = FURCOAT
  Height = 18.0
  Weight = 9999.9
  Pokedex = Más cariñoso e inocente que nunca, intenta jugar con todo el que tiene cerca... y acaba aplastándolo con su enorme cuerpo.
  Generation = 8
  #-------------------------------
  [SNORLAX,1]
  FormName = Snorlax Gigamax
  MegaStone = GIGANTAITE
  Types = NORMAL,GRASS
  BaseStats = 160,130,75,30,85,160
  BaseExp = 278
  Abilities = COMATOSE
  HiddenAbilities = COMATOSE
  Height = 35.0
  Weight = 9999.9
  Pokedex = Tiene una fuerza aterradora y el tamaño de una montaña. Y se mueve más o menos lo mismo que una.
  Generation = 8
  #-------------------------------
  [GARBODOR,1]
  FormName = Garbodor Gigamax
  MegaStone = GIGANTAITE
  Types = STEEL,POISON
  BaseStats = 80,110,117,55,105,107
  BaseExp = 232
  Abilities = STEELYSPIRIT
  HiddenAbilities = STEELYSPIRIT
  Height = 21.0
  Weight = 9999.9
  Pokedex = Por la energía Gigamax, su gas tóxico se ha espesado tanto que forma masas con forma de juguetes desechados.
  Generation = 8
  #-------------------------------
  [MELMETAL,1]
  FormName = Melmetal Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 135,183,183,24,110,65
  BaseExp = 600
  Abilities = TRANSISTOR
  HiddenAbilities = TRANSISTOR
  Height = 25.0
  Weight = 9999.9
  Pokedex = En una tierra lejana hay leyendas de un gigante de un solo ojo. En realidad, era un Melmetal desbordado de energía Gigamax.
  Generation = 8
  #-------------------------------
  [RILLABOOM,1]
  FormName = Rillaboom Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 100,150,105,65,105,105
  BaseExp = 330
  Abilities = GRASSYSURGE
  HiddenAbilities = GRASSYSURGE
  Height = 28.0
  Weight = 9999.9
  Pokedex = La energía Gigamax ha convertido su tocón en una batería que parece un bosque.
  Generation = 8
  #-------------------------------
  [CINDERACE,1]
  FormName = Cinderace Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 80,145,90,140,95,80
  BaseExp = 330
  Abilities = LIBERO
  HiddenAbilities = LIBERO
  Height = 27.0
  Weight = 9999.9
  Pokedex = Imbuido de su espíritu de lucha, su gigantesco Balón Ígneo nunca falla y abrasa por completo a sus rivales.
  Generation = 8
  #-------------------------------
  [INTELEON,1]
  FormName = Inteleon Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 70,125,70,145,150,70
  BaseExp = 330
  Abilities = TECHNICIAN
  HiddenAbilities = TECHNICIAN
  Height = 40.0
  Weight = 9999.9
  Pokedex = Su Pistola Agua sale disparada a Mach 7. Al apuntar, mide el viento y la temperatura con la cresta de su cabeza.
  Generation = 8
  #-------------------------------
  [CORVIKNIGHT,1]
  FormName = Corviknight Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 98,112,130,57,53,145
  BaseExp = 330
  Abilities = MIRRORARMOR
  HiddenAbilities = MIRRORARMOR
  Height = 14.0
  Weight = 9999.9
  Pokedex = Imbuido de energía Gigamax, bate las alas con más fuerza que un huracán. Sus ráfagas se lo llevan todo por delante.
  Generation = 8
  #-------------------------------
  [ORBEETLE,1]
  FormName = Orbeetle Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 60,45,130,100,120,150
  BaseExp = 306
  Abilities = MAGICBOUNCE
  HiddenAbilities = MAGICBOUNCE
  Height = 14.0
  Weight = 9999.9
  Pokedex = Si usara hasta la última pizca de su poder, podría controlar la mente de todos los seres vivos de su alrededor.
  Generation = 8
  #-------------------------------
  [DREDNAW,1]
  FormName = Drednaw Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 90,145,120,84,68,78
  BaseExp = 240
  Abilities = STRONGJAW
  HiddenAbilities = STRONGJAW
  Height = 24.0
  Weight = 9999.9
  Pokedex = En Galar se cuenta que este Pokémon masticó una montaña y usó los escombros para detener una inundación.
  Generation = 8
  #-------------------------------
  [COALOSSAL,1]
  FormName = Coalossal Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 110,110,140,10,140,100
  BaseExp = 310
  Abilities = SANDSTREAM
  HiddenAbilities = SANDSTREAM
  Height = 42.0
  Weight = 9999.9
  Pokedex = Cuando un crudo invierno azotó Galar, este Pokémon hizo de estufa gigante y salvó muchas vidas.
  Generation = 8
  #-------------------------------
  [FLAPPLE,1]
  FormName = Flapple Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 70,130,100,110,95,80
  BaseExp = 240
  Abilities = HUSTLE
  HiddenAbilities = HUSTLE
  Height = 24.0
  Weight = 9999.9
  Pokedex = Si estira el cuello, desprende el fuerte aroma de su néctar. Es tan empalagoso que basta olerlo para que otros Pokémon se desmayen.
  Generation = 8
  #-------------------------------
  [APPLETUN,1]
  FormName = Appletun Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 110,85,125,30,110,125
  BaseExp = 240
  Abilities = THICKFAT
  HiddenAbilities = THICKFAT
  Height = 24.0
  Weight = 9999.9
  Pokedex = Por la energía Gigamax, su néctar se ha espesado. Al ser más viscoso, absorbe más daño que antes.
  Generation = 8
  #-------------------------------
  [SANDACONDA,1]
  FormName = Sandaconda Gigamax
  MegaStone = GIGANTAITE
  Types = GROUND,FLYING
  BaseStats = 72,142,135,106,70,85
  BaseExp = 240
  Abilities = SANDSTREAM
  HiddenAbilities = SANDSTREAM
  Height = 22.0
  Weight = 9999.9
  Pokedex = Su bolsa de arena ha crecido hasta un tamaño descomunal. Más de un millón de toneladas de arena giran alrededor de su cuerpo.
  Generation = 8
  #-------------------------------
  [TOXTRICITY,2]
  FormName = Toxtricity Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 75,82,90,121,144,90
  BaseExp = 252
  Abilities = PUNKROCK
  HiddenAbilities = PUNKROCK
  Height = 24.0
  Weight = 9999.9
  Pokedex = Su arma es su desbordante energía eléctrica. Puede acumular más electricidad que cualquier nube de tormenta.
  Generation = 8
  #-------------------------------
  [TOXTRICITY,3]
  FormName = Toxtricity Gigamax
  MegaStone = GIGANTAITE
  UnmegaForm = 1
  BaseStats = 75,82,90,121,144,90
  BaseExp = 252
  Abilities = SOUNDPROOF
  HiddenAbilities = SOUNDPROOF
  Height = 24.0
  Weight = 9999.9
  Pokedex = Su arma es su desbordante energía eléctrica. Puede acumular más electricidad que cualquier nube de tormenta.
  Generation = 8
  #-------------------------------
  [CENTISKORCH,1]
  FormName = Centiskorch Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 100,165,90,105,75,90
  BaseExp = 268
  Abilities = SPEEDBOOST
  HiddenAbilities = SPEEDBOOST
  Height = 75.0
  Weight = 9999.9
  Pokedex = El calor que desprende puede desestabilizar las corrientes de aire. A veces, incluso provoca tormentas.
  Generation = 8
  #-------------------------------
  [HATTERENE,1]
  FormName = Hatterene Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 57,110,95,49,166,133
  BaseExp = 310
  Abilities = QUEENLYMAJESTY
  HiddenAbilities = QUEENLYMAJESTY
  Height = 26.0
  Weight = 9999.9
  Pokedex = Lee las emociones de los seres vivos a más de 50 km. En cuanto percibe hostilidad, ataca. Algunos la llaman la Diosa de la Ira.
  Generation = 8
  #-------------------------------
  [GRIMMSNARL,1]
  FormName = Grimmsnarl Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 95,135,75,85,110,105
  BaseExp = 310
  Abilities = TANGLINGHAIR
  HiddenAbilities = TANGLINGHAIR
  Height = 26.0
  Weight = 9999.9
  Pokedex = La energía Gigamax le ha hecho brotar aún más pelo por todo el cuerpo. Con esa fuerza, puede saltar el edificio más alto del mundo.
  Generation = 8
  #-------------------------------
  [ALCREMIE,63]
  FormName = Alcremie Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 65,80,80,84,140,146
  BaseExp = 246
  Abilities = WELLBAKEDBODY
  HiddenAbilities = WELLBAKEDBODY
  Height = 30.0
  Weight = 9999.9
  Pokedex = De su cuerpo mana nata sin fin. La nata se endurece al recibir un golpe: cuanto más fuerte es, más dura se vuelve.
  Generation = 8
  #-------------------------------
  [COPPERAJAH,1]
  FormName = Copperajah Gigamax
  MegaStone = GIGANTAITE
  Types = WATER,STEEL
  BaseStats = 122,160,89,30,89,110
  BaseExp = 250
  Abilities = HEAVYMETAL
  HiddenAbilities = HEAVYMETAL
  Height = 23.0
  Weight = 9999.9
  Pokedex = Su trompa encierra tanto poder que, si lo liberase, la explosión arrasaría montañas y cambiaría el paisaje.
  Generation = 8
  #-------------------------------
  [DURALUDON,1]
  FormName = Duraludon Gigamax
  MegaStone = GIGANTAITE
  BaseStats = 70,155,135,90,110,75
  BaseExp = 274
  Abilities = MIRRORARMOR
  HiddenAbilities = MIRRORARMOR
  Height = 43.0
  Weight = 9999.9
  Pokedex = Ha crecido hasta parecer un rascacielos. Partes de su imponente cuerpo brillan por el exceso de energía.
  Generation = 8
  #-------------------------------
  [ETERNATUS,1]
  FormName = Eternatus Eternamax
  MegaStone = GIGANTAITE
  BaseStats = 140,149,119,124,149,119
  BaseExp = 690
  Abilities = CORROSION
  HiddenAbilities = CORROSION
  Height = 100.0
  Weight = 9999.9
  Pokedex = De su núcleo agrandado mana energía infinita, que deforma el espacio-tiempo a su alrededor.
  Generation = 8
  #-------------------------------
  [URSHIFU,2]
  FormName = Urshifu Brusco Gigamax
  MegaStone = GIGANTAITE
  Types = FIGHTING,DARK
  BaseStats = 100,180,120,110,60,80
  BaseExp = 350
  Abilities = UNSEENFIST
  HiddenAbilities = UNSEENFIST
  Height = 26.0
  Weight = 9999.9
  Pokedex = Lo llaman la encarnación de la ira. Se dice que su expresión aterradora y su grito librarán al mundo del mal.
  Generation = 8
  #-------------------------------
  [URSHIFU,3]
  FormName = Urshifu Fluido Gigamax
  MegaStone = GIGANTAITE
  UnmegaForm = 1
  Types = FIGHTING,WATER
  BaseStats = 100,100,105,180,60,105
  BaseExp = 350
  Abilities = TECHNICIAN
  HiddenAbilities = TECHNICIAN
  Height = 29.0
  Weight = 9999.9
  Pokedex = Mientras espera el momento de desatar su poder Gigamax, se mantiene sobre una pierna en una postura perfecta. Ni se inmuta.
  Generation = 8
T
puts "Hind D listo"
