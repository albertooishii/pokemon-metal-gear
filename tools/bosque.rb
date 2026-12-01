# El bosque templado de la isla Akun (posjuego, isla de Mewtwo, piso 2 de 5: docs/isla_mewtwo.md), mapa 138, tileset 81, hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/bosque_blocks.py). La musica, la de la costa (el autor); su ficha y sus salvajes (las
# familias de planta, bicho, hada y dragon que no pegaban con Shadow Moses), en tools/pbs.rb. Por abajo, el sendero a la costa (tools/costa.rb).
# La terma (se mete Snake y cura poco a poco) y su vapor, fumarolas.rb; las ruinas antiguas, arriba a la izquierda (solo surfeando), con su
# puerta a la guarida de Ho-Oh, y en el claro del sureste, el santuario de Celebi (MGGuarida, guarida.rb). Arriba, la boca del acantilado, a
# los tuneles de lava (tools/tuneles.rb).
# Uso: ruby tools/bosque.rb (despues de tools/costa.rb no hace falta: cada uno lleva su lado del sendero)
require_relative "unidad_events"
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

BOSQUE, COSTA_MAP = 138, 137
BOSQUE_PTS = JSON.parse(File.read("work/blocks/bosque_points.json"))
COSTA_EXIT = JSON.parse(File.read("work/blocks/costa_points.json"))["exit"]
TUNELES_SOUTH = JSON.parse(File.read("work/blocks/tuneles_points.json"))["south"]

def bosque_events
  ev = {}
  ev[1] = item_ball(1, *BOSQUE_PTS["item"], ":REVIVALHERB")         # (junto a las termas)
  ev[7] = item_ball(7, *BOSQUE_PTS["islet_item"], ":ABILITYPATCH")   # (en el claro de Ho-Oh: solo se llega surfeando)
  ev[6] = item_ball(6, *BOSQUE_PTS["leaf_stone"], ":LEAFSTONE")    # (en el rincon sin salida de arriba: Leafeon tambien evoluciona
                                                                    #  junto a la Roca Musgo del claro de abajo)
  # (el sendero baja a la costa sin carga: unidos abajo, connect_maps)
  BOSQUE_PTS["tunnel"].each_with_index do |(x, y), i|               # (la boca del acantilado: sube a los tuneles de lava, al pie de su boca de abajo)
    ev[4 + i] = event(4 + i, "A los tuneles", x, y, [page(trigger: 1, list: cmds { transfer 139, TUNELES_SOUTH[i][0], TUNELES_SOUTH[i][1] - 1, 8 })])
  end
  [["ruins_door", :HOOH, :ruinas, 290], ["shrine", :CELEBI, :santuario, 292]].each do |key, sp, via, id0|   # (la puerta de las ruinas, en su
    BOSQUE_PTS[key].each_with_index do |(x, y), i|                  #  muro: a Ho-Oh; el santuario: a Celebi; desde delante; nada, capturado)
      ev[id0 + i] = event(id0 + i, key == "shrine" ? "Santuario" : "Puerta", x, y, key == "shrine" ?   # (el santuario: se deja la GS Ball
        [page, page(switch: SW_CLEARED_GAME, list: cmds { script "MGGuarida.shrine(:#{sp}, #{id0 + i})" })] :   #  y se entra; las ruinas,
        [page, page(switch: SW_CLEARED_GAME, self_sw: "B",                                                       #  abiertas por su ofrenda:
                    list: cmds { script "MGGuarida.enter(:#{sp}, #{id0 + i}, :#{via}) if !MGGuarida.caught?(:#{sp})" })])   # tools/grietas.rb)
    end
  end
  ev.merge!(unit_soldiers(138))   # (los soldados de la unidad del Presidente: tools/unidad_events.rb)
  ev
end

# el vapor de las termas (fumarolas.rb): sus pozas, en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]}, junto a las de otros mapas)
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[BOSQUE] = BOSQUE_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

build_blocks_map(json: "work/blocks/bosque_blocks.json", tileset_id: 81, map_id: BOSQUE, name: "Akun Island Forest", bgm: "Islands",
                 events: bosque_events)
# unido sin carga a la costa (el autor): el borde de abajo del bosque, en su sendero, con el de arriba de la costa, en el suyo; sus arboles
# siguen de un mapa al otro (la copa de los de arriba de la costa, en el bosque: bosque_blocks.py)
connect_maps("Bosque de la isla Akun (#{BOSQUE}) - Costa (#{COSTA_MAP})", BOSQUE, "S", BOSQUE_PTS["exit_costa"][0][0], COSTA_MAP, "N", COSTA_EXIT[0][0])
