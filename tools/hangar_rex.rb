# El hangar de REX (mapa 130, tileset 74; MGS1, cap. 24-25), hecho con bloques (PYTHONPATH=tools/pilfix python3 tools/blocks/hangar_rex_blocks.py;
# boceto work/planos/hangar_rex_plano.py). Se llega subiendo con REX en su plataforma desde la base (la escena, aparte). Sus objetos (los del
# original, en Poke Ball), la salida a la ruta de escape (cerrada hasta despues de Liquid: SW_HANGAR_EXIT) y su fantasma (fantasmas.rb).
# REX no va en las baldosas: lo pondra su evento cuando este su diseno. Uso: ruby tools/hangar_rex.rb
require_relative "blocks/blocks_map"; require_relative "base_events"
SW_HANGAR_EXIT = 259                                                 # la salida del hangar, abierta (tras Liquid)
SW_REX_DONE, SW_LIQUID_DONE = 261, 262
SW_LIQUID_SEEN, SW_SUBMIT = 220, 198
SW_LAB_MEW = 245 unless defined?(SW_LAB_MEW)
HRP = JSON.parse(File.read("work/blocks/hangar_rex_points.json"))

def hangar_rex_events
  it = HRP["items"]; ev = {}
  ev[1] = item_ball(1, *it["ration"], ":HYPERPOTION")
  ev[2] = item_ball(2, *it["ammo1"], ":ULTRABALL", 2)
  ev[3] = item_ball(3, *it["stun"], ":STUNGRENADE", 2)
  ev[4] = item_ball(4, *it["ammo2"], ":ULTRABALL", 2)
  ev[5] = item_ball(5, *it["ammo3"], ":ULTRABALL", 2)
  ev[6] = item_ball(6, *it["chaff"], ":CHAFFGRENADE", 2)
  # la salida (la corredera de las salidas laterales, tools/door_side.py): cerrada hasta despues de Liquid; la otra casilla del hueco, igual
  shut = cmds { se "MGS doorbuzz"; whisper "Snake", "Cerrada..." }
  dx, dy = HRP["door"]
  ev[10] = event(10, "Puerta", dx, dy, [page(graphic: "door_side", dir: 2, list: shut), page(graphic: "door_side", dir: 8, switch: SW_HANGAR_EXIT, through: true)])
  ev[11] = event(11, "Puerta", dx, dy - 1, [page(graphic: "door_block", dir: 2, list: shut), page(switch: SW_HANGAR_EXIT)])
  HRP["exit"].each_with_index do |(ex, ey), i|
    ev[16 + i] = event(16 + i, "Salida al túnel", ex, ey, [page, page(trigger: 1, switch: SW_HANGAR_EXIT, list: cmds { door_exit 132, 1, 7 + i, 6 })])
  end
  # REX en la plataforma octogonal (y su version destrozada tras el combate)
  ev[12] = event(12, "Metal Gear REX", 16, 15, [
    page(graphic: "$rex_hangar", dir: 2),
    page(graphic: "$rex_destrozado", dir: 2, switch: SW_REX_DONE)
  ])
  # Gray Fox en el saliente izquierdo, Liquid encima de REX destrozado, y Mew (si SW_LAB_MEW)
  lx, ly = HRP["ledge"]
  ev[13] = event(13, "Gray Fox", lx, ly, [page(through: true)])
  ev[14] = event(14, "Liquid", 16, 15, [page(through: true), page(graphic: "liquid_sin", dir: 2, switch: SW_REX_DONE, on_top: true), page(switch: SW_LIQUID_DONE)])
  ev[15] = event(15, "Mew", 17, 17, [page(through: true, step_anime: true)])
  # Escena 1: llegada con REX y combate (Gray Fox se sacrifica dentro de MGRex.midbattle, rex.rb). Snake saca a sus tres Pokemon, como contra
  # el Hind (torreA_events.rb): en fila sobre la plataforma, delante de REX
  mons = [[14, 16], [16, 16], [18, 16]]
  mons.each_index { |i| ev[22 + i] = event(22 + i, "Pokemon", 0, 0, [page(through: true)]) }
  out = mons.each_with_index.map { |(x, y), i| "(pk = $player.able_party[#{i}]) && (MGScene.send_out(#{22 + i}, MGScene.follower(pk), #{x}, #{y}, 8); pk.play_cry; pbWait(0.4))" }
  back = mons.each_index.map { |i| "MGScene.recall(#{22 + i}) if $game_map.events[#{22 + i}].character_name != ''" }
  ev[20] = event(20, "Escena: REX", 0, 0, [
    page(trigger: 3, switch: SW_REX_ARRIVED, list: cmds {
      script "$game_player.turn_up; MGRex.rise"; wait 15              # (llega subiendo con REX: MGRex.rise)
      say "Liquid: ¡Bienvenido al hangar principal, hermano! Contempla el arma definitiva: Metal Gear REX."
      say "Snake: No dejaré que la lances, Liquid. Todo ha acabado."
      say "Liquid: ¿De verdad crees eso? ¡Veamos si tus Pokémon pueden arañar siquiera su blindaje!"
      out.each { |o| script o }                                       # (saca a sus tres Pokemon)
      if_else("MGRex.battle", proc {
        back.each { |b| script b }                                    # (vuelven a sus Poke Ball)
        script "pbSEPlay('Explosion'); $game_screen.start_flash(Color.new(255, 255, 255, 220), 12); $game_screen.start_shake(5, 16, 20)"
        switch SW_REX_DONE, true; wait 24
        script "$game_player.turn_left"; wait 20                       # (Gray Fox murio en el combate, aplastado por REX: rex.rb)
        whisper "Snake", "Fox... Descansa en paz, amigo."
        script "$game_player.turn_up; MGVial.boss_heal"; wait 15
      }, proc { wait 10 })
    }),
    page(switch: SW_REX_DONE)
  ])
  # Escena 2: Liquid sin gabardina sobre REX destrozado (Les Enfants Terribles + Pentagono B-2), combate final y salida
  after_liquid = proc {
    switch SW_LIQUID_DONE, true
    script "MGScene.hide(15); pbSEPlay('Cries/MEW') if $game_switches[#{SW_LAB_MEW}]"
    script "MGVial.boss_heal"; wait 20
    say "Snake: Se acabó, Liquid..."
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡Snake! Puedes usar el túnel de carga del este: hay un aparcamiento justo a tu lado."
    say "Otacon: ¡Corre hacia la compuerta de la derecha! Yo abriré las puertas desde dentro."
    script "MGCodec.close"
    switch SW_HANGAR_EXIT, true
  }
  ev[21] = event(21, "Escena: Liquid", 0, 0, [
    page,
    page(trigger: 3, switch: SW_REX_DONE, list: cmds {
      switch SW_LIQUID_SEEN, true
      wait 15
      say "Liquid: ¿Acostándote siempre tarde, eh, Snake? No moriré mientras tú sigas con vida."
      say "Snake: Tu gran revolución ha fracasado, Liquid. ¿Qué es lo que pretendías realmente?"
      say "Liquid: Un mundo que honre como antaño a los guerreros como nosotros. Fue el último deseo de Big Boss."
      say "Liquid: Fuimos creados en los años 70 con sus células: el proyecto «Les Enfants Terribles»."
      say "Liquid: ¡Me usaron de conejillo de indias para darte a ti los genes dominantes! ¡Yo me quedé con los recesivos!"
      say "Liquid: Los Soldados Genoma también son hermanos nuestros... y todos estamos al borde de la extinción."
      say "Snake: ¿Por eso quieres el ADN de Big Boss?"
      say "Liquid: Todo ser vivo nace para transmitir sus genes. Pero primero acabaré contigo... ¡y romperé la maldición de mi linaje!"
      if_else("!$game_switches[#{SW_SUBMIT}]", proc {
        say "Liquid: Mira ahí abajo... Tu querida Meryl aún vivía hace unas horas. ¡En cuanto acabemos decidirás su destino!"
      }, proc {
        say "Liquid: Ni siquiera aguantaste en la sala de torturas y dejaste morir a tu chica... ¡Patético!"
      })
      say "Liquid: Y casi no nos queda tiempo: ahora que Metal Gear ha caído, el Pentágono viene a borrarlo todo."
      script 'MGCodec.call(:campbell, "140.85")'
      say "Snake: ¡Coronel! ¿Qué intenta hacer el Pentágono?"
      say "Campbell: El Ministro de Defensa ha tomado el control ejecutivo. Bombarderos B-2 acaban de despegar con armas nucleares para eliminar pruebas."
      say "Campbell: Tranquilo, Snake: daré la orden de retrasar el ataque para ganar tiempo. ¡Le daré la oportunidad de escapar!"
      script "MGCodec.close"
      say "Liquid: ¡Ven aquí, hermano! ¡Sin pasado ni futuro, demostremos quién merece vivir!"
      if_else("$game_switches[#{SW_LAB_MEW}]", proc {
        script "pbSEPlay('Cries/MEW'); MGScene.show(15, 'Followers/MEW', 17, 17, 8)"; wait 20
        whisper "Snake", "¿Mew...?"
        say "¡Mew ha acudido a luchar a tu lado contra el Mewtwo de Liquid!"
        if_else("MGRex.liquid_battle(mew: true) == 1", after_liquid, proc { script "MGScene.hide(15)"; wait 10 })
      }, proc {
        if_else("MGRex.liquid_battle(mew: false) == 1", after_liquid, proc { wait 10 })
      })
    }),
    page(switch: SW_LIQUID_DONE)
  ])
  ev
end

build_blocks_map(json: "work/blocks/hangar_rex_blocks.json", tileset_id: 74, map_id: HANGAR_REX, name: "REX Hangar", bgm: "Muelle",
                 events: hangar_rex_events, switches: {
                   SW_HANGAR_EXIT => "Hangar de REX: salida abierta",
                   SW_REX_DONE => "Hangar de REX: REX derrotado",
                   SW_LIQUID_DONE => "Hangar de REX: Liquid derrotado"
                 })
