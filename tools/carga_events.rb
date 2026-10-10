# Eventos de la puerta de carga (mapa 90): la camara estanca entre el Hangar y el Canon (MGS1, cap. 7). Las casillas
# salen de work/blocks/carga_points.json (python3 tools/blocks/carga_blocks.py); los rayos, de infrarrojos.rb.
require_relative "evlib"
require_relative "hangar_events"          # HANGAR, HP, CARGA, CP, SW_CARGA
require_relative "canon_events"           # CANON, NP, CARGA_TO_CANON

SW_CARGA_GATE = 136                                            # la compuerta del Canon, abierta con la tarjeta de nivel 2
CJ = JSON.parse(File.read("work/blocks/carga_blocks.json"))
GATE_FRAMES = (1..4).map { |k| CP["gate_cells"].map { |x, y| [x, y, nil, nil, CJ["extra"]["gate#{k}_#{x}_#{y}"]] } }   # (MGTiles.swap)

def carga_events
  ev = {}
  CP["exit"].zip(HP["canyon"]).each_with_index do |((x, y), (hx, hy)), i|   # salida al Hangar: pulsando abajo desde el felpudo
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit HANGAR, hx, hy + 1, 2 })])   # (por la misma columna)
  end
  # compuerta del Canon: se abre con la tarjeta de nivel 2 (sin ella, el zumbido), con la animacion de la del Hangar (sube
  # la persiana: casillas de cada fotograma, GATE_FRAMES); abierta, pulsando arriba, al Canon (por la misma columna)
  open = cmds {
    if_else("pbMGKeycardLevel >= 2", proc {
      se "Door enter"
      GATE_FRAMES.each { |cells| script "MGTiles.swap(#{cells})"; wait 6 }
      switch SW_CARGA_GATE, true
    }, proc { se "MGS doorbuzz"; say "La compuerta está cerrada. Hace falta una tarjeta de nivel 2." })
  }
  CP["gate"].each_with_index do |(x, y), i|
    ev[11 + i] = event(11 + i, "Compuerta", x, y, [page(list: open),
                                                  page(switch: SW_CARGA_GATE, trigger: 1, list: cmds { door_exit CANON, CARGA_TO_CANON.key(x), NP["arrive"][1], 8 })])
  end
  ev[7] = event(7, "Aviso", 0, 0, [page(trigger: 3, list: cmds {   # nada mas entrar, una vez: llama Meryl (MGS1). Va disfrazada:
    wait 20                                                          #   al llamar se quita el pasamontanas y antes de colgar se lo
    script 'MGCodec.call(:meryl_mask, "140.15")'                     #   vuelve a poner
    wait 10; script "MGCodec.face(:meryl)"; wait 10
    say "Meryl: Cuidado, Snake. La esclusa de aire tiene sensores infrarrojos."
    say "Meryl: Seguramente no puede verlos a simple vista, pero desde ese muro salen rayos infrarrojos."
    say "Meryl: Si toca uno de ellos, las puertas se cerrarán herméticamente y el lugar se llenará de gas venenoso."
    say "Meryl: Snake, tiene que hallar una manera de pasar sin activar esos sensores."
    script "MGCodec.face(:meryl_mask)"; wait 20
    script "MGCodec.close"
    self_switch "A", true
  }), page(self_sw: "A")])
  ev
end
