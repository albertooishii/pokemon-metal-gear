#===============================================================================
# El sujeto 000 (posjuego, las VR Missions: el autor). Superadas las VR, al recoger el huevo de Phione en el mostrador, Otacon avisa: el
# simulador ha registrado algo sin nombre ni numero en la sala de combate. Al llegar a ella, la sala se corrompe (sus baldosas, desordenadas,
# solo mientras dura: el mapa no cambia) y la pantalla se desgarra; Otacon cuenta por el codec lo de los huecos de los Pokemon borrados y Mew
# (el 15 en hexadecimal) y Missingno baja por el haz de la plataforma del rival (su sprite lo pone el autor: Graphics/Pokemon/...). Por los
# huecos de la sala, cada vez mas, se ve el mundo real: la habitacion del autor (Graphics/Pictures/mundo_real, tools/mundo_real.py).
# No se puede atrapar de verdad (el autor): si se le captura, la pantalla falla, el objeto 6 de la mochila sube 128 sin que nadie diga nada,
# Missingno se borra (del equipo o de la caja; en la Pokedex, solo visto), la VR se rompe entera (solo se ve el mundo real), se guarda la
# partida sin preguntar y el juego se reinicia solo.
# Vencido o huido, se desvanece y vuelve la proxima vez que se entre en la sala.
#===============================================================================
module MGMissingno
  SP, LEVEL = :MISSINGNO, 7                                           # (nivel 7: el autor)
  FREQ = "141.12"                                                       # (Otacon)
  WARN = ["Otacon: Snake, ¿me recibes? El simulador acaba de registrar algo que no debería estar ahí. Una entidad sin nombre y sin número.",
          "Snake: ¿Un error del programa?",
          "Otacon: Eso pensé al principio. Pero se mueve... y está en la sala de combate."]
  ROOM = ["Otacon: Monté las VR con los datos de los servidores de ArmsTech. Y dentro venía algo más: una lista de especies con huecos. Números sin nadie detrás.",
          "Otacon: Cuando se hizo este mundo, hubo Pokémon que se borraron antes de que nadie llegara a verlos. Se llevaron sus datos, pero sus huecos se quedaron.",
          "Otacon: Y en uno de ellos, el 15... el 15 en hexadecimal, alguien metió a última hora a un Pokémon que no estaba en ningún plan: Mew.",
          "Snake: ¿El de los diarios del laboratorio?",
          "Otacon: El mismo. Quizá por eso lleva dentro el ADN de todos: nació en el sitio que dejaron los demás.",
          "Otacon: Lo que tienes delante son los restos de los que se borraron. Datos que nadie reclamó. Ten cuidado, Snake."]
  module_function

  def st = MGVR.state
  def waiting? = !!st[:egg] && st[:m000] != :gone                       # (tras el huevo de Phione: superadas las VR; hasta capturarlo)

  def warn                                                              # (en el mostrador, tras el huevo: MGVR.lobby)
    return if !waiting? || st[:m000_warned]
    WARN.each { |l| pbMessage(_INTL(l)) }
    st[:m000_warned] = true
  end
  def here? = waiting? && st[:m000_warned]                              # (en la sala, en vez de los combates: MGVR.arena)

  def encounter
    corrupt(true); holes(18); tear(1.2)
    MGCodec.call(:otacon, FREQ); ROOM.each { |l| pbMessage(_INTL(l)); holes(5) }; MGCodec.close   # (cada vez mas rota)
    e = $game_map.events[MGVR::RIVAL]
    if e
      e.character_name = pbResolveBitmap("Graphics/Characters/Followers/#{SP}") ? "Followers/#{SP}" : ""
      e.direction = 2; e.opacity = 255; e.transparent = false
      MGVR.descend_sprite(e); holes(30); tear(0.6)
    end
    GameData::Species.play_cry(SP) rescue nil
    setBattleRule("canLose"); setBattleRule("backdrop", "blanco")        # (el fondo, todo blanco, como en Rojo y Azul: el autor)
    before = owned
    white_battle { MGBattleLook.during(zoom: ZOOM) { WildBattle.start_core(Pokemon.new(SP, LEVEL)) } }   # (grande, en blanco: el autor)
    return trick if owned > before                                      # (capturado: el engano)
    e&.character_name = ""; tear(0.8)                                   # (vencido o huido: se desvanece; vuelve la proxima vez)
    pbMessage(_INTL("Otacon: Ha desaparecido... pero no del todo. Sigue en los datos."))
  ensure
    corrupt(false)
  end

  ZOOM = 1.6                                                            # (lo mas grande que cabe entero, sobre las fichas: el autor)
  def white_battle                                                      # (su combate, todo en blanco: tambien la barra de mensajes, con el texto
    base, shadow = Battle::Scene::MESSAGE_BASE_COLOR.clone, Battle::Scene::MESSAGE_SHADOW_COLOR.clone   #   en oscuro para que se lea; luego,
    Battle::Scene::MESSAGE_BASE_COLOR.set(48, 48, 56); Battle::Scene::MESSAGE_SHADOW_COLOR.set(200, 200, 208)   # como estaba)
    yield
  ensure
    Battle::Scene::MESSAGE_BASE_COLOR.set(base.red, base.green, base.blue); Battle::Scene::MESSAGE_SHADOW_COLOR.set(shadow.red, shadow.green, shadow.blue)
  end

  def owned = $player.party.count { |pk| pk.species == SP } + $PokemonStorage.boxes.sum { |b| b.pokemon.count { |pk| pk&.species == SP } }

  def trick
    pbBGMStop; tear(1.6)
    six = $bag.pockets.compact.flatten(1).reject { |it, _| GameData::Item.get(it).is_important? }[5]   # (el objeto 6 de la mochila, de los
    six[1] = [six[1] + 128, Settings::BAG_MAX_PER_SLOT].min if six      #   que se tienen varios (no los objetos clave), contando bolsillo tras
    #                                                                     bolsillo como la bolsa unica de Rojo y Azul: 128 mas, sin decir nada)
    if (i = $player.party.rindex { |pk| pk.species == SP })            # (se borra: del equipo o de la caja; en la Pokedex, solo visto)
      $player.party.delete_at(i)
    else
      $PokemonStorage.boxes.each { |b| b.pokemon.each_index { |j| b.pokemon[j] = nil if b.pokemon[j]&.species == SP } }
    end
    $player.pokedex.instance_variable_get(:@owned)&.delete(SP)
    $player.pokedex.refresh_accessible_dexes
    st[:m000] = :gone; st[:open] = false
    shatter                                                             # (la VR, rota entera: solo se ve el mundo real, hasta el reinicio)
    corrupt(false)
    MGVR.jump(MGVR::LOBBY, *MGVR::BACK, 2)                              # (en la recepcion: al cargar, todo en su sitio)
    tear(1.0)
    Game.save                                                           # (sin preguntar, y se reinicia solo: el autor)
    Graphics.freeze
    raise Reset.new
  ensure
    @real&.bitmap&.dispose; @real&.dispose; @real_vp&.dispose; @real = @real_vp = nil
  end

  REAL = "Graphics/Pictures/mundo_real"                                # (el mundo real: la habitacion del autor, tools/mundo_real.py)
  def corrupt(on)                                                       # la sala, rota: algunas baldosas desordenadas y, debajo del mapa, el
    d = $game_map.data                                                  #   mundo real, que se ve por los huecos (holes); solo mientras dura:
    if on                                                               #   el mapa del juego no cambia
      return if @orig
      @orig = Marshal.load(Marshal.dump(d))
      r = Random.new(0x15)
      (d.xsize * d.ysize / 8).times do
        x1, y1, x2, y2 = r.rand(d.xsize), r.rand(d.ysize), r.rand(d.xsize), r.rand(d.ysize)
        2.times { |z| d[x1, y1, z], d[x2, y2, z] = d[x2, y2, z], d[x1, y1, z] }
      end
      @bg_vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @bg_vp.z = -50   # (entre el panorama y el mapa, fijo en la pantalla)
      @bg = Sprite.new(@bg_vp); @bg.bitmap = RPG::Cache.load_bitmap("", REAL)
    elsif @orig
      d.xsize.times { |x| d.ysize.times { |y| d.zsize.times { |z| d[x, y, z] = @orig[x, y, z] } } }
      @orig = nil
      @bg&.dispose; @bg_vp&.dispose; @bg = @bg_vp = nil
    end
  end
  def holes(n)                                                          # n huecos mas en la sala: por ellos, el mundo real
    d = $game_map.data                                                  # (solo donde hay sala: en lo negro de fuera no se notan)
    full = []; d.xsize.times { |x| d.ysize.times { |y| full << [x, y] if d.zsize.times.any? { |z| d[x, y, z] != 0 } } }
    full.sample(n).each { |x, y| d.zsize.times { |z| d[x, y, z] = 0 } }
    Graphics.update
  end
  def shatter                                                           # la VR, rota entera: el mundo real encima de todo, temblando
    @real_vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @real_vp.z = 99_996
    @real = Sprite.new(@real_vp); @real.bitmap = RPG::Cache.load_bitmap("", REAL)
    t0 = System.uptime
    while (t = System.uptime - t0) < 2.2
      @real.opacity = t < 0.5 ? (rand < 0.5 ? 0 : 255) : 255           # (parpadea al romperse y se queda)
      @real.x = rand < 0.12 ? rand(-6..6) : 0
      Graphics.update; Input.update
    end
    @real.x = 0
  end

  def tear(secs)                                                        # la pantalla, desgarrada: franjas que se corren a los lados
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 99_995
    src = Graphics.snap_to_bitmap; sp = Sprite.new(vp); sp.bitmap = Bitmap.new(w, h)
    t0 = System.uptime
    while System.uptime - t0 < secs
      sp.bitmap.clear
      y = 0
      while y < h
        bh = 4 + rand(28); dx = rand < 0.35 ? rand(-40..40) : 0
        sp.bitmap.blt(dx, y, src, Rect.new(0, y, w, bh))
        sp.bitmap.fill_rect(0, y, w, 1, Color.new(32, 224, 208, 90)) if rand < 0.15
        y += bh
      end
      sp.opacity = rand < 0.1 ? 120 : 255
      Graphics.update; Input.update
    end
  ensure
    sp&.bitmap&.dispose; sp&.dispose; src&.dispose; vp&.dispose
  end
end

class Battle::Scene                                                     # (la barra de mensajes de su combate, blanca y opaca: el fondo "blanco")
  alias __mg_m000_pbInitSprites pbInitSprites unless method_defined?(:__mg_m000_pbInitSprites)
  def pbInitSprites
    __mg_m000_pbInitSprites
    mb = @sprites["messageBox"]
    return if !mb || @battle.backdrop != "blanco"
    b = Bitmap.new(Graphics.width, 96); b.fill_rect(b.rect, Color.new(255, 255, 255))
    mb.bitmap = b; mb.opacity = 255
  end
end
