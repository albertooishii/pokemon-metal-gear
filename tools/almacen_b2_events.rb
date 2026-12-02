# Eventos del almacen de cabezas nucleares B2, el laboratorio (mapa 95; MGS1 cap. 8, docs/sotanos_almacen.md). Las casillas salen de
# work/blocks/almacen_b2_points.json (python3 tools/blocks/almacen_b2_blocks.py). De momento solo el escenario: el ascensor, el de
# siempre (hangar_events.rb: lift_events; cabina en ascensor.rb, CABINS => x0, y0 = 27, 5).
require_relative "evlib"
require_relative "hangar_events"          # lift_events()
require_relative "almacen_events"         # NUKE_B2
require_relative "lab_events"              # LAB, LP
require "json"
SW_B2_GLASS = 145                                                # 145-151: las siete puertas de cristal abiertas
SW_B2_MASSACRE, SW_B2_DYING, SW_B2_SMASH, SW_B2_NINJA_GONE, SW_B2_PANEL = 154, 155, 156, 157, 158   # la escena del Ninja: los gritos (la matanza), el moribundo, el golpe,
                                                                                                        #   el Ninja ya en el laboratorio y el lector roto
SW_B2_GAS_DOOR = 153                                             # la puerta del gas (de la camara estanca al pasillo electrificado), abierta
SW_B2_POWER_OFF = 144                                            # la llave de alto voltaje destruida: el suelo electrificado ya no tiene corriente (electrico.rb)
AB2 = JSON.parse(File.read("work/blocks/almacen_b2_points.json"))

# Escena del Ninja (MGS1, cap. 8; guion: work/guion_mgs.txt). Al principio el pasillo de los muertos esta limpio (desde arriba se ve por encima
# de los muros). 1) Al pasar la camara estanca de Hal (el vapor), en la sala de despues: los gritos al otro lado y, desde ahi, la matanza (la
# sangre, MGTiles: "story" de los puntos, y los cuerpos). 2) Al entrar en el pasillo, Snake: los han cortado. 3) A medio pasillo, un soldado
# moribundo sale de la esquina, dice que es un fantasma y cae. 4) Al girar la esquina, la camara va al fondo del pasillo horizontal: el Ninja,
# con el camuflaje optico, levanta al ultimo soldado, lo corta y lo estrella contra el muro (a la derecha de la puerta del laboratorio), se
# hace visible, abre la puerta, pasa y se cierra. Actores: 101 el moribundo, 102 el soldado, 103 el Ninja; 104-105 la puerta del laboratorio
NINJA_SC, DYING_EV, VICTIM_EV, NINJA_EV, LAB_EV = 100, 101, 102, 103, 104
DECON_EV = 117                                                   # la camara estanca de Hal (118, 119: sus puertas)
DECON1_EV = 127                                                  # la del ascensor (128: su puerta; la otra es la del gas)
OPEN_LIFT, CLOSE_LIFT = [:turn_left, [:wait, 3], :turn_right, [:wait, 3], :turn_up], [:turn_right, [:wait, 3], :turn_left, [:wait, 3], :turn_down]   # (dos hojas: door_lift)
def ninja_scene(ev)
  (lx, ly), (dx, dy), (sx, sy) = AB2["doors"]["lab"], AB2["dying"], AB2["smashed"]
  story = "MGTiles.apply_story($game_map)"
  in_rect = ->(x0, y0, x1, y1) { "$game_player.x.between?(#{x0}, #{x1}) && $game_player.y.between?(#{y0}, #{y1})" }
  ev[NINJA_SC] = event(NINJA_SC, "Escena del Ninja", 0, 0, [
    page(trigger: 4, list: cmds { if_script(in_rect.(48, 34, 53, 38)) { self_switch "A", true } }),   # (en la sala de despues de la camara estanca)
    page(self_sw: "A", trigger: 3, list: cmds {                                    # 1. los gritos
      wait 40
      say "Soldado: ¡Quieto!"
      se "Vs sword"; wait 6; se "Cut"
      say "Soldado: ¡Aaaaagh!"
      wait 30
      switch SW_B2_MASSACRE, true; script story
      self_switch "B", true }),
    page(self_sw: "B", trigger: 4, list: cmds { if_script(in_rect.(48, 23, 53, 30)) { self_switch "C", true } }),
    page(self_sw: "C", trigger: 3, list: cmds {                                    # 2. el pasillo
      whisper "Snake", "Parece que los han cortado con algún tipo de cuchilla."
      self_switch "D", true }),
    page(self_sw: "D", trigger: 4, list: cmds { if_script("$game_player.y <= #{dy + 4} && $game_player.x >= 48") { self_switch "E", true } }),
    page(self_sw: "E", trigger: 3, list: cmds {                                    # 3. el moribundo
      move(-1, [:turn_up])
      move(DYING_EV, [[:speed, 2], [:opacity, 255], :right, :right, :right, :right, :right])   # (sale andando hacia la derecha; se para una casilla antes:
                                                                                 #   al caer, el cuerpo queda en su sitio)
      say "Soldado: Es... es un... fantasma...\\wtnp[25]"                    # (sin esperar al boton: cae nada mas decirlo)
      se "Player fall"; switch SW_B2_DYING, true; script story
      wait 30
      self_switch "F", true }),
    page(self_sw: "F", trigger: 4, list: cmds { if_script("$game_player.y <= #{dy} && $game_player.x >= 48") { self_switch "G", true } }),
    page(self_sw: "G", trigger: 3, list: cmds {                                    # 4. el Ninja
      script "MGCam.look(#{sx - 2}, #{sy}, 1.6)"
      wait 30
      move(NINJA_EV, [[:speed, 4], :up, :turn_left])                             # (el Ninja, junto al soldado)
      wait 10
      move(VICTIM_EV, [:through_on, :on_top_on, [:speed, 2], :up])               # (lo levanta en el aire; por encima de todo, tambien de la puerta)
      script "v = $game_map.events[#{VICTIM_EV}]; MGSlash.cut(v.x, v.y - 0.6, :d); MGBlood.burst(#{VICTIM_EV}, toward: 6)"; se "Cut"   # (el tajo: MGSlash)
      say "Soldado: ¡Aaaaagh...!"
      move(VICTIM_EV, [[:speed, 6]] + [:right] * (sx - lx + 1))                 # (y lo estrella contra el muro)
      script "$game_screen.start_shake(6, 12, 10)"; se "Player fall"
      switch SW_B2_SMASH, true; script story
      wait 40
      move(NINJA_EV, [[:opacity, 140], [:wait, 4], [:opacity, 80], [:wait, 4], [:opacity, 180], [:wait, 4], [:opacity, 255]])   # se hace visible
      wait 30
      move(NINJA_EV, [[:speed, 3], :turn_right])
      script "n = $game_map.events[#{NINJA_EV}]; MGSlash.cut(n.x + 1, n.y - 0.5, :d2)"; se "Cut"   # (raja el lector: quemado y echando chispas)
      switch SW_B2_PANEL, true; script story
      wait 30
      move(NINJA_EV, [:turn_up])
      se "Door enter"; move(LAB_EV, OPEN_LEAF)
      script "pbMEFade(1.0)"                                           # (si aun suena «Voices of a Ghost», se acaba al entrar el: el autor)
      move(NINJA_EV, [:through_on, :up, [:opacity, 120], :up, [:opacity, 0]])
      move(LAB_EV, CLOSE_LEAF)
      wait 30
      script "MGCam.back(1.2)"
      wait 40
      switch SW_B2_NINJA_GONE, true
      self_switch "H", true }),
    page(self_sw: "H")])
  # el moribundo: en el pasillo de arriba, sin verse; sale andando hacia la derecha y cae boca abajo donde queda su cuerpo
  ev[DYING_EV] = event(DYING_EV, "Soldado", dx - 6, dy, [page(switch: SW_B2_MASSACRE, graphic: "trainer_GENOMESOLDIER_gas", dir: 6, opacity: 0, through: true),
                                                         page(switch: SW_B2_DYING)])
  # el ultimo soldado vivo, en la esquina de arriba a la izquierda del pasillo horizontal, y el Ninja (invisible, con el camuflaje) a su lado
  ev[VICTIM_EV] = event(VICTIM_EV, "Soldado", lx - 1, ly + 1, [page(switch: SW_B2_MASSACRE, graphic: "trainer_GENOMESOLDIER_gas", dir: 4),
                                                                   page(switch: SW_B2_SMASH)])
  ev[NINJA_EV] = event(NINJA_EV, "Ninja", lx, ly + 2, [page(switch: SW_B2_MASSACRE, graphic: "ninja", dir: 6, opacity: 50, through: true),
                                                         page(switch: SW_B2_NINJA_GONE)])
  # la puerta del laboratorio (nivel 4): de acero, de una hoja (door_b1); con su lector. Tras la escena, el panel esta roto (el mapa del
  # laboratorio, mas adelante)
  locked = cmds { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 4." }
  ev[LAB_EV] = event(LAB_EV, "Puerta del laboratorio", lx, ly, [page(graphic: "door_b1", dir: 2, list: locked),   # (con el lector roto por el
    page(graphic: "door_b1", dir: 2, trigger: 1, switch: SW_B2_NINJA_GONE, list: cmds { door_enter LAB, LP["exit"][0][0], LP["exit"][0][1], 8, animated: true })])   #   Ninja, se abre sola, MGS1)
  ev[LAB_EV + 1] = event(LAB_EV + 1, "Puerta del laboratorio", lx + 1, ly, [page(list: locked),   # (el lector)
    page(switch: SW_B2_PANEL, graphic: "sparks_panel", step_anime: true, through: true, on_top: true, list: locked)])   # roto: echa chispas
end

def almacen_b2_events
  ev = {}
  lift_events(ev, [1, 2, 3, 4], 27, 5, [AB2["lift"][1][0] + 1, 9])           # cabina detras del muro del fondo de la camara estanca
  # las puertas de cristal de las oficinas (docs/sotanos_almacen.md): con tarjeta, como las del B1 (card_door); la hoja (door_glass.py) se abre
  # y, vista desde el pasillo, se queda sobre el muro; vista desde dentro (inside) se mete en el muro. Un interruptor por puerta
  AB2["glass"].each_with_index do |(x, yb, lv, inside), i|
    card_door(ev, 10 + 4 * i, x, yb, lv, SW_B2_GLASS + i, 13 + 4 * i, graphic: inside ? "door_glass_in_#{lv}" : "door_glass_#{lv}", on_top: !inside)   # (abierta, la hoja queda sobre el muro)
  end
  # objetos (como en MGS1, en Pokemon: lo que se gasta, en Poke Ball): municion -> Poke Balls, granadas y C4 -> Super Ball / Ultra Ball,
  # armadura -> Chaleco Asalto, racion -> Superpocion, aturdidoras y chaff, las suyas
  [[70, 18, 28, ":POKEBALL", 3], [71, 23, 28, ":POKEBALL", 3],       # (contra las paredes o los muebles, no en medio)                                    # municion (nivel 4)
   [72, 18, 34, ":GREATBALL", 2], [73, 23, 34, ":GREATBALL", 2], [74, 15, 34, ":ULTRABALL", 1],   # granadas y C4 (nivel 4)
   [75, 18, 43, ":ASSAULTVEST", 1, :box],                                                              # armadura (nivel 6)
   [76, 43, 25, ":SUPERPOTION", 1], [77, 38, 34, ":STUNGRENADE", 2],                              # racion (nivel 1) y aturdidoras (nivel 4)
   [78, 12, 11, ":SUPERPOTION", 1], [79, 20, 10, ":CHAFFGRENADE", 1],                             # racion y chaff, en la sala del generador
   [80, 44, 10, ":CHAFFGRENADE", 1], [81, 48, 23, ":POKEBALL", 3]                                 # chaff junto a la puerta 4 y municion, en el pasillo de los muertos
  ].each { |id, x, y, it, q, box| ev[id] = box ? small_chest(id, x, y, it, q) : item_ball(id, x, y, it, q) }   # (lo especial, en cajita)
  # y en maletines (objetos clave): las gafas de vision nocturna (nivel 4, la primera de la izquierda) y la mascara de gas (nivel 3, la de abajo a la derecha)
  ev[82] = chest(82, 21, 19, NUKE_B2, ":NIGHTVISIONGOGGLES", "chest_goggles"); ev[83] = chest_side(83, 20, 19, NUKE_B2, 82)
  ev[84] = chest(84, 41, 43, NUKE_B2, ":GASMASK"); ev[85] = chest_side(85, 40, 43, NUKE_B2, 84)
  ev[86] = chest(86, 25, 45, NUKE_B2, ":INCUBATOR", after: proc { wait 20; script "MGIncubator.found_call" }); ev[87] = chest_side(87, 24, 45, NUKE_B2, 86)   # la incubadora (nivel 6, con el Chaleco Asalto)
  # los soldados muertos del pasillo (el Ninja), tirados en su sangre
  # los soldados muertos: aparecen con la escena del Ninja (los gritos; el moribundo, cuando cae; el estrellado, con el golpe); con el juego
  # completado (264), ya no estan, ni su sangre (almacen_b2.rb: el pasillo, limpio; el autor)
  # Al examinarlos, Snake, para si: lo que dice al verlos (guion); el moribundo, lo que dijo al caer
  dying, smashed = AB2["dying"], AB2["smashed"]
  AB2["bodies"].each_with_index do |(x, y, v), i|                                # (genome_dead.py: tirados (1, 2), sentados (3, 4), boca abajo (5))
    sw = [x, y] == dying ? SW_B2_DYING : [x, y] == smashed ? SW_B2_SMASH : SW_B2_MASSACRE
    look = cmds { whisper "Snake", [x, y] == dying ? "«Es... es un fantasma...», dijo..." : "Parece que los han cortado con algún tipo de cuchilla." }
    ev[90 + i] = event(90 + i, "Soldado muerto", x, y + (v == 7 ? 1 : 0), [page(switch: sw, graphic: "genome_dead_#{v}", dir: 2, through: v == 7, list: look), page(switch: 264)])   # (el 7, una
    ev[126] = event(126, "Soldado muerto", x, y, [page(switch: sw, graphic: "door_block", dir: 2, list: look), page(switch: 264)]) if v == 7   #   fila mas abajo, genome_dead.py; bloquea su casilla)
  end
  ninja_scene(ev)
  # al entrar por primera vez en el pasillo electrificado (con corriente), la camara ensena el camino hasta la llave de alto voltaje (y luego llama Garganta Profunda), como en
  # MGS1: de corrido y atajando (el pasillo, la sala de oficinas, la pared de cristal y la llave), sin llegar a verlo entero
  ev[120] = event(120, "Recorrido", 0, 0, [
    page(trigger: 4, list: cmds { if_script("$game_player.x.between?(28, 31) && $game_player.y.between?(23, 24) && !$game_switches[#{SW_B2_POWER_OFF}]") { self_switch "A", true } }),
    page(self_sw: "A", trigger: 3, list: cmds {
      wait 20
      [[29, 30, 0.9], [22, 40, 0.8], [10, 34, 0.8], [8, 22, 0.7], [16, 11, 0.8]].each { |x, y, t| script "MGCam.look(#{x}, #{y}, #{t})" }   # (de corrido y atajando: sin
      wait 20                                                                                                                       #   llegar al fondo, solo se intuye)
      script "MGCam.back(1.6)"
      wait 10                                                                    # luego, Garganta Profunda (MGS1; el misil, aqui el Pokemon)
      script 'MGCodec.call(:noise, "140.48")'
      say "Garganta Profunda: ¡Snake, cuidado! Ese lugar está lleno de gas. Y el suelo está electrificado."
      say "Garganta Profunda: Primero destruye la llave de alto voltaje. Es el conmutador en el muro noroeste."
      say "Snake: ¿Pero cómo? No llego ahí."
      say "Garganta Profunda: Usa un Pokémon que aguante la electricidad."
      script "MGCodec.close"
      self_switch "B", true }),
    page(self_sw: "B")])
  # las camaras estancas (la del ascensor, entre la sala del ascensor y la puerta del gas, y la de Hal): sus puertas (abiertas; las del ascensor sin
  # la cabina detras, door_lift_in) y, al entrar Snake, se cierran, se pone entre las maquinas de descontaminacion, le echan vapor y se abren
  # (MGDecon, almacen.rb). Se repite cada vez que vuelve a entrar. La del ascensor solo tiene una de esas puertas: la otra es la del gas
  # (song: la de Hal, la primera vez, antes de los gritos: «Voices of a Ghost», la musica de MGS1 de la escena del Ninja, una sola vez y sin
  # bucle, mg_song_once; cuando acaba, acaba: el autor)
  decon_room = lambda do |id, doors, (x0, y0, x1, _), song = nil|
    doors.each { |did, (x, y)| ev[did] = event(did, "Puerta estanca", x + 1, y, [page(graphic: "door_lift_in", dir: 8, through: true)]) }
    inside = "$game_player.x.between?(#{x0}, #{x1}) && $game_player.y.between?(#{y0}, #{y0 + 1})"   # (en la fila de las maquinas)
    shut = proc { |cmd| doors.each_with_index { |(did, _), k| k == doors.size - 1 ? move(did, cmd) : move_nowait(did, cmd) } }
    ev[id] = event(id, "Camara estanca", 0, 0, [
      page(trigger: 4, list: cmds { if_script(inside) { self_switch "A", true } }),
      page(self_sw: "A", trigger: 3, list: cmds {
        if song
          if_script("!$game_self_switches[[#{NUKE_B2}, #{id}, 'C']] && !$game_switches[#{SW_B2_MASSACRE}]") { script "mg_song_once(#{song.inspect})"; self_switch "C", true }
        end
        se "Door exit"; instance_exec(CLOSE_LIFT, &shut)
        script "MGDecon.center"
        wait 10
        se "Door enter", 60; script "MGDecon.spray"
        wait 80
        se "Door enter"; instance_exec(OPEN_LIFT, &shut)
        self_switch "B", true }),
      page(self_sw: "B", trigger: 4, list: cmds { if_script("!(#{inside})") { self_switch "A", false; self_switch "B", false } })])   # (C: ya sonó la musica; ninguna pagina depende de el)
  end
  decon_room.call(DECON_EV, [[118, AB2["doors"]["air2"]], [119, AB2["doors"]["hal"]]], [48, 42, 53, 46], "Voices of a Ghost")
  decon_room.call(DECON1_EV, [[DECON1_EV + 1, AB2["doors"]["air1"]]], [27, 17, 32, 21])
  # punto de descanso (como una carpa medica, docs/descansos.md): la sala de detras de la camara estanca de Hal, sin gas y antes del Ninja:
  # el PC (el de los Centros Pokemon), el catre y, abajo a la izquierda, un Vial extra en una Poke Ball (+1 carga, vial.rb: MGVial.extra)
  ev[125] = event(125, "Item", 48, 38, [page(graphic: "Object ball", list: cmds { script "MGVial.extra"; self_switch "A", true }), page(self_sw: "A")])
  ev[121] = event(121, "PC", 48, 34, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })])
  [[123, 36], [124, 37]].each { |id, y| ev[id] = event(id, "Catre", 48, y, [page(list: cmds { script "MGVial.rest" })]) }
  # el recorrido del Pokemon por el pasillo electrificado (electrico.rb, MGPokeRun): Snake, quieto, esperando (106) y la llave de alto
  # voltaje (la consola de la sala del generador: se usa desde abajo)
  ev[106] = event(106, "Snake", 0, 0, [page(through: true)])
  [107, 108].each_with_index { |id, k| ev[id] = event(id, "Llave de alto voltaje", 16 + k, 10, [page(list: cmds { script "MGPokeRun.panel" })]) }
  ev[109] = event(109, "Chispas", 16, 9, [page(switch: SW_B2_POWER_OFF, graphic: "sparks_panel", step_anime: true, through: true, on_top: true)])   # (reventada)
  # las torretas de vigilancia (en MGS1 disparan): tres en el muro de las salas de la izquierda y dos en el de la
  # pared oeste, mirando a la sala de oficinas, y una abajo a la derecha, en la esquina, delante de la camara estanca de Hal. Aqui solo vigilan el
  # recorrido del Pokemon; si lo ven, vuelve con Snake (camaras.rb / electrico.rb). Con la llave de alto voltaje reventada se quedan sin corriente,
  # apagadas (licencia nuestra). Alternas de un muro a otro: cada una ve siempre su fila
  # hasta su alcance, y el hueco queda al otro lado, asi que se cruza la sala en zigzag (work/tests/b2n_zigzag.rb busca el camino). Las del
  # muro oeste, en filas sin ordenador (la pantalla les tapa la vista); la del medio, alcance 5 (su hueco, a la vista junto a la estanteria)
  [[110, 13, 44, 6, "oeste"], [111, 13, 33, 5, "oeste"], [112, 13, 23, 5, "oeste"], [113, 1, 37, 7, "este"], [114, 1, 27, 7, "este"],
   [115, 46, 47, 4, nil]].each { |id, x, y, r, side| ev[id] = camera(id, x, y, r, off_switch: SW_B2_POWER_OFF, side: side, turret: true) }
  # la puerta del gas: dos hojas de cristal verdoso (door_gas.py), sin tarjeta; abierta, se quedan sobre el muro. La casilla de la derecha del hueco,
  # bloqueada con door_block hasta que se abre (el grafico va centrado entre las dos casillas: door_gas lleva el margen)
  gx, gy = AB2["doors"]["gas"]
  use = cmds { se "Door enter"; move(60, OPEN_LEAF); switch SW_B2_GAS_DOOR, true }
  leaf_door(ev, 60, gx, gy, "door_gas", SW_B2_GAS_DOOR, "Puerta", use, block_gap: false, on_top: true)   # (solo la fila de la hoja: se llega hasta ella por los dos lados)
  ev[63] = event(63, "Puerta", gx + 1, gy, [page(graphic: "door_block", dir: 2, list: use), page(switch: SW_B2_GAS_DOOR, through: true)])
  ev
end
