# Eventos del alto horno (mapa 115) y del pasillo de escaleras de su entrada (mapa 116), de tools/blocks/horno_blocks.py (plano aprobado:
# work/planos/horno_plano.py; "montamos todo asi y vamos refinando").
#   - El pasillo de escaleras: de la puerta 6 del campo nevado (abajo, su felpudo) sube a la puerta 6 del horno (arriba, de nivel 6).
#   - El horno: se llega por la puerta 6 de abajo a lo alto de la plataforma (2F, puentes.rb); la puerta del vapor, la normal del juego
#     (sin tarjeta, se cierra sola al pasar); la escalera de lado de la pasarela de arriba a la derecha (se baja y se sube peldano a
#     peldano, MGBridge: abajo, el 1F); la compuerta del montacargas, cerrada por ahora; los dos guardias del original (Eta, por la
#     pasarela flotante; Omicron, por la de arriba a la derecha) y los objetos de las islas y del vapor.
#   La grua de la cornisa (grua.rb), los chorros de vapor (vapor_horno.rb) y, al llegar, la llamada del Coronel y Naomi (las del menu:
#   pausa.rb HORNO_CALLS). Por hacer: el montacargas.
require_relative "evlib"
require_relative "hangar_events"          # leaf_door, item_ball, OPEN_LEAF
require_relative "dock_events"            # guard, look_after
require_relative "torreB_events"          # CAMPO, level6_door (torreA_events)
HORNO, HORNO_PASILLO = 115, 116
HOP = JSON.parse(File.read("work/blocks/horno_points.json"))
HOPP = JSON.parse(File.read("work/blocks/horno_pasillo_points.json"))
HORNO_FROM_CAMPO = [HORNO_PASILLO, *HOPP["arrive_down"], 8]       # (la puerta 6 del campo nevado: al pie de la escalera, mirando arriba)
SW_HORNO_DOOR = 232                       # la puerta del vapor, abierta (MGDoorClose la cierra al pasar)
DOOR_EV = 10                              # (su hoja; 11-13, su hueco)

# la escalera de lado (metida en la pasarela de arriba a la derecha): al tocar su peldano de arriba desde la pasarela, Snake baja en zigzag,
# una casilla a la derecha y otra en diagonal, hasta la zona del montacargas (el 1F); al tocar el de abajo desde ella, sube igual
SIDE_DOWN = %i[right lower_right right lower_right right lower_right right]
SIDE_UP = %i[left upper_left left upper_left left upper_left left]
def side_stairs(id, x, y, steps, bridge)
  event(id, "Escalera", x, y, [page(trigger: 1, list: cmds {
    move(-1, [:through_on, [:speed, 3]] + steps + [[:speed, 4], :through_off])
    script(bridge ? "pbBridgeOn(MGBridge::HEIGHT)" : "pbBridgeOff")
  })])
end

def horno_events
  ev = {}
  HOP["door6"][0].each_with_index do |x, i|                        # la salida: la puerta 6, al pasillo de escaleras (arriba, delante de su puerta)
    ev[1 + i] = event(1 + i, "Salida", x, HOP["door6"][1], [page(trigger: 1, list: cmds { door_exit HORNO_PASILLO, *HOPP["arrive_top"], 2 })])
  end
  open_door = cmds { se "Door enter"; move(DOOR_EV, OPEN_LEAF); switch SW_HORNO_DOOR, true }   # la puerta del vapor: la normal del juego, sin tarjeta
  leaf_door(ev, DOOR_EV, HOP["door2"][0], HOP["door2"][1], "door_b1", SW_HORNO_DOOR, "Puerta", open_door, block_gap: 3)
  x0, x1 = HOP["lift"][0]                                           # la compuerta del montacargas (MGS1: "No ha llegado aun... tendras que esperar")
  (x0..x1).each_with_index do |x, i|
    ev[20 + i] = event(20 + i, "Compuerta", x, HOP["lift"][1], [page(list: cmds { se "MGS doorbuzz"; say "La compuerta del montacargas está cerrada." })])
  end
  sx, sy, ex, ey = HOP["side_stairs"]                               # la escalera de lado: arriba (desde la pasarela, filas 7-8) y abajo
  ev[26] = side_stairs(26, sx, sy, SIDE_DOWN, false)
  ev[27] = side_stairs(27, sx, sy - 1, [:lower_right] + SIDE_DOWN.drop(1), false)
  ev[28] = side_stairs(28, ex - 1, ey, SIDE_UP, true)
  ev[29] = side_stairs(29, ex - 1, ey - 1, [:lower_left] + SIDE_UP.drop(1), true)
  band = 19                                                        # los guardias del original: Eta va y viene por la pasarela flotante y
  ev[30] = guard(30, 10, band, "Eta", 4, [:left] * 6 + look_after(:left) + [:right] * 12 + look_after(:right) + [:left] * 6)   #   Omicron, por
  ev[31] = guard(31, 22, 6, "Ómicron", 4, [:left] * 5 + look_after(:left) + [:right] * 7 + look_after(:right) + [:left] * 2)   #   la de arriba
  cx0, cx1, cy = HOP["crane"]                                      # la grua (grua.rb): va y viene por la cornisa, con su sombra por debajo; si su
  span = [:dir_fix_on, :walk_anim_off] + [:right] * (cx1 - cx0) + [[:wait, 40]] + [:left] * (cx1 - cx0) + [[:wait, 40]]   #   caja pilla a Snake de
  ev[50] = event(50, "Grua", cx0, cy, [page(graphic: "grua", dir: 2, route: route(span), speed: 3, freq: 6, through: true)])     #   pie, lo tira:
  ev[51] = event(51, "Sombra", cx0, cy, [page(graphic: "grua_sombra", dir: 2, route: route(span), speed: 3, freq: 6, through: true)])   #   a la isla,
  ev[52] = event(52, "Grua: vigia", 0, 0, [page(trigger: 4, list: cmds {    #   pierde vida; al metal, muere (el autor). Agachado, pasa por debajo
    if_script("MGCrane.hit?") {
      script "MGCrane.hit_fx"
      if_else("MGCrane.over_isle?",
        proc { script "pbBridgeOff"; move(-1, [:through_on, [:jump, 0, 10 - cy], :through_off]); script "MGCrane.hurt" },
        proc { move(-1, [:through_on, [:jump, 0, 4], :through_off]); script "MGCrane.burn"; wait 24; script "MGCrane.die" })
    }
  })])
  ev[60] = zone_call(60, "Llegada", "$game_player.y < #{HOP["door6"][1] - 1}", cmds {   # al entrar (MGS1, los textos del juego: cd1_radio.txt):
    script 'MGCodec.call(:campbell, "140.85")'                                         #   llaman el Coronel y Naomi
    say "Campbell: Snake, eso es un alto horno."
    say "Snake: ¿Un alto horno? ¿Y para qué lo utilizan?"
    say "Naomi: No hay aeropuerto en la base, por lo que es difícil traer provisiones."
    say "Naomi: Habrán construido el alto horno para poder fabricar materiales de construcción."
    say "Snake: Tiene su lógica. Uff, empiezo a sudar. El ambiente se está caldeando."
    say "Naomi: Ten cuidado, no vayas a resfriarte."
    say "Campbell: La entrada a la base subterránea está más abajo."
    say "Campbell: Cerca de donde está, debe de haber un montacargas con el que podrá bajar. Trate de encontrarlo."
    script "MGCodec.close"
    self_switch "A", true
  })
  ix, iy = HOP["isla_up"]                                           # los objetos: en la isla de arriba a la izquierda (a la que baja la escalera de la
  ev[40] = item_ball(40, ix, iy, ":FIRESTONE")                     #   cornisa), una Piedra Fuego; en la isla de los objetos (la del laberinto) y en
  ev[41] = item_ball(41, 10, 24, ":HYPERPOTION")                   #   la esquina del vapor, lo demas
  ev[42] = item_ball(42, 11, 28, ":ULTRABALL", 2)
  ev[43] = item_ball(43, 9, 31, ":FULLHEAL")
  ev[44] = item_ball(44, 34, 32, ":REVIVE")
  ev
end

def horno_pasillo_events
  ev = {}
  HOPP["exit"].each_with_index do |(x, y), i|                      # la salida al campo nevado: delante de la puerta 6 del alto horno, mirando abajo
    dx, dy, = CPF["doors"]["horno"]
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit CAMPO, dx, dy + 1, 2 })])
  end
  dx, dy = HOPP["door6"]                                            # la puerta 6 del horno, arriba: a lo alto de la plataforma, mirando arriba
  level6_door(ev, 5, 6, dx, dy, [HORNO, HOP["arrive"][0][0], HOP["arrive"][0][1], 8])
  ev
end
