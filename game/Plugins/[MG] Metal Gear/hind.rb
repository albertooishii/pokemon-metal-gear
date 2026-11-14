#===============================================================================
# Pokemon Metal Gear: el Hind D de la azotea de la Torre B (MGS1, cap. 19, "Soy tu sombra").
#   Liquid espera en su Hind sobre la azotea (tools/torreA_events.rb, la escena) y el combate es de 3 de tus Pokemon contra el propio
#   helicoptero (un jefe unico: la especie HINDD de tools/pbs.rb, con su sprite animado de tools/hind_combate.py), con el DBK de jefe (PS
#   multiplicados, inmune a estados, retroceso, KO directo, sin huida). Por su cuenta usa la ametralladora (Pin Misil), sus misiles (Bomba
#   Iman) y el viento del rotor (Tajo Aereo); y las fases de MGS1, solo en ellas: a media vida se aleja y lanza el misil izquierdo (Onda
#   Ignea, a los tres: "¡¡Muere!!"), luego baja por debajo de la azotea (Vuelo: no se le ve, solo se oye el rotor; al salir, "¡¡Toma
#   esto!!") y, al final, el misil derecho, y Liquid se rie. Al acabar, en el mapa, Snake le apunta con el Stinger (MGStinger: la cabina con
#   Liquid y su visor; con A, el golpe de gracia), el misil le da y, ardiendo y sin control, dispara a la azotea. Sin ayudas: los textos cuentan lo que hace, no que hacer. Al ganar, la azotea queda con los dos misiles (MGTiles: sus zonas
#   calcinadas) y en el mapa el Hind arde, gira sin control y cae por detras del edificio; abajo, la bola de fuego.
#   En el mapa (MGS1): sube de debajo, tapado por el edificio, hasta quedarse detras de la barandilla de arriba de la azotea, delante de
#   Snake; es un dibujo aparte (el Hind cenital, Characters/hind), recortado por el borde de la azotea (lo de debajo, tras el edificio) y con
#   la fila de la barandilla delante (sus baldosas del mapa, redibujadas encima: entre sus barrotes se le ve).
#   No se captura ni sale en la Pokedex (Flags = MGNoDex).
#===============================================================================
module MGHind
  NOSE_EV = 61                                                    # su morro (de ahi el zoom a la cabina), en el mapa del tejado
  RAIL_Y = 38                                                     # lo alto de la barandilla de arriba de la azotea de la B (px del mapa)
  COVER_ROWS = 21                                                 # (lo que se redibuja delante del Hind: hasta donde llega al subir y al caer)
  ROOF_Y = 64                                                     # (y el borde de la azotea: por debajo, el edificio tapa al Hind; por encima, la
  #                                                                 barandilla, redibujada delante, deja verlo entre sus barrotes)
  HUB_DY = 202                                                    # (el rotor, sobre ella: la barandilla solo le tapa la punta del morro)
  SW_SCENE, SW_DONE = 226, 227                                     # Liquid ha llegado con el Hind; el Hind, derribado (la azotea, quemada)
  LEVEL, HP_LEVEL = 34, 3
  IMMUNE = [:ALLSTATUS, :FLINCH, :OHKO, :ESCAPE, :PPLOSS, :TYPECHANGE]   # (una maquina: ni estados, ni retroceso...)
  module_function

  def present? = $game_switches[SW_SCENE] && !$game_switches[SW_DONE]
  def battling? = @battling

  # el combate (true si se gana). En un combate de 3 contra 1 si hay tres que puedan luchar; si no, con los que haya
  def battle
    pk = Pokemon.new(:HINDD, LEVEL); pk.hp_level = HP_LEVEL; pk.immunities = IMMUNE.dup; pk.shiny = false; pk.calc_stats; pk.heal
    n = [$player.able_pokemon_count, 3].min
    setBattleRule("#{n}v1") if n > 1
    setBattleRule("backdrop", "azotea"); setBattleRule("battleBGM", MGRoof::MUSIC); setBattleRule("cannotRun")
    setBattleRule("battleIntroText", _INTL("¡Liquid ataca con el Hind D!"))
    setBattleRule("midbattleScript", :mg_hind)
    @battling = true                                                # (el del mapa sigue: la transicion y el combate van por encima)
    WildBattle.start(pk)
    $game_switches[SW_DONE]                                         # (lo pone ended al ganar)
  end

  # al acabar (aun con la pantalla del combate): si pierde, Liquid se va (la escena empieza de nuevo al continuar)
  def ended(outcome)
    return if !@battling
    @battling = false
    if outcome == 1
      $game_switches[SW_DONE] = true                                  # (la azotea se quema despues, con sus disparos sin control: rampage)
    else
      $game_switches[SW_SCENE] = false; dispose
    end
    $game_map.need_refresh = true
  end

  def say(battle, text) = battle.pbDisplayPaused(text)

  # las fases (en su turno, antes de atacar): cada una una vez y en orden, aunque un golpe fuerte se salte algun umbral
  def midbattle(battle, trigger)
    hind = battle.battlers.find { |b| b && b.opposes?(0) && b.species == :HINDD } or return
    st = (battle.instance_variable_get(:@mg_hind) || battle.instance_variable_set(:@mg_hind, {}))
    case trigger
    when "RoundStartCommand_1_foe"
      battle.disablePokeBalls = true
    when "TurnStart_foe"
      return if hind.fainted?
      if hind.effects[PBEffects::TwoTurnAttack]                          # (sale de debajo de la azotea: el segundo turno de Vuelo)
        say(battle, _INTL("Liquid: ¡¡Toma esto!!")); return
      end
      f = hind.hp.to_f / hind.totalhp
      phase = (!st[:m1] && f <= 0.5 && :m1) || (st[:m1] && !st[:fly] && f <= 0.34 && :fly) || (st[:fly] && !st[:m2] && f <= 0.2 && :m2)
      return if !phase
      move = phase == :fly ? :FLY : :HEATWAVE                         # (los de las fases no los tiene: se le dan solo para ese turno, y la IA
      hind.moves.pop if hind.moves.size > 3                              #   no los elige por su cuenta)
      hind.moves.push(Battle::Move.from_pokemon_move(battle, Pokemon::Move.new(move)))
      MidbattleHandlers.trigger(:midbattle_triggers, "useMove", battle, hind.index, nil, move)
      return hind.moves.pop if battle.choices[hind.index][2]&.id != move   # (no ha podido: lo intenta en su siguiente turno)
      st[phase] = true
      case phase
      when :m1 then say(battle, _INTL("¡El Hind D se aleja de la azotea y se pone de cara a la torre!")); say(battle, _INTL("Liquid: ¡¡Muere!!"))
      when :m2 then say(battle, _INTL("¡El Hind D se aleja otra vez y apunta al otro lado de la azotea!")); st[:laugh] = true
      end
    when "AfterMove_foe"
      say(battle, _INTL("Liquid: ¡Ja, ja, ja, ja, ja!")) if st.delete(:laugh)
    when "RoundEnd_foe"                                                  # (el de la fase, usado: se le quita; Vuelo, tras su segundo turno)
      hind.moves.pop if hind.moves.size > 3 && !hind.effects[PBEffects::TwoTurnAttack]
    end
  end

  #-----------------------------------------------------------------------------
  # En el mapa: el Hind, un dibujo aparte (el charset cenital, con el morro hacia Snake y el rotor girando), en la capa del mapa, justo sobre
  # el suelo, con lo de delante redibujado encima (cover): la barandilla y los pilares (entre sus barrotes se le ve) y la azotea y lo de
  # debajo (lo que baja del borde, tras el edificio). Snake, sus Pokemon, sus huellas, la bruma y la sacudida van por encima, como siempre.
  # Su humo (la estela al arder y la columna que sube de abajo al final), igual: entre el Hind y lo de delante (haze).
  # rise: sube de debajo hasta su sitio (y espera); stinger: Snake le dispara con la mira; crash_start: arde y gira sin control; rampage: dispara sin control a la azotea;
  # crash_fall: cae tras el edificio (y espera a que se pierda); fireball: abajo, la bola de fuego y la columna de humo que sube
  #-----------------------------------------------------------------------------
  def now = System.uptime

  def rise(x, secs = 2.8)
    dispose
    $game_switches[SW_SCENE] = true
    @bmp = RPG::Cache.character("hind", 0); @fw, @fh = @bmp.width / 4, @bmp.height / 4
    @heli = Sprite.new(Spriteset_Map.viewport); @heli.bitmap = @bmp; @heli.src_rect.set(0, 0, @fw, @fh); @heli.ox, @heli.oy = @fw / 2, @fh / 2
    @heli.z = 0; pbDayNightTint(@heli)                                          # (z 0, creado despues de las baldosas: sobre ellas; bajo las huellas, 1)
    @haze = Sprite.new(Spriteset_Map.viewport); @haze.z = 0; @haze.bitmap = Bitmap.new(Graphics.width, Graphics.height); pbDayNightTint(@haze)
    @puffs = []; @fired = false; cover                                          # (el humo y, encima, lo de delante: por ese orden)
    top, @hub = ROOF_Y + (@fh / 2) + 8, [x, RAIL_Y - HUB_DY]; @t0 = now; @crash = @fall = nil
    @y = top; update                                                            # (en su sitio antes de pintarse: si no, un fotograma en la esquina)
    t0 = now
    loop do                                                                     # (de tapado del todo a su sitio, frenando)
      k = [(now - t0) / secs, 1].min; e = 1 - ((1 - k)**3)
      @y = top + ((@hub[1] - top) * e)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
  end

  def crash_start
    @crash = now; @puff_at = 0
    pbSEPlay("Anim/PRSFX- Explosion2", 80, 120); $game_screen.start_shake(4, 10, 16); MGRumble.pulse(400, 0.5)
  end

  # el Stinger (MGS1): Snake lo saca y apunta a la cabina, con Liquid dentro (MGStinger: la vista del Stinger); con A, el golpe de gracia: el
  # misil sube de abajo hasta el Hind y estalla
  def stinger
    pbSEPlay("MGS item equip"); pbWait(0.3)
    MGStinger.aim("hind_cabina", 256, 140)
    pbSEPlay("MGS tank cannon", 70, 140)
    hx, hy = @hub[0], @y || @hub[1]
    MGRoof.strike((hx - 16) / 32.0, (hy - 32) / 32.0, 0.55, [Graphics.width / 2, Graphics.height + 16])
  end

  # ardiendo y sin control, dispara a la azotea: sus misiles dejan lo quemado (MGTiles) y la barandilla arrancada; la camara, de la mira a la
  # azotea con el Hind encima: los dos seguidos, el de la derecha de cerca y el otro, fuera de plano, donde daba el puente; y luego la camara
  # baja a verlo, recien quemado y humeando (asi no se ve lo quemado, ni la MT que se le cayo, antes de que caiga)
  def rampage
    col = (@hub[0] - 16) / 32.0
    MGCam.look(col, -1, 0.5, free: true)
    MGRoof.strike(12, 3, 0.45, MGRoof.screen(*@pos)) { burn { |_, y| y < 8 } }
    MGRoof.strike(6, 11, 0.35, MGRoof.screen(*@pos)) { burn { |_, y| y >= 8 } }
    6.times { MGPuffs.add((6 * 32) + 16 + rand(-40..40), (12 * 32) + rand(-12..12), rise: 30, life: 2.4, zoom: [2.0, 5.0], color: Color.new(52, 50, 54, 200)) }
    MGCam.look(col, 7, 0.6)
    pbWait(0.8)
    MGCam.look(col, -1, 0.6, free: true)
  end

  def burn(&sel)
    MGTiles.swap(MGTiles.cells(SW_DONE).select { |x, y, *| sel.call(x, y) })
    cover                                                                         # (lo de delante, ya quemado y con la barandilla arrancada)
  end

  def crash_fall
    @fall = now
    (Graphics.update; Input.update; pbUpdateSceneMap) while @heli
  end

  def fireball
    pbSEPlay("Anim/PRSFX- Explosion2", 90, 60); $game_screen.start_shake(6, 12, 30); MGRumble.pulse(700, 0.8)
    $game_screen.start_flash(Color.new(255, 150, 60, 150), 20)
    @smoke_until = now + 6; @fired = true; @smoke_cx = ($game_player.x * 32) + 16   # (alrededor de Snake, que se asoma)
  end

  def dispose
    [@cover, @haze].each { |sp| sp&.bitmap&.dispose; sp&.dispose }; @heli&.dispose; @heli = @cover = @haze = nil
  end

  # lo de delante del Hind, con sus baldosas de ahora: encima del borde de la azotea, la barandilla y los pilares (sin el vacio de detras:
  # entre sus barrotes se le ve); del borde para abajo, todo (tras el edificio no se le ve)
  def cover
    @cover&.bitmap&.dispose; @cover ||= Sprite.new(Spriteset_Map.viewport); @cover.z = 0   # (creado despues que el Hind y su humo: encima)
    ts = RPG::Cache.tileset($game_map.tileset_name); edge = ROOF_Y / 32; b = Bitmap.new($game_map.width * 32, COVER_ROWS * 32)
    $game_map.width.times do |x|
      COVER_ROWS.times do |y|
        (y < edge ? [1, 2] : [0, 1, 2]).each do |l|
          id = $game_map.data[x, y, l]
          b.blt(x * 32, y * 32, ts, Rect.new(((id - 384) % 8) * 32, ((id - 384) / 8) * 32, 32, 32)) if id && id >= 384
        end
      end
    end
    @cover.bitmap = b; pbDayNightTint(@cover)
  end

  def update
    return if !@cover
    return dispose if $game_map&.map_id != MGRoof::MAP
    smoke if @smoke_until
    @cover.x, @cover.y = MGRoof.screen(0, 0); haze
    return dispose if !@heli && @fired && !@smoke_until && @puffs.empty?       # (acabado el humo de abajo: todo fuera)
    return if !@heli
    t = now - @t0; x = @hub[0]; y = @y || @hub[1]
    @heli.src_rect.x = @fw * ((t * 12).to_i % 4)                                 # (el rotor)
    if @crash                                                                   # (arde: gira cada vez mas deprisa, se ladea y, al caer, se hunde
      tc = now - @crash; tf = @fall ? now - @fall : 0                           #   tras el edificio)
      x += (tc * 8); y += (tf * tf * 260) - (tc * 3)
      @heli.angle = -((tc * 40) + (tc * tc * 22)); @heli.zoom_x = @heli.zoom_y = [1 - (tf * 0.15), 0.6].max
      smoke_trail(x, y)
    else
      y += Math.sin(t * 2.2) * 3                                                # (el vaiven)
    end
    @pos = [x, y]; @heli.x, @heli.y = MGRoof.screen(x, y)
    return if !@fall || @heli.y - (Math.hypot(@heli.ox, @heli.oy) * @heli.zoom_y) < MGRoof.screen(0, ROOF_Y)[1]   # (girado: su esquina mas alta)
    @heli.dispose; @heli = nil                                                  # (perdido del todo tras el edificio)
  end

  # una voluta de humo (como las de MGPuffs, en px del mapa), detras de lo de delante
  def puff(x, y, rise:, life:, drift: 0, zoom:, color:) = @puffs << [x, y, rise, life, drift, rand * 6, zoom, color, now]
  def puff_bitmap(c) = (@pbs ||= {})[[c.red, c.green, c.blue, c.alpha]] ||= Bitmap.new(12, 10).tap { |b| [[2, 4], [4, 2], [6, 2], [8, 4], [4, 6], [6, 6]].each { |px, py| b.fill_rect(px, py, 2, 2, c) } }

  def haze
    b = @haze.bitmap; b.clear
    @puffs.reject! do |x, y, rise, life, drift, ph, (z0, z1), c, born|
      k = (now - born) / life
      next true if k >= 1
      sx, sy = MGRoof.screen(x + (drift * (now - born)) + (Math.sin((k * 6) + ph) * 4), y - (rise * k))
      z = z0 + ((z1 - z0) * k); pb = puff_bitmap(c)
      b.stretch_blt(Rect.new((sx - (6 * z)).round, (sy - (5 * z)).round, (12 * z).round, (10 * z).round), pb, pb.rect, (255 * (1 - (k * k))).round)   # (bajo la
      #                                                                                                                                     bruma: opaco)
      false
    end
  end

  def smoke_trail(x, y)                                                         # (solo mientras se le ve: tras el edificio, no)
    return if now < @puff_at || y > ROOF_Y
    @puff_at = now + 0.05
    puff(x + rand(-20..20), y + rand(-16..16), rise: 24, life: 1.6, zoom: [2.5, 5.5], color: Color.new(78, 74, 80, 255))
    puff(x + rand(-12..12), y + rand(-10..10), rise: 10, life: 0.5, zoom: [1.5, 3.0], color: Color.new(255, 140, 50, 255)) if rand < 0.7
  end

  # la columna de humo y llamas que sube de la base de la torre (de detras del borde de arriba de la azotea): ancha, mas densa por donde
  # se asoma Snake
  SMOKE_W = 130                                                    # (px del mapa a cada lado, cada vez menos hacia los bordes)
  FLAME, FLAME_D = Color.new(255, 150, 50, 255), Color.new(232, 96, 40, 255)
  def smoke
    return @smoke_until = nil if now > @smoke_until
    return if now < (@smoke_at || 0)
    @smoke_at = now + 0.02
    2.times do                                                                  # (casi todo llamas, altas)
      x, y = @smoke_cx + ((rand - rand) * SMOKE_W), ROOF_Y - 4
      puff(x, y, rise: rand(110..190), life: 1.8, drift: 4, zoom: [3.0, 6.5], color: rand < 0.5 ? FLAME : FLAME_D)
    end
    return if rand > 0.25                                                       # (y algo de humo alrededor, de los lados por encima: no una
    a = rand * Math::PI                                                         #   columna)
    puff(@smoke_cx + (Math.cos(a) * SMOKE_W * 1.15), ROOF_Y - 4 - (Math.sin(a) * 175), rise: 30, life: 1.8, drift: 4, zoom: [3.0, 5.5],
         color: Color.new(96, 90, 94, 255))
  end
end

#-------------------------------------------------------------------------------
# La vista del Stinger (MGS1), a pantalla completa: lo que se apunta (una imagen: la cabina del Hind, con Liquid dentro), con su visor en el
# verde de los prismaticos: la escala de la izquierda, las lineas finas que cruzan la pantalla, la reticula en M con su corchete y "STINGER"
# abajo. La reticula va con el pulso de Snake hasta asentarse en el blanco (tx, ty); al fijarlo, el pitido, en rojo y el aviso "A Golpe de
# gracia"; vuelve al pulsar A (con un destello)
#-------------------------------------------------------------------------------
module MGStinger
  GREEN, SHADOW, RED, SKY = Color.new(140, 240, 170), Color.new(0, 30, 10), Color.new(240, 84, 66), Color.new(14, 18, 30)
  module_function

  def aim(pic, tx, ty, settle = 1.8)
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 5060; vp.color = Color.new(0, 0, 0, 255)
    sky = Sprite.new(vp); sky.bitmap = Bitmap.new(w, h); sky.bitmap.fill_rect(0, 0, w, h, SKY)
    view = Sprite.new(vp); view.bitmap = RPG::Cache.picture(pic)
    hud = Sprite.new(vp); hud.bitmap = hud_bitmap
    marks = [reticle(GREEN), reticle(RED)]; ret = Sprite.new(vp); ret.bitmap = marks[0]; ret.ox = w; ret.oy = h
    t0 = System.uptime; locked = false
    loop do
      t = System.uptime - t0; k = [1 - (t / settle), 0].max                   # (el pulso, cada vez mas quieto: se asienta en el blanco)
      vp.color.alpha = [255 * (1 - (t / 0.25)), 0].max
      view.oy = 4 + (Math.sin(t * 9) * 1.5).round                              # (la cabina tiembla con el rotor)
      ret.x = tx + (Math.sin(t * 2.3) * 34 * k).round; ret.y = ty + (Math.cos(t * 1.7) * 24 * k).round
      if !locked && t > settle
        locked = true; ret.bitmap = marks[1]; pbSEPlay("Anim/PRSFX- Lock On"); MGHint.show(["boton_a", _INTL("Golpe de gracia")])
      end
      Graphics.update; Input.update; pbUpdateSceneMap
      break if locked && Input.trigger?(Input::USE)
    end
    MGHint.show(nil)
    vp.color = Color.new(255, 255, 255, 200)
    t0 = System.uptime
    (vp.color.alpha = 200 * (1 - ((System.uptime - t0) / 0.2)); Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t0 < 0.2
    [sky, hud].each { |sp| sp.bitmap.dispose }; marks.each(&:dispose)
    [sky, view, hud, ret].each(&:dispose); vp.dispose
  end

  def line(b, x0, y0, x1, y1, c)                                              # (de dos en dos px: pixeles de arte)
    n = [((x1 - x0).abs / 2), ((y1 - y0).abs / 2), 1].max
    (0..n).each { |i| b.fill_rect((x0 + ((x1 - x0) * i / n)) & ~1, (y0 + ((y1 - y0) * i / n)) & ~1, 2, 2, c) }
  end

  # la reticula: las lineas finas que cruzan la pantalla (con hueco en medio), la M y su corchete; en un lienzo del doble, con el centro en medio
  def reticle(c)
    w, h = Graphics.width, Graphics.height; b = Bitmap.new(w * 2, h * 2); f = Color.new(c.red, c.green, c.blue, 110)
    b.fill_rect(0, h, w - 44, 2, f); b.fill_rect(w + 44, h, w - 44, 2, f); b.fill_rect(w, 0, 2, h - 40, f); b.fill_rect(w, h + 42, 2, h - 42, f)
    [[-28, 6, -14, -8], [-14, -8, 0, 4], [0, 4, 14, -8], [14, -8, 28, 6]].each { |x0, y0, x1, y1| line(b, w + x0, h + y0, w + x1, h + y1, c) }
    b.fill_rect(w - 34, h + 22, 70, 2, c); b.fill_rect(w - 34, h + 14, 2, 8, c); b.fill_rect(w + 34, h + 14, 2, 8, c)
    b
  end

  # lo fijo: la escala de la izquierda (de 20 a -20) y "STINGER" abajo a la derecha
  def hud_bitmap
    w, h = Graphics.width, Graphics.height; b = Bitmap.new(w, h); pbSetSmallFont(b); f = Color.new(GREEN.red, GREEN.green, GREEN.blue, 150)
    b.fill_rect(70, 36, 2, h - 108, f)
    texts = (-4..4).map do |k|
      y = (h / 2) + (k * 34) - 22; b.fill_rect(70, y + 10, 14, 2, f)
      [(k > 0 ? "-" : "") + format("%02d", k.abs * 5), 62, y, :right, GREEN, SHADOW]
    end
    pbDrawTextPositions(b, texts + [[_INTL("STINGER"), w - 14, h - 34, :right, GREEN, SHADOW]])
    b
  end
end

MidbattleHandlers.add(:midbattle_scripts, :mg_hind, proc { |battle, _idx, _target, trigger| MGHind.midbattle(battle, trigger) })
EventHandlers.add(:on_end_battle, :mg_hind, proc { |outcome, _can_lose| MGHind.ended(outcome) })

# en el combate se sigue oyendo el rotor (Essentials pausa el sonido de fondo del mapa al entrar; al acabar, vuelve el del mapa): escondido
# bajo la azotea (Vuelo), solo se le oye, como en MGS1
class Battle::Scene
  alias __mg_hind_pbStartBattle pbStartBattle unless method_defined?(:__mg_hind_pbStartBattle)
  def pbStartBattle(battle)
    pbBGSPlay(MGRoof::ROTOR, 75) if MGHind.battling?
    __mg_hind_pbStartBattle(battle)
  end
end

# en el combate es el Hind de Liquid, no uno "salvaje" (solo su nombre, como "{1} salvaje" o "{1} rival" en la traduccion); y al usar
# Vuelo, baja por debajo de la azotea (MGS1: se esconde, solo se oye)
class Battle::Battler
  alias __mg_hind_pbThis pbThis unless method_defined?(:__mg_hind_pbThis)
  def pbThis(lowerCase = false) = @species == :HINDD ? name : __mg_hind_pbThis(lowerCase)
end

class Battle::Move::TwoTurnAttackInvulnerableInSky
  alias __mg_hind_charging pbChargingTurnMessage unless method_defined?(:__mg_hind_charging)
  def pbChargingTurnMessage(user, targets)
    return __mg_hind_charging(user, targets) if user.species != :HINDD
    @battle.pbDisplay(_INTL("¡{1} baja por debajo de la azotea! Se oye el rotor, pero no se le ve...", user.pbThis))
  end
end

# las especies propias que no son Pokemon de verdad (Flags = MGNoDex: el Hind D) no salen en la Pokedex ni cuentan como vistas
module MGNoDex
  def self.hidden?(species) = GameData::Species.try_get(species)&.has_flag?("MGNoDex")
end

module GameData
  class Species
    class << self
      alias __mg_nodex_each_species each_species unless method_defined?(:__mg_nodex_each_species)
      def each_species(&block) = __mg_nodex_each_species { |s| block.call(s) if !s.has_flag?("MGNoDex") }
    end
  end
end

class Player::Pokedex
  %i[set_seen set_owned register].each do |m|
    alias_method :"__mg_nodex_#{m}", m unless method_defined?(:"__mg_nodex_#{m}")
    define_method(m) { |species, *args| send(:"__mg_nodex_#{m}", species, *args) if !MGNoDex.hidden?(species.is_a?(Pokemon) ? species.species : species) }
  end
  alias __mg_nodex_register_last_seen register_last_seen unless method_defined?(:__mg_nodex_register_last_seen)
  def register_last_seen(pkmn) = (__mg_nodex_register_last_seen(pkmn) if !MGNoDex.hidden?(pkmn.species))
end

class Scene_Map
  alias __mg_hind_update_spritesets updateSpritesets unless method_defined?(:__mg_hind_update_spritesets) || private_method_defined?(:__mg_hind_update_spritesets)
  def updateSpritesets(*args)
    __mg_hind_update_spritesets(*args)
    MGHind.update
  end
end
