# Créditos — Pokémon Metal Gear (fangame personal, no comercial)

Un fangame de **Alberto Oishii**. Basado en METAL GEAR SOLID de **Hideo Kojima**.


## Licencia
Lo hecho para este proyecto (código, mapas, gráficos y textos propios, herramientas de `tools/`) se publica con la licencia
**Creative Commons Atribución-NoComercial-CompartirIgual 4.0 Internacional (CC BY-NC-SA 4.0)**: texto completo en `LICENSE.txt`
(https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). Se puede compartir y adaptar citando al autor, sin uso comercial y con
la misma licencia. No cubre lo que no es nuestro: Pokémon (Nintendo/Game Freak/The Pokémon Company) y Metal Gear (Konami) siguen
siendo de sus dueños, y los recursos de terceros de esta lista mantienen la licencia y las condiciones de sus autores.

## Música (versiones MIDI hechas por fans, descargadas de https://www.vgmusic.com/music/console/sony/ps1/)
Composiciones originales de Metal Gear Solid (Konami), música de Kazuki Muraoka y otros.
- `Intro submarino.mid` — "Introduction", secuenciado por Jay Payne (mgs-Introduction.mid)
- `Prologo.ogg` — "Prologue" (banda sonora original de Metal Gear Solid, aportado por el autor): intro del submarino
- `The Best is Yet to Come.ogg` — "The Best is Yet to Come" (banda sonora original de Metal Gear Solid, de Rika Muranaka, con la voz de Aoife
  Ní Fhearraigh; aportado por el autor): las escenas de Meryl (Wolf la hiere en el Pasillo; Snake y Otacon hablan de ella en la Torre B)
- `Alerta.mid` — "Encounter", secuenciado por Jay Payne (mgs-Encounter-rv2.mid)
- `Hind D.mid` — "Hind D", secuenciado por Jay Payne (mgs-HindD-rv3.mid)
- `Muelle.mid` — "Cavern", secuencia de "KM" (MGS_Cavern-KM_GM.mid)
- `Combate Genoma.mid` — "Duel (Genome Remix)" (Metal_Gear_Solid_Battle_Theme_remix.mid), autor no indicado en el archivo
- Fanfarrias y temas de victoria: los originales de Pokémon Essentials (pendiente buscar unos de MGS; los recortes MIDI probados están en tools/orig/ME_mgs)
- `Evasion.mid` — tema original del proyecto (tools/music_alert.py)
- `Combate legendario.mid` — "Secret Boss" de Metal Gear Solid 2, secuenciado por James Young (2001; MGS2SecretBoss.mid, de la colección del autor del juego). El archivo lleva la nota «Don't Steal My Work»: se usa con su crédito, sin atribuírnoslo (guardada para un combate contra un legendario; de momento, sin usar)
- `Mantis.mid` — "Battle with Psycho Mantis - Mantis' Hymn", secuenciado por William Ascenzo (Mantis_Hymn.mid): el hilo musical del control mental de Psycho Mantis
- `Sala del Comandante.mid` — "Colloseo", la de la Sala del Comandante (compuesta por Norihiko Hibino), secuenciado por Ian Bennett (bman_psx_mgs_colloseo.mid)
- `Combate jefe.mid` — "Battle Against Anubious (Distorted Version)" de Metal Gear Solid 2 (Konami), secuenciado por James Young (vgmusic.com, MGS2Boss.mid; aportado por el autor): combate contra Ocelot
- `Duel.mid` — "Duel" de Metal Gear Solid (Kazuki Muraoka, Konami), secuenciado por Jay Payne (vgmusic.com, mgs-Duel.mid; aportado por el autor): la pelea con el tanque de Raven
- `Huida.mid` — "Escape" de Metal Gear Solid (Kazuki Muraoka, Konami), secuenciado por Jay Payne (vgmusic.com, mgs-Escape.mid; aportado por el autor): la huida en jeep por el túnel
- `Enclosure.mid` — "Enclosure" de Metal Gear Solid (Kazuki Muraoka, Konami), secuenciado por Jay Payne (1999; enclosure.mid, aportado por el autor): la llamada de Naomi en la bajada del montacargas, con la llave caliente; suena una vez (ME), sin bucle

## Motor y plugins
- Pokémon Essentials v21.1 (Maruno y colaboradores) sobre mkxp-z
- v21.1 Hotfixes, Deluxe Battle Kit y Animated Pokémon System (Lucidious89 y colaboradores)
- Sprites animados de Pokémon: proyectos de la comunidad (Smogon y otros; ver créditos del Animated Pokémon System)
- Animaciones de los movimientos y sus sonidos (1.490 animaciones, Graphics/Animations y Audio/SE PRSFX), de Pokémon Essentials BES (PokeLiberty, https://github.com/PokeLiberty/Essentials-BES): Pokémon Reborn Team; Gen 8 Animation Project (StCooler, DarrylBD99, WolfPP, ardicoozer, riddlemeree); Gen 9 Animation Project (KRLW890 y Nut0066, con Toxillian, QuahogTheCreator, Lcorp y Shashu-Greninja); josmancia, julieharu y sakDayne. Recopilación de BES: Pira y Clara. La Explosión, la de antes: la de Pokémon Essentials de serie (tools/anim_antiguas.py). La entrada de los Pokémon Oscuros es su Niebla (Reborn) con la niebla recoloreada en morado (tools/aura_oscura.py).
- Caruban's Dynamic Darkness v1.2.1 (Caruban; publicado en Relic Castle, https://www.reliccastle.com/resources/1471/, ya cerrado: copia sin modificar del plugin tomada de un repositorio público de GitHub) con la configuración del juego: la oscuridad de los conductos con el círculo de luz
- Visible Overworld Wild Encounters 20.0.0.5 (derFischae, https://github.com/VisibleOverworldWildEncounters/Visible-Overworld-Wild-Encounters-V20) y su complemento Remove Poke Events On Load Save Transfer (TrankerGolD): los salvajes visibles en los conductos
- Modular UI Scenes 2.0.9 y Enhanced Pokemon UI 1.0.6 (Lucidious89, https://reliccastle.com/resources/1325/ y /1387/; las versiones de La Base de Sky) y Pokedex Data Page 2.0.4 (Lucidious89, Skyflyer y DPertierra): el resumen, las cajas y la página de datos de la Pokédex. [SV] Summary Screen 1.3 (Shashu-Greninja, GameUIDatabase y Lucidious89; https://eeveeexpo.com/resources/1768/), con Better Bitmaps (Marin) y sus textos traducidos en Text_spanish_core. Sus gráficos, recoloreados al códec y a nuestra Pokédex (tools/ui_resumen.py)
- Generation 9 Pack v3.3.8 para Essentials v21.1 (Eevee Expo, https://eeveeexpo.com/resources/1101/): Pokémon, formas y megas de Leyendas: Arceus, Escarlata/Púrpura y Leyendas: Z-A, sus movimientos, habilidades y objetos, gritos, iconos de objetos y sprites. Scripts: Caruban, Lucidious89, Eskiss, StCooler, PorousMist y curryofthepast; PBS: Caruban, Lucidious89, PorousMist, DJChaos, Futuresushi; sprites e iconos: ver su Credits.txt (work/gen9/ext/Credits.txt)
- [DBK] SOS Battles 1.1.2 (Lucidious89, https://eeveeexpo.com/resources/1473/; descarga de su página de tutoriales): las llamadas de ayuda de los
  salvajes y los combates contra Pokémon dominantes, solo donde se piden (el Lycanroc dominante de la Cueva); sus textos, traducidos
- Gigantamax Megas Pack v2.0 para el Gen 9 Pack y el DBK (Eevee Expo, https://eeveeexpo.com/resources/1744/): las formas Gigamax como megaevoluciones, con su megapiedra universal (la Gigamaxita), sus estadísticas y habilidades (game/PBS/pokemon_forms_gigamax.txt, de tools/pbs.rb; los sprites, los Gigamax que ya trae el Gen 9 Pack) y el icono de la Gigamaxita (Graphics/Items/GIGANTAITE.png). Organización: Hazy Crazy / 4AllNighterGrinder64; la base de las megapiedras: Lucidious89

## Textos
- Nombres y descripciones oficiales en español: PokéAPI (https://github.com/PokeAPI/pokeapi, datos en data/v2/csv)
- Categorías, entradas de la Pokédex y descripciones de la 9.ª generación en español: La Base de Sky (Skyflyer, DPertierra y colaboradores; https://github.com/SkyFangames/La-Base-de-Sky), licencia CC BY-NC-SA 4.0: esos textos se mantienen con la misma licencia
- Nombres de Leyendas: Z-A y formas que faltaban: WikiDex (https://www.wikidex.net)

## Gráficos
- Kit Essentials-BW (Eronan, https://github.com/Eronan/Essentials-BW): marcos de texto, trama de la Mochila, hierba alta nevada, las rocas del Cañón (Outdoor_winter) la animación de los objetos clave ("BW Get Key Item" de KleinStudio, adaptada) con su halo (keyitembg, recoloreado al verde del códec), la melodía de objeto clave de BW2 (BW2GetKeyItem, en ME/Key item get), las huellas en la nieve (Klein Footprints, footset, engordadas y hundidas), las ondas del agua a los pies (Klein Water Bubbles, water.png, en nuestros colores), el fondo de la animación de las MO (hiddenMovebg, en el verde del códec), la interfaz de combate (los recuadros de vida enemyBox y playerBox, su "Lv." traducido a "Nv.", la Poké Ball de capturado y la trama de puntos de los botones, recoloreados al códec), las escenas de evolución, eclosión y Salón de la Fama ("BW Evolution Scene", "BW Egg Hatching" y "BW Hall of Fame" de KleinStudio, adaptadas: franjas animadas, luz, barras y dibujos de los tipos, recoloreados) y otros recursos de Blanco/Negro adaptados
- Iconos de tipo del combate (los cuadrados, `types_mini`): los del [SV] Summary Screen (Shashu-Greninja, GameUIDatabase; https://eeveeexpo.com/resources/1768/), los mismos del resumen. Iconos de tipo de la Pokédex en español: La Base de Sky. Iconos de estado en español (DOR, ENV, QUE, PAR, CON): La Base de Sky. La Base de Sky (Skyflyer y DPertierra, https://github.com/SkyFangames/La-Base-de-Sky), licencia CC BY-NC-SA 4.0: sus recursos y nuestras adaptaciones de ellos se comparten con la misma licencia
- Incubadora: plugin "Incubator" para Essentials (Kyu, Clara, Turner y Bergium; EeveeExpo, https://eeveeexpo.com/threads/3639/), adaptado a v21.1 y recoloreado (gráficos y código); el huevo animado de Blanco/Negro, del kit Essentials-BW
- Consola con pantalla de ondas (con la pantalla cambiada por el conmutador de alto voltaje) del B2: "Gen 5 interior tileset" de **Akizakura16, Shiney570 y UltimoSpriter** (Eevee Expo)
- Mostradores modulares (mesas en L de las oficinas del B1 del almacén, dibujados en código con sus colores y su forma, el frente en gris) , portátiles vistos de lado, taquillas, librerías, armarios y cajoneras (B1 del almacén), y los papeles sueltos y escritos (laboratorio de Otacon y mesas del vigilante): "Gen 5 interior tileset" de **Akizakura16, Shiney570 y UltimoSpriter** (Eevee Expo)
- Máquina blanca de laboratorio de la sala de máquinas (B2 del almacén, apagada de color): tileset "Interior general" de Pokémon Essentials
- Ordenador de tubo con torre y portapapeles de las mesas de oficina (B2 del almacén): tileset "Interior general" de Pokémon Essentials (estilo Rojo Fuego/Verde Hoja)
- Portátil de frente de las mesas del vigilante (B1 y la sala de la celda, en gris acero): hoja de interiores "Interior1" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra)
- Estatuas de Pokémon de la Sala del Comandante: sus sprites de mapa (los del "Generation 9 Resource Pack", ver abajo) pasados a mármol (tools/estatua_pokemon.py)
- La Cueva: la roca (paredes, esquinas, bocas de cueva y salientes oscuros), el suelo de tierra y sus manchas, las rocas sueltas, el hielo, el suelo helado con sus campos de nieve y charcos y las rocas nevadas (de la Cueva Glaciada), de la hoja de cueva "Cueva1" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra), compuesta con las piezas de las cuevas de Pokémon Blanco/Negro sacadas por **DegelAlex** ("Pokemon BW Cave Tileset", https://www.deviantart.com/degelalex/art/Pokemon-BW-Cave-Tileset-857263677, libre con créditos); colocadas como en los mapas de Añil (tools/blocks/bw_cave.py) y apagadas de color
- El metal fundido de los fosos del alto horno: la lava animada ("Lava", textura y borde) de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra; su autor original no figura en sus créditos), recoloreada a metal fundido y su borde a acero oxidado (tools/foso_metal.py)
- Las piedras de paso de la sala de agua del ultraespacio: la textura de la roca en el agua de la hoja "Exterior1" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra), recoloreada sobre una forma plana nueva (tools/blocks/ultra_blocks.py)
- El bosque de los lagos de la visión de Mew (laboratorio secreto): la hierba, los árboles redondos y los abetos, el lago con su orilla y las flores, de la hoja de exterior "ExteriorBosqueCeleste" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra), apagadas de color (tools/blocks/bosque_mew_blocks.py); su hierba alta, la del kit **Essentials-BW** en su versión de verano (Outdoor_summer), la misma de la nevada del Cañón
- Los investigadores de la visión de Mew (el bosque de los lagos y el laboratorio secreto): los personajes con bata BW066 y BW067 del kit **Essentials-BW** (Eronan, https://github.com/Eronan/Essentials-BW), tal cual (cientifico_bw y cientifica_bw)
- El agua y la cascada del Pasaje subterráneo (el río de aguas residuales radiactivas) y el agua del foso de la base de REX: el agua de cueva ("Agua cueva", con su borde) y la cascada de cueva ("catarataCueva"), autotiles animados de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra; piezas al estilo de las cuevas de Pokémon Blanco/Negro, cuyo autor no figura en sus créditos), recoloreadas a verde apagado y el borde a acero (tools/blocks/pasaje_blocks.py)
- Las flores del corro de la Roca Musgo (bosque de la isla Akun) y de la Roca Hielo: las flores animadas amarilla y azul ("florAmarilla", "florAzul") de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra), apagadas de color; las heladas, la azul en azules de hielo con escarcha. Las dos rocas, la roca de montaña del kit **Essentials-BW** (Outdoor_winter), con musgo y helada (tools/blocks/nieve.py, evo_rocks)
- Los cristales de hielo de las laderas altas de la isla Akun: los cristales de la hoja de cueva "Cueva1" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra), en los azules del hielo (tools/blocks/laderas_blocks.py)
- El suelo del alto horno (la chapa con tornillos), la rejilla de sus pasarelas, las rejillas de ventilación y el arco de tubos de sus paredes: de la hoja "Interior1" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra; piezas al estilo de la guarida Rocket de Oro HeartGold y Plata SoulSilver, de Game Freak, cuyo autor no figura en sus créditos), recoloreadas a óxido (tools/blocks/horno.py)
- La cara de los acantilados del Cañón y de la salida en trineo (y de la costa de la isla de Mewtwo, en preparación) y la boca de la cueva marina de la costa: el bloque de roca, la tira de roca de los lados de su meseta nevada y la boca de cueva de la hoja de exterior "Exterior1" de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra), colocados como en sus mapas y recoloreados a la roca de cada sitio (tools/blocks/acantilado.py)
- El globo con corazón de los Pokémon (los perros de Meryl en la Cueva): "Follower_Emote2" y su animación "Heart bubble" de **Following Pokemon EX** (Golisopod User, Thundaga y colaboradores; https://eeveeexpo.com/resources/516/), tal como los trae **Pokémon Añil** (tools/emote_corazon.py)
- La Cueva: la nube de polvo de los salvajes (cavePheno, del script de fenómenos de KleinStudio), el fondo de combate de cueva y la roca de Fuerza (recoloreada en gris), del kit Essentials-BW (Eronan, https://github.com/Eronan/Essentials-BW), apagados de color; música "Cave" de Pokémon Essentials
- Librerías de madera con sus libros, lámparas de mesa y pedestales de las estatuas (Sala del Comandante): "Gen 5 interior tileset" de **Akizakura16, Shiney570 y UltimoSpriter** (Eevee Expo)
- PC de Pokémon Blanco/Negro (carpa médica) y papelera (celda del Jefe DARPA, recoloreada): "Gen 5 interior tileset" de **Akizakura16, Shiney570 y UltimoSpriter**, recopilado en Eevee Expo (https://eeveeexpo.com/resources/15/)
- Torre de comunicaciones A: el material de obra de los pisos (las vigas largas tumbadas, las vigas apiladas, las dos con la viga cruzada, la señal de rayas, el caballete de peligro y el cono), a sus píxeles y más grisáceos, de "PkmnBlackWhiteSet" del kit Essentials-BW (Eronan, https://github.com/Eronan/Essentials-BW; Pokémon Blanco/Negro, Game Freak); las escaleras entre pisos, dibujadas sobre la escalera oscura de "ETS v2.5" (tileset de Blanco/Negro, referencias/bw_tilesets)
- Icono de la Cuerda de escalada: el de la Cuerda Huida de Pokémon (Game Freak; de Pokémon Essentials), recoloreado en verde oliva y con un mosquetón
- Sprites de mapa de los Pokémon (Graphics/Characters/Followers, estilo HGSS): del "Generation 9 Resource Pack" para Essentials v21.1 (Eevee Expo, https://eeveeexpo.com/resources/1101/). Generaciones 1-5: MissingLukey, help-14 y otros; Gen 6: princess-pheonix, LunarDusk, Wolfang62; Gen 7: Larry Turbo, princess-pheonix; Gen 8: SageDeoxys, Wolfang62, LarryTurbo, tammyclaydon; PLA: Boonzeet, DarkusShadow, princess-phoenix, Ezeart, WolfPP; Gen 9: Azria, DarkusShadow, EduarPokeN, Carmanekko, StarWolff, Caruban
- Mapas de referencia de Shadow Moses: VGCartography (solo como guía para dibujar los mapas)
- Carteles del laboratorio de Otacon: versiones en pixel art (Gemini) de la portada de Policenauts y de una ilustración de Zone of the Enders: The 2nd Runner MARS (Konami; aportadas por el autor, referencias/poster_*.png)
- Iconos de las tarjetas de acceso (Ticket Aurora), de los prismáticos y las gafas térmicas (Silph Scope) y del disco óptico (disco de MT de tipo Acero): iconos de objetos de Pokémon incluidos en Pokémon Essentials, recoloreados (tools/item_icons.py)
- Sprite de combate de Meryl controlada por Mantis (MERYLMANTIS): pixel art (Gemini) sobre la ilustración oficial de Meryl de Yoji Shinkawa para Metal Gear Solid (Konami; aportada por el autor, referencias/meryl_shinkawa.png), con los ojos en blanco, una Poké Ball en vez de la pistola y el tatuaje de FOX-HOUND en el brazo (referencias/foxhound_tatuaje.png, aportada por el autor)
- Sniper Wolf: sprite de mapa (sobre el de Meryl), sprite de combate y busto en pixel art (Gemini) sobre la ilustración oficial de Yoji Shinkawa para Metal Gear Solid (Konami), su modelo del juego y una figura de IL_PADDYY (aportadas por el autor, referencias/wolf_*); en el busto, la boca del cañón del PSG-1, a mano
- Hind D de combate (HINDD): sprite en pixel art (Gemini) del Mil Mi-24 Hind-D de Metal Gear Solid (Konami), con el rotor animado aquí (tools/hind_combate.py); su grito, el rotor sintetizado del proyecto
- Fondo de combate de la Cueva de los lobos: pixel art (Gemini) en el estilo de los fondos de Blanco/Negro, con la roca de nuestro mapa de la
  Cueva de referencia (work/gemini/gen_fondo_cueva.sh), y su suelo de abajo continuado (tools/battle/fondo_completo.py)
- Fondo de combate de la azotea de la Torre B: pixel art (Gemini) a partir del fondo del helipuerto; sus plataformas, las del helipuerto con el borde de hormigón (tools/battle/fondo_azotea.py)
- Mewtwo Acorazado (`[MEWTWO,3]`, en los combates y escenas con Liquid): sprite de mapa (`Followers/MEWTWO_3.png`, `mewtwoarmor.png`) de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra); sprite animado de combate (`Front/MEWTWO_3.png`, sobre la animación de Mewtwo de Blanco/Negro): pixel art (Gemini) a partir de las referencias aportadas por el autor (`referencias/mewtwo_armored_ref*.png`)
- MissingNo. (`MISSINGNO`): frente y espaldas (`Pokemon/Front/MISSINGNO.png`, `Back/MISSINGNO.png`), a partir de las referencias aportadas por el autor (sprite clásico de *Pokémon Rojo/Azul*, Game Freak / Nintendo) con animación glitch; icono (`Icons/MISSINGNO.png`), del muñeco de Sustituto (`substitute.png`, Game Freak / Pokémon Essentials); sprite de mapa (`Followers/MISSINGNO.png`), `cooltrainer_m.png` de *Pokémon Rojo/Azul* (Game Freak, vía `pret/pokered`, https://github.com/pret/pokered)
- Sprites de los campeones para las VR Missions (`Graphics/Trainers/VR_*.png`, `POKEMONTRAINER_Red.png` y `Graphics/Characters/trainer_VR_*.png`, de The Spriters Resource): "Trainers" de Pokémon Negro 2/Blanco 2 y "Overworld - Rosa", ripeados por **redblueyellow**; "Overworld - Nate", ripeado por **Dazz**; "Overworld Entities" de Pokémon Negro 2/Blanco 2 y de Pokémon Negro/Blanco y "Trainers" de Pokémon Negro/Blanco, ripeados por **Barubary**; `trainer_VR_BRUNO.png` y `trainer_VR_AURA.png` (estilo B/N), de **Zender1752** (DeviantArt); "Friendly Characters - Hero (M_F) Overworld" de Pokémon Negro/Blanco (Hilbert en el mapa, `trainer_VR_HILBERT.png`), sin firma en la hoja; y `VR_OAK.png`, `trainer_VR_OAK.png`, `VR_HOJA.png`, `trainer_VR_HOJA.png`, `trainer_VR_ROJO.png` y `trainer_POKEMONTRAINER_Red.png`, de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra); y `VR_ECO.png`, `trainer_VR_ECO.png`, `VR_KRIS.png` y `trainer_VR_KRIS.png`, de **Pokémon GS Vitro** (Horo, Clara, SrGio y colaboradores)
- Sonidos del camión (la puerta, el motor y el frenazo, en los viajes con las cajas de cartón): los del camión de la mudanza de Pokémon Esmeralda (Game Freak, Nintendo), del banco de sonido "Pokemon Emerald Soundfont" de **Machopoliveira24** (https://www.polyphone.io/en/soundfonts/instrument-sets/1540-pokemon-emerald, uso personal; tools/sonidos_camion.py)
- Barra de la animación VS de Ocelot: la de ROCKETBOSS (hgss_vsBar) y el rótulo VS de Pokémon Essentials, recoloreada (tools/vs_trainer.py)

## Imágenes reales (conversaciones con Baker y Otacon; dominio público, gobierno de EE. UU., vía Wikimedia Commons; tools/clips.py)
- Lanzamiento de prueba de un Minuteman III (GT 245, Vandenberg, 9-2-2023): U.S. Space Force, SSgt Draeke Layman
- Lanzamiento de un Trident II D5LE desde el USS Wyoming (2021): U.S. Navy
- Fosa de residuos radiactivos de baja actividad del Nevada Test Site: NNSA / Departamento de Energía de EE. UU.
- Retirada de bidones de residuos en Hanford: Departamento de Energía de EE. UU.
- Inspección de bidones en Hanford, bidones de residuos transuránicos de Berkeley Lab y bidones embalados para el WIPP: Departamento de Energía de EE. UU.
- Prueba nuclear Upshot-Knothole "Grable" (1953): Departamento de Defensa / Departamento de Energía de EE. UU.
- Casas arrasadas en Operation Doorstep (1953) y Operation Cue (1955): Federal Civil Defense Administration / NNSA, Departamento de Energía de EE. UU.
- B-29 en vuelo y la explosión atómica filmada desde el aire: "Tale of Two Cities" (Army-Navy Screen Magazine n.º 74, War Department, 1946)
- Japanimación de la charla de Otacon: capturas de Metal Gear Solid (escenas de Policenauts, Konami) aportadas por el autor

## Sonido
- Efectos de Metal Gear Solid (PS1) aportados por el autor: alerta, códec, puertas, objetos
- Motor del tanque, rotor del Hind D y cañonazo (`BGS/MGS tank engine`, `BGS/MGS hind rotor`, `SE/MGS tank cannon`): sintetizados para el proyecto (tools/sfx_synth.py)
- Disparo de la Cámara (`SE/Camara de fotos`): el de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra)
- Música de las VR Missions (combates de los entrenadores y las dos salas de la VR): de **Pokémon Añil** (EricLostie, con Skyflyer y DPertierra): `Campeon Azul.ogg`, `RojoHoja Tema.ogg`, `CombateContraFinal.ogg`, `BatallaCampeon.ogg`, `CombateMaximo.ogg`, `CombateHoenn.ogg`, `CombateRival.ogg`, `CombateCintia.ogg`, `CombateMirto.ogg`, `CombateGiovanni.ogg`, `Torre Batalla.ogg` y `Batalla Jefe Torre.ogg`; y de **Pokémon GS Vitro** (Horo, Clara, SrGio y colaboradores): `Battle! (Bosses Johto).ogg`, `Battle! (Gym Leader Unova).ogg` y `Battle! (Champion Unova 2).ogg`; y `CombateN.ogg` (*Final Battle! (N)* de *Pokémon Black & Pokémon White: Super Music Collection*, Game Freak / Nintendo / The Pokémon Company, vía Internet Archive); y `Battle! (Ultra Beast).ogg` (*Battle! (Ultra Beast)* de *Pokémon Sun & Pokémon Moon: Super Music Collection*, Game Freak / Nintendo / The Pokémon Company, vía Internet Archive)

## Pokémon y Metal Gear
Pokémon es propiedad de Nintendo/Game Freak/The Pokémon Company. Metal Gear es propiedad de Konami.
- Combate contra Pokémon salvajes: "Ninja Mode" de Metal Gear Solid: VR Missions (MIDI de fans; volumen ajustado)

## Menciones especiales (por la inspiración)
Tenchi Fater Wear, Mimikyu86, Folagor03, Eric Lostie y Oscar Brock.

Todo esto sale también en los créditos del final (MGCredits, escape.rb), junto con los de Pokémon Essentials (Poccil (Peter O.) y Maruno,
inspirado en Flameguru), mkxp-z (Roza, sobre mkxp de Ancurio) y RPG Maker XP (Enterbrain).

