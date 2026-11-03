# Eventos de los conductos de ventilacion (mapas 82 y 83, segun el guion de MGS1): llamada de Miller al entrar
# (la primera vez, en el que sea), la conversacion de los soldados bajo la rejilla del suelo, la trampilla que cae a la
# pasarela, la salida a ras de suelo, la rejilla para asomarse al Hangar, las Raciones y las bocas al Helipuerto.
require_relative "evlib"
require_relative "dock_events"            # ration()
SW_MILLER = 111
HANGAR_CATWALK = [78, 26, 16, 2]           # al pie de la escalerilla de mano, en la pasarela norte del Hangar (2F)
HANGAR_EAST    = [78, 33, 37, 4]          # suelo del Hangar junto a la boca del muro este, abajo (conducto de abajo)
HELI = 77
WAKE_SLEEPER = "$game_self_switches[[#{HELI}, 29, 'C']] = true"   # al salir al Hangar por un conducto, el guardia dormido delante del
#                                                                    conducto de abajo del Helipuerto ya esta despierto (heli_events.rb)
require "json"
DP = JSON.parse(File.read("work/blocks/ducts_points.json"))   # casillas de los eventos (python3 tools/blocks/ducts.py)
def dp(duct, key) = DP[duct][key]

def miller_call(id, x, y, rats: false)
  event(id, "Llamada de Miller", x, y, [
    page(trigger: 1, list: cmds {
      script "MGCodec.call(:miller, \"141.80\")"
      say "Miller: Snake, soy McDonell Miller. Hace mucho que no le veía."
      say "Snake: ¿Master? ¿Qué está haciendo ahí?"
      say "Miller: Me cansé de ser instructor militar, por lo que me vine aquí en busca de paz y tranquilidad. A veces sigo entrenando a los Scouts de Alaska."
      say "Snake: Enseñándoles los secretos a la nueva generación, ¿eh?"
      say "Miller: Campbell me explicó la situación y he pensado que tal vez yo pueda ayudar."
      say "Snake: Usted es el único con el que compartiría una trinchera."
      say "Miller: Bueno, sé bastante acerca de sobrevivir en un entorno duro. He vivido en Alaska más que usted, así que llámeme si quiere saber algo acerca de la flora o los Pokémon. Mi frecuencia es 141.80."
      if rats                             # solo si la llamada llega en el conducto de abajo (el de las ratas), como en MGS1
        say "Miller: Esos Rattata son de Alaska. Tranquilo, no pueden dañarle. No tienen una capa gruesa de grasa, pero sobreviven a los fríos inviernos sin invernar. Cavan túneles bajo la nieve y ahí se mantienen calientes."
        say "Snake: Especialistas en sobrevivir. Debo aprender de ellos."
        say "Miller: Pero tienen un lado oscuro. A veces los machos matan y devoran a las crías que no son suyas."
        say "Snake: Para asegurar la supervivencia de sus genes, ¿no?"
        say "Miller: Sí. Vaya idea más brillante, ¿eh? Si hay Rattata, significa que tiene que haber una salida. Siga a los Rattata."
      end
      script "MGCodec.close"
      switch SW_MILLER, true
    }),
    page(switch: SW_MILLER)])
end

# Boca de vuelta al Helipuerto: se sale avanzando hacia ella
def duct_mouth(id, x, y, dest)
  m = dest[0]
  event(id, "Boca", x, y, [page(trigger: 1, list: cmds {
    if_else("FileTest.exist?(\"Data/Map%03d.rxdata\")" % m,
      proc { script WAKE_SLEEPER if m != HELI; transfer(*dest) },
      proc { say "Snake: Por aquí se sale al hangar... pero todavía no." })
  })])
end

# rejilla para asomarse: se ve el Hangar por los barrotes, con un guardia de ronda (rejillas.rb); se cierra con un boton
def grate(id, x, y, view)
  event(id, "Rejilla", x, y, [page(list: cmds { script "MGGrate.peek(:#{view})" })])
end

def drop_hole(id, x, y, dest)
  m, tx, ty, td = dest
  event(id, "Hueco", x, y, [page(list: cmds {
    if_else("FileTest.exist?(\"Data/Map%03d.rxdata\")" % m,
      proc { script "$game_temp.mg_ladder = (#{m} == 78); #{WAKE_SLEEPER}"; transfer m, tx, ty, td },   # al Hangar: baja la escalerilla (escalerilla.rb)
      proc { say "Snake: Desde aquí se puede bajar... pero todavía no." })
  })])
end

def duct_up_events
  ev = {}
  ev[1] = duct_mouth(1, *dp("up", "mouth"), [HELI, 27, 2, 2])
  ev[2] = miller_call(2, *dp("up", "miller"))
  # 3: la conversacion de los soldados (Snake la oye por la rejilla del suelo)
  ev[3] = event(3, "Conversacion", *dp("up", "talk"), [
    page(trigger: 1, list: cmds {
      move -1, [:turn_up, [:wait, 10]]
      script "MGGrate.open(:room) { MGGrate.talk }"                    # se ve la sala de abajo por la rejilla del suelo
      say "Soldado A: He llevado al Jefe DARPA a la celda en los bajos del primer piso."
      say "Soldado B: ¿Y han limpiado el respiradero?"
      say "Soldado A: Acaban de abrir las compuertas. Van a empezar a fumigar los conductos contra los Rattata."
      say "Snake: ... Un respiradero en los bajos del primer piso..."
      say "Soldado A: Cierra las compuertas en cuanto acaben de fumigar. Y no pierdas de vista a la mujer de la celda. No vayas a descuidarte ahora."
      say "Snake: ¿Una mujer en la celda?"
      say "Soldado B: ¿Qué ha ocurrido?"
      say "Soldado A: Vieron a un intruso."
      say "Soldado B: ¿Ah, sí?"
      say "Soldado A: Se ha cargado a tres personas."
      say "Soldado B: ¿Ha matado a tres personas?"
      say "Soldado A: Sí, dicen que también usa camuflaje óptico."
      say "Snake: ¿Camuflaje óptico? ¿Pero es que hay otro intruso?"
      say "Soldado A: Quiero que intensifiques las medidas de seguridad con el Jefe."
      script "MGGrate.leave; MGGrate.close"
      self_switch "A", true
    }),
    page(self_sw: "A")])
  ev[4] = grate(4, *dp("up", "grate"), "hangar_up")
  ev[8] = drop_hole(8, *dp("up", "hole"), HANGAR_CATWALK)
  ev[9] = ration(9, *dp("up", "ration"))
  ev
end

def duct_low_events
  ev = {}
  ev[1] = duct_mouth(1, *dp("low", "mouth"), [HELI, 12, 9, 2])
  ev[2] = miller_call(2, *dp("low", "miller"), rats: true)
  ev[3] = duct_mouth(3, *dp("low", "exit"), HANGAR_EAST)               # salida al hangar (si aun no existe, aviso)
  ev[4] = ration(4, *dp("low", "ration"))
  ev[20] = ration(20, 3, 38, ":WATERSTONE")                         # Piedra Agua: al fondo del ramal sin salida (docs/objetos.md)
  ev[5] = grate(5, *dp("low", "grate"), "hangar_low")
  ev[6] = miller_call(6, *dp("low", "miller_west"), rats: true)  # o, si vas antes a por la Racion, en la curva que sube (solo una vez)                                  # rejilla al fondo del ramal oeste
  ev
end
