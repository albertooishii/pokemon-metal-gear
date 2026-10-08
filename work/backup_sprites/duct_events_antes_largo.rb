# Eventos de los conductos de ventilacion (mapas 82 y 83, segun el guion de MGS1): llamada de Miller al entrar
# (la primera vez, en el que sea), la conversacion de los soldados bajo la rejilla del suelo, la trampilla que cae a la
# pasarela, la salida a ras de suelo, la rejilla para asomarse al Hangar, las Raciones y las bocas al Helipuerto.
require_relative "evlib"
require_relative "dock_events"            # ration()
SW_MILLER = 111
HANGAR_CATWALK = [78, 26, 6, 2]           # provisional hasta construir el Hangar: pasarela (conducto de arriba)
HANGAR_EAST    = [78, 33, 23, 4]          # suelo del hangar junto al muro este, cerca de la plataforma giratoria (conducto de abajo)
HELI = 77

def miller_call(id, x, y, rats: false)
  event(id, "Llamada de Miller", x, y, [
    page(trigger: 1, list: cmds {
      script "MGCodec.call(:miller, \"141.80\")"
      say "Miller: Snake, soy McDonell Miller. Hace mucho que no le veía."
      say "Snake: ¿Master? ¿Qué está haciendo ahí?"
      say "Miller: Me retiré a Alaska en busca de paz y tranquilidad. Campbell me explicó la situación y he pensado que tal vez yo pueda ayudar."
      say "Snake: Usted es el único con el que compartiría una trinchera."
      say "Miller: Llámeme si quiere saber algo sobre la flora o los Pokémon de la zona. Mi frecuencia es 141.80."
      if rats                             # solo si la llamada llega en el conducto de abajo (el de las ratas), como en MGS1
        say "Miller: Esos Rattata no tienen una capa gruesa de grasa, pero sobreviven a los fríos inviernos sin hibernar. Cavan túneles bajo la nieve para mantenerse calientes."
        say "Snake: Especialistas en sobrevivir. Debo aprender de ellos."
        say "Miller: Pero tienen un lado oscuro. Sus incisivos no dejan de crecer, así que lo roen todo... hasta la chapa de estos conductos."
        say "Miller: Viven allí donde haya comida. Si hay Rattata, significa que tiene que haber una salida. Siga a los Rattata."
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
    if_else("FileTest.exist?(\"Data/Map%03d.rxdata\")" % m, proc { transfer(*dest) },
      proc { say "Snake: Por aquí se sale al hangar... pero todavía no." })
  })])
end

def grate(id, x, y)
  event(id, "Rejilla", x, y, [page(list: cmds { say "Por la rejilla se ve el interior del Hangar de tanques." })])
end

def drop_hole(id, x, y, dest)
  m, tx, ty, td = dest
  event(id, "Hueco", x, y, [page(list: cmds {
    if_else("FileTest.exist?(\"Data/Map%03d.rxdata\")" % m,
      proc { se "Jump"; transfer m, tx, ty, td },
      proc { say "Snake: Desde aquí se puede bajar... pero todavía no." })
  })])
end

def duct_up_events
  ev = {}
  ev[1] = duct_mouth(1, 26, 33, [HELI, 27, 2, 2])
  ev[2] = miller_call(2, 28, 30)
  # 3: la conversacion de los soldados (Snake la oye por la rejilla del suelo)
  ev[3] = event(3, "Conversacion", 35, 20, [
    page(trigger: 1, list: cmds {
      move -1, [:turn_up, [:wait, 10]]
      say "Soldado A: He llevado al Jefe DARPA a la celda en los bajos del primer piso."
      say "Soldado B: ¿Y han limpiado el respiradero?"
      say "Soldado A: Acaban de abrir las compuertas. Van a empezar a fumigar contra los Rattata."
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
      self_switch "A", true
    }),
    page(self_sw: "A")])
  ev[4] = grate(4, 31, 27)
  ev[8] = drop_hole(8, 26, 5, HANGAR_CATWALK)
  ev[9] = ration(9, 23, 5)
  ev
end

def duct_low_events                       # coordenadas del plano + LOX (2) en x
  ev = {}
  ev[1] = duct_mouth(1, 11, 33, [HELI, 12, 9, 2])
  ev[2] = miller_call(2, 11, 30, rats: true)
  ev[3] = duct_mouth(3, 33, 23, HANGAR_EAST)               # salida al hangar (si aun no existe, aviso)
  ev[4] = ration(4, 1, 30)
  ev[5] = grate(5, 4, 25)                                  # rejilla al fondo del ramal oeste
  ev
end
