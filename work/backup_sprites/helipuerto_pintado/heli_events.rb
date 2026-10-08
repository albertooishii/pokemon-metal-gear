# Eventos del Helipuerto (mapa 77), segun el guion de MGS1: llegada y llamada (Campbell, Naomi), el Hind D con Liquid
# despega, presentacion de Mei Ling, consejos de Campbell al mirar la entrada y el conducto, centinelas, focos, patrullas,
# objetos y los dos conductos de ventilacion (bajo y del 2F) hacia el Hangar.
require_relative "evlib"
require_relative "dock_events"            # guard(), ration()
SW_HELI_INTRO = 107
HANGAR = [78, 10, 10, 8]                  # destino de los conductos (provisional hasta construir el Hangar)
DOCK_LIFT = [76, 16, 6, 2]                # bajar al Muelle
HIND, LIQUID_H, SOLDIER_H = 20, 21, 22

# Llamada de Campbell al acercarse; las lineas entre :view y :end se ven por los prismaticos mirando a (vx, vy)
def codec_hint(id, name, cond, lines, view: nil)
  event(id, name, id, 0, [
    page(trigger: 4, switch: SW_HELI_INTRO, list: cmds { if_script(cond) { self_switch "A", true } }),
    page(trigger: 3, self_sw: "A", list: cmds {
      script "MGCodec.call(:campbell, \"140.85\")"
      lines.each do |l|
        if l == :view then script "MGCodec.hide; MGBinoculars.show_view(#{view[0]}, #{view[1]})"
        elsif l == :end then script "MGBinoculars.hide_view; MGCodec.show"
        else say l
        end
      end
      script "MGCodec.close"
      self_switch "B", true
    }),
    page(self_sw: "B")])
end

def duct(id, x, y)
  m, tx, ty, td = HANGAR
  event(id, "Conducto", x, y, [page(list: cmds {
    if_else("$game_player.mg_crouching?",
      proc {
        if_else("FileTest.exist?(\"Data/Map%03d.rxdata\")" % m,
          proc { transfer m, tx, ty, td },
          proc { say "Snake: (El conducto sigue hacia el interior... Por ahora no puedo avanzar.)" })
      },
      proc { say "Snake: (Un conducto de ventilación. Tendré que tumbarme para meterme por ahí.)" })
  })])
end

def heli_events
  ev = {}
  # 1: llegada en el ascensor y llamada (el codec se aparta para ver el Hind)
  ev[1] = event(1, "Llegada al helipuerto", 0, 0, [
    page(trigger: 3, list: cmds {
      wait 30
      script "MGCodec.open(:campbell, \"140.85\")"
      say "Snake: Habla Snake. Estoy delante de la instalación."
      say "Campbell: Excelente, Snake. Con la edad no ha perdido rapidez."
      say "Naomi: ¿Qué tal funciona ese Traje Especial?"
      say "Snake: Estoy seco, aunque cuesta un poco moverse."
      say "Naomi: Llévalo. Está diseñado para evitar la hipotermia. Esto es Alaska, ¿sabes?"
      say "Snake: Tranquila, te lo agradezco. Si no fuese por el traje y la inyección, me habría convertido en un témpano."
      say "Snake: Por cierto, ¿cómo va la operación de distracción?"
      say "Campbell: Dos F-16 han despegado de Galena y se dirigen hacia allí. El radar de los terroristas ya debería haberlos localizado."
      script "MGCodec.hide; MGBinoculars.show_view(20, 26)"         # Snake mira el helipuerto con los prismaticos
      say "Snake: ¿Un Hind D? Coronel, ¿qué hace un cañonero ruso por aquí?"
      say "Campbell: No tengo ni idea, pero parece que nuestra estrategia ha dado resultado. Es su oportunidad para entrar sin ser visto."
      move LIQUID_H, [:through_on, :turn_right, [:wait, 6], :right, :right, [:opacity, 0]]   # camina hasta el Hind y sube
      script "pbSetSelfSwitch(#{LIQUID_H}, \"A\", true)"
      se "Fly"
      move_nowait SOLDIER_H, [:turn_up, [:wait, 10]] + [:up] * 8 + [:left] * 2   # a su puesto (13, 19): alli aparece Golf
      move HIND, [[:wait, 30], [:speed, 2], :up, [:speed, 3], :up, :up, [:speed, 4]] + [:up] * 11 + [[:opacity, 0]]   # sube hasta salir de plano
      wait_moves
      script "pbSetSelfSwitch(#{HIND}, \"A\", true); pbSetSelfSwitch(#{SOLDIER_H}, \"A\", true)"
      switch SW_HELI_INTRO, true
      script "MGBinoculars.hide_view; MGCodec.show"
      say "Campbell: Ya sólo quedan 18 horas hasta la hora límite. ¡Tiene que darse prisa!"
      say "Mei Ling: Vaya... debe de estar loco para pilotar un Hind con este tiempo."
      say "Snake: ¿Quién habla?"
      say "Campbell: Ah, lo siento. No les he presentado aún. Esta es Mei Ling, nuestra especialista visual y de procesamiento de datos. Ella ha diseñado su Códec."
      say "Mei Ling: Es un placer, Snake. Es todo un honor hablar con una leyenda viva como usted."
      say "Snake: ...No esperaba que una diseñadora de tecnología militar fuese tan guapa. Y tutéame."
      say "Mei Ling: Umm, te estás burlando de mí..."
      say "Mei Ling: Yo me encargo también de los datos de la misión. Si quieres que guarde tu progreso, llámame. Mi frecuencia es 140.96."
      say "Mei Ling: Ah, y otra cosa: te he instalado una Pokédex en el Códec. Registrará los datos de cada Pokémon que veas."
      say "Snake: ¿Una enciclopedia de bichos? ¿Para qué la quiero?"
      say "Mei Ling: Conoce a tu enemigo y conócete a ti mismo... Aquí cada soldado lleva sus Pokémon. Te vendrá bien saber a qué te enfrentas."
      script "$player.has_pokedex = true; $player.pokedex.unlock(-1)"
      say "\\me[Key item get]¡Snake ha recibido la Pokédex!\\wtnp[40]"
      say "Campbell: Primero quiero que se infiltre en la instalación y busque al jefe DARPA."
      say "Campbell: Y recuerde: a excepción de los prismáticos y su Pokémon, está desnudo. Tendrá que armarse con lo que encuentre."
      say "Snake: Bien. Llamaré si me siento solo."
      script "MGCodec.close"
      switch 103, true                                     # ya conoce a Mei Ling (guardar sin presentacion)
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # 2-3: consejos al acercarse a la entrada principal (derecha) y al conducto (izquierda)
  ev[2] = codec_hint(2, "Codec entrada", "$game_player.x >= 30 && $game_player.y <= 11", [
    "Campbell: Si quiere entrar, ahí está la entrada principal.", :view,
    "Campbell: Es el camino más rápido, pero existe un gran riesgo de que le vea el enemigo.",
    "Snake: Puedo llamar a la puerta y pedir que me dejen entrar. Un centinela a la izquierda y uno a la derecha... y con sus Pokémon listos.", :end], view: [20, 10])
  ev[3] = codec_hint(3, "Codec conducto", "$game_player.x <= 11 && $game_player.y <= 11", [
    "Campbell: ¿Y el conducto de aire cerca de la puerta? Debería haber otro conducto en el segundo piso.", :view,
    "Snake: No puedo verlo desde aquí.", :end,
    "Campbell: Le dejo decidir el mejor curso de acción. Confío en usted, Snake."], view: [14, 6])
  # 4-7: guardias (centinelas de la puerta; patrullas tras la escena)
  ev[4] = guard(4, 17, 9, "Delta", 2, nil)
  ev[5] = guard(5, 24, 9, "Eco", 2, nil)
  ev[6] = guard(6, 37, 11, "Foxtrot", 2, [:down] * 19 + [[:wait, 60], :turn_up, [:wait, 20]] + [:up] * 19 + [[:wait, 60]], switch: SW_HELI_INTRO)
  ev[7] = guard(7, 13, 19, "Golf", 6, [:right] * 15 + [[:wait, 50]] + [:left] * 15 + [[:wait, 50]], switch: SW_HELI_INTRO)
  # 8-9: focos de la fachada barriendo el helipuerto ("dos grandes focos que iluminan el helipuerto")
  ev[8] = event(8, "Foco", 15, 22, [page(graphic: "searchlight", through: true, blend: 1, speed: 2, freq: 6,
    route: route([:down] * 8 + [[:wait, 20]] + [:right] * 4 + [:up] * 8 + [[:wait, 20]] + [:left] * 4))])
  ev[9] = event(9, "Foco", 26, 30, [page(graphic: "searchlight", through: true, blend: 1, speed: 2, freq: 6,
    route: route([:up] * 8 + [[:wait, 20]] + [:left] * 4 + [:down] * 8 + [[:wait, 20]] + [:right] * 4))])
  # 10-14: objetos (SOCOM en el camion, chaff en el helipuerto, granadas junto al almacen -> objetos Pokemon)
  ev[10] = ration(10, 14, 34)
  ev[11] = ration(11, 37, 20)
  ev[12] = event(12, "Camion", 19, 15, [page(dir: 8, list: cmds {            # se sube por la trasera abierta
    se "Door enter"; transfer 79, 4, 9, 8
  })])
  ev[13] = event(13, "Item", 20, 26, [page, page(graphic: "Object ball", switch: SW_HELI_INTRO, list: cmds { if_script("pbItemBall(:CHAFFGRENADE, 3)") { self_switch "A", true } }),
                                      page(self_sw: "A")])
  ev[14] = event(14, "Almacen", 6, 20, [page(dir: 8, list: cmds { se "Door enter"; transfer 80, 5, 7, 8 })])   # granadas: dentro
  # 18-19: guardia de la pasarela del 2F y guardia junto a la subida del ascensor
  ev[18] = guard(18, 12, 4, "Hotel", 6, [:right] * 20 + [[:wait, 60], :turn_down, [:wait, 30]] + [:left] * 20 + [[:wait, 60], :turn_down, [:wait, 30]], switch: SW_HELI_INTRO)
  ev[19] = guard(19, 10, 33, "India", 6, [:right] * 7 + [[:wait, 50]] + [:left] * 7 + [[:wait, 50]], switch: SW_HELI_INTRO)
  # 23-24: camaras de vigilancia (junto al conducto bajo y junto a la escalera); 25: Nastasha avisa al acercarse
  ev[23] = event(23, "Camara(6)", 11, 8, [page(graphic: "camera", dir: 2, step_anime: true, through: true, dir_fix: true)])
  ev[24] = event(24, "Camara(6)", 33, 8, [page(graphic: "camera", dir: 2, step_anime: true, through: true, dir_fix: true)])
  ev[25] = event(25, "Codec Nastasha", 25, 0, [
    page(trigger: 4, switch: SW_HELI_INTRO, list: cmds {
      if_script("[[11, 8], [33, 8]].any? { |cx, cy| ($game_player.x - cx).abs <= 6 && $game_player.y - cy <= 7 }") { self_switch "A", true }
    }),
    page(trigger: 3, self_sw: "A", list: cmds {
      script "MGCodec.call(:nastasha, \"141.52\")"
      say "Nastasha: Snake, ¿me oyes? Soy Nastasha Romanenko. El Coronel me ha pedido que te asesore sobre armas y equipo."
      say "Snake: La analista militar... Trabajas desde tu casa en Los Ángeles, ¿no?"
      say "Nastasha: Da. Y desde aquí veo lo mismo que tú. Atento: en la fachada hay cámaras de seguridad."
      say "Nastasha: Son inalámbricas: transmiten la imagen a una sala de seguridad central. Si usas chaff, podrás desactivarlas un rato."
      say "Nastasha: Si te ven, todo el helipuerto sabrá que estás aquí. Mi frecuencia es 141.52."
      script "MGCodec.close"
      switch 109, true
      self_switch "B", true
    }),
    page(self_sw: "B")])
  # 15-16: conductos de ventilacion (bajo y del 2F)
  ev[15] = duct(15, 9, 8)
  ev[16] = duct(16, 20, 3)
  # 17: panel del ascensor (bajar al Muelle)
  m, x, y, d = DOCK_LIFT
  ev[17] = event(17, "Ascensor", 23, 37, [page(dir: 8, list: cmds {
    say "Es el panel del ascensor. ¿Bajar al muelle?"
    if_yes {
    script "pbBGMFade(1.0); MGLift.ride(false, down: true)"; transfer m, x, y, d
    }
  })])
  # 20-22: escena inicial: el Hind en el helipuerto, Liquid y un soldado
  ev[HIND] = event(HIND, "Hind D", 21, 32,                   # el rotor queda sobre la H (fila 26)
    [page(graphic: "hind", dir: 8, through: true, step_anime: true, dir_fix: true, speed: 4), page(self_sw: "A")])
  ev[LIQUID_H] = event(LIQUID_H, "Liquid", 17, 27, [page(graphic: "liquid", dir: 4), page(self_sw: "A")])
  ev[SOLDIER_H] = event(SOLDIER_H, "Soldado escena", 15, 27, [page(graphic: "trainer_GENOMESOLDIER", dir: 6), page(self_sw: "A")])
  ev
end
