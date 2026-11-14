# Aplica todos los cambios de PBS del juego partiendo de tools/orig/. Uso: ruby tools/pbs.rb
O = "tools/orig"; P = "game/PBS"
def rd(f) = File.read("#{O}/#{f}", encoding: "UTF-8")
def wr(f, s) = File.binwrite("#{P}/#{f}", s)
def add(s, block) = s.sub(/\r?\n?\z/, "\r\n") + "#-------------------------------\r\n" + block.gsub(/\r?\n/, "\r\n")

md = rd("metadata.txt").sub("Home = 3,7,5,8", "Home = 76,8,44,8").sub("StorageCreator = Bill", "StorageCreator = Mei Ling")   # (ella guarda los datos:
                                                                                                                             #   tambien a los Pokemon)
md = md.sub("WildBattleBGM = Battle wild", "WildBattleBGM = Combate salvaje")   # "Ninja Mode" de MGS VR Missions (MIDI de fans, tools/mid_src/Ninja_Mode.mid)
md = md.sub("TrainerType = POKEMONTRAINER_Red", "TrainerType = SNAKE").sub("WalkCharset = trainer_POKEMONTRAINER_Red", "WalkCharset = snake_walk").sub("RunCharset = boy_run", "RunCharset = snake_crouch")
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
  BattleBack = hangar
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
  BattleBack = heliport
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
T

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
  [MERYL]
  Name = Mujer
  Gender = Female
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
  [SNIPERWOLF]
  Name = Sniper
  Gender = Female
  BaseMoney = 100
  BattleBGM = Combate jefe
T

wr("trainers.txt", add(rd("trainers.txt"), <<~T))
  [GENOMESOLDIER,Alfa]
  LoseText = ¡Ugh...! ¿Qué ha sido eso...?
  Pokemon = ZUBAT,2
  Pokemon = HOUNDOUR,3
  #-------------------------------
  [GENOMESOLDIER,Bravo]
  LoseText = Tenía que haber pedido refuerzos...
  Pokemon = VOLTORB,2
  #-------------------------------
  [GENOMESOLDIER,Charlie]
  LoseText = Zzz... ¿eh? ¿Qué...?
  Pokemon = ZUBAT,2
  #-------------------------------
  [GENOMESOLDIER,Delta]
  LoseText = ¡La puerta...! Tenía que vigilar la puerta...
  Pokemon = SNOVER,3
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
  Pokemon = SNORUNT,4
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
  Pokemon = MAKUHITA,9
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
  Pokemon = GRIMER,24
  Pokemon = ELECTRIKE,24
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
  Pokemon = ZUBAT,14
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
  Pokemon = KECLEON,34
  #-------------------------------
  [GENOMESOLDIER,Bravo 2]
  LoseText = Era un camuflaje perfecto...
  Pokemon = ZORUA,29
  Pokemon = HAUNTER,33
  #-------------------------------
  [GENOMESOLDIER,Charlie 2]
  LoseText = Ni siendo invisibles...
  Pokemon = NINJASK,33
  Pokemon = SABLEYE,33
  #-------------------------------
  [GENOMESOLDIER,Delta 2]
  LoseText = Sigue, Snake... En el campo nevado te espera ella.
  Pokemon = MIMIKYU,34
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
  [SNIPERWOLF,Wolf]
  LoseText = Yo... he esperado este momento...
  Pokemon = LYCANROC,34
      Form = 1
  Pokemon = MIGHTYENA,34
  Pokemon = HOUNDOOM,35
  Pokemon = MANECTRIC,35
  Pokemon = DECIDUEYE,36
  Pokemon = INTELEON,38
      Ability = SNIPER
      Item = SCOPELENS
      Moves = SNIPESHOT,ICEBEAM,UTURN,SUCKERPUNCH
T

wr("encounters.txt", add(rd("encounters.txt"), <<~T))
  [076] # Shadow Moses Dock
  Land,7
      40,ZUBAT,2,3
      30,KRABBY,2,3
      20,SHELLDER,2,3
      10,MAGNEMITE,3
  #-------------------------------
  [077] # Shadow Moses Heliport (hierba alta nevada a la derecha)
  Land,21
      30,SNORUNT,5,6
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
      25,CUBCHOO,14,16
      20,VANILLITE,14,16
      20,SNEASEL,14,16
      15,SNOVER,14,16
      10,SWINUB,14,16
      10,SNORUNT,14,16
  #-------------------------------
  [087] # Basement B1 Duct
  Cave,4
      100,ZUBAT,8,9
  #-------------------------------
  [098] # Cave (la cueva de los lobos de Sniper Wolf: pocas especies por ahora, mas al avanzar la historia; Rockruff, el raro)
  Cave,6
      30,ZUBAT,22,24
      25,POOCHYENA,22,24
      20,WOOBAT,22,24
      20,ROGGENROLA,22,25
      5,ROCKRUFF,23,25
  #-------------------------------
  [089] # Basement B2 South (en los pasillos, no en la sala de Ocelot: salvajes.rb)
  Cave,8
      30,MAGNEMITE,13,15
      25,GEODUDE,14,16
      25,KLINK,14,16
      20,ARON,14,16
  #-------------------------------
  [106] # Comm Tower B Stairs (sin soldados: salvajes de antenas y electricidad, que se ven por el mapa; Rotom, el raro)
  Cave,8
      30,MAGNEMITE,29,31
      25,VOLTORB,29,31
      20,ELEKID,29,31
      20,MAGNETON,31,32
      5,ROTOM,31
  #-------------------------------
  [108] # Comm Tower B Base (la planta baja, sin luz: salvajes de lo oscuro y del frio del campo nevado, que se ven por el mapa; Absol, el raro)
  Cave,8
      30,GOLBAT,31,33
      25,SNEASEL,31,33
      20,MURKROW,31,33
      20,SNORUNT,31,32
      5,ABSOL,33
  #-------------------------------
  [109] # Comm Tower B Passage (el pasillo al campo nevado: los mismos)
  Cave,8
      30,GOLBAT,31,33
      25,SNEASEL,31,33
      20,MURKROW,31,33
      20,SNORUNT,31,32
      5,ABSOL,33
  #-------------------------------
  [110] # Snowfield (las tres zonas de hierba alta nevada; no durante la caza de Sniper Wolf: Beartic y Glalie, los raros)
  Land,21
      25,SNOVER,33,35
      20,PILOSWINE,33,35
      20,SNEASEL,33,35
      15,VANILLISH,33,35
      10,CUBCHOO,33,34
      5,BEARTIC,35,36
      5,GLALIE,35,36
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
  Flags = KeyItem
  Description = La llave que Baker le dio a Meryl. Es una de las tres que hacen falta para anular el código de lanzamiento de las cabezas nucleares.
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
  Description = La caja de cartón de las casetas del campo nevado. Metido en ella en el camión, te lleva hasta allí. Úsala otra vez para salir.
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
  Description = Permiten mirar a lo lejos. Mueve la vista con la cruceta.
  #-------------------------------
  [VIAL]
  Name = Vial
  NamePlural = Viales
  Pocket = 8
  Price = 0
  FieldUse = Direct
  Flags = KeyItem
  Description = Jeringa de primeros auxilios: cura a todo el equipo. Se rellena en las carpas médicas.
  #-------------------------------
  [C4]
  Name = C4
  NamePlural = C4
  Pocket = 8
  Price = 0
  Flags = KeyItem
  Description = Explosivo plástico. Vuela las paredes tapadas con cemento: ponte delante de la pared y pulsa el botón A.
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
  Description = Al llevarlo, los Voltorb enterrados se muestran en la pantalla del radar.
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
  Description = Una bomba con temporizador escondida entre tu equipo. Úsala para lanzarla lejos antes de que estalle.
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
  Description = ¡Toma fotos siempre que quieras! Apunta con la cruceta y dispara con el botón A.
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
T
File.binwrite("#{P}/pokemon_metrics_mg.txt", <<~T.gsub(/\r?\n/, "\r\n"))
  # Medidas de los sprites de las especies propias (tools/pbs.rb)
  #-------------------------------
  [HINDD]
  BackSprite = 0,0
  FrontSprite = 6,0
  FrontSpriteAltitude = 9
  ShadowSprite = 0,0,3
  AnimationSpeed = 1,1
T
puts "Hind D listo"
