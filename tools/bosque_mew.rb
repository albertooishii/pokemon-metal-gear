# El bosque de los lagos de la vision de Mew (mapa 129, tileset 73; zona nuestra, docs/diseno_pendiente.md, seccion 4), hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/bosque_mew_blocks.py), y su escena: la captura de Mew en 1968. Solo se llega en la vision
# del laboratorio secreto (lab_secreto_events.rb). Uso: ruby tools/bosque_mew.rb (antes que ruby tools/lab_secreto.rb, que lleva aqui)
require_relative "blocks/blocks_map"; require_relative "lab_secreto_events"
BMP = JSON.parse(File.read("work/blocks/bosque_mew_points.json"))

def bosque_mew_events
  ev = {}
  ev[1] = event(1, "Mew", 0, 0, [page(through: true, step_anime: true)])
  ev[2] = event(2, "Investigador", 0, 0, [page(through: true)]); ev[3] = event(3, "Investigador", 0, 0, [page(through: true)])
  mx, my = BMP["mew"]; nx, ny = BMP["net"]; (s1x, s1y), (s2x, s2y) = BMP["scientists"]
  ev[4] = event(4, "Recuerdo de Mew", 0, 0, [page, page(trigger: 3, switch: SW_LAB_FOREST, list: cmds {
    script "p = $game_player; p.transparent = p.through = true"; wait 30   # (vuelve de blanco solo, fundido.rb; la vineta de la vision sigue)
    script "MGScene.show(1, 'Followers/MEW', #{mx}, #{my}, 2)"
    move 1, [[:jump, 0, 0], [:wait, 8], :turn_left, [:jump, 0, 0], [:wait, 8], :turn_right, [:jump, 0, 0]]   # (juega junto al lago)
    say "12 de mayo de 1968. Bosque de los Lagos, al norte de Canadá."
    script "MGScene.show(2, 'trainer_SCIENTIST', #{s1x}, #{s1y}, 6); MGScene.show(3, 'trainer_SCIENTIST', #{s2x}, #{s2y}, 6)"
    script "MGScene.walk(2, #{nx - 2}, #{ny}, 6); MGScene.walk(3, #{nx - 2}, #{ny + 1}, 6)"
    say "Investigador: ...Ahí está. Tres años detrás de él y por fin lo tenemos delante."
    script "MGScene.walk(1, #{nx}, #{ny}, 4); MGScene.heart(1)"; wait 30   # (se acerca, curioso)
    say "Investigador: Míralo... Juega con nosotros. No tiene ni idea de para qué hemos venido."
    say "Investigador: Lo siento, pequeño. Te necesitamos."
    script "pbSEPlay('Battle throw')"; wait 12
    script "$game_screen.start_flash(Color.new(255, 255, 255, 220), 12); pbSEPlay('Battle recall'); MGScene.hide(1)"; wait 20
    script "pbSEPlay('Battle ball shake')"; wait 30; script "pbSEPlay('Battle ball shake')"; wait 30; script "pbSEPlay('Battle ball drop')"; wait 30
    say "Investigador: Sujeto 151... capturado."
    script "MGFade.fade_out(white: true, secs: 0.4)"                    # (a blanco: de vuelta al laboratorio, a lo que vio desde su tanque)
    script "p = $game_player; p.transparent = p.through = false; MGScene.hide(2); MGScene.hide(3)"
    switch SW_LAB_FOREST, false; switch SW_LAB_BACK, true
    transfer(LAB_SECRETO, *LAB_BACK_AT, fade: false)
  })])
  ev
end

build_blocks_map(json: "work/blocks/bosque_mew_blocks.json", tileset_id: 73, map_id: BOSQUE_MEW, name: "Mew Lake Forest", bgm: "Muelle",
                 events: bosque_mew_events, switches: { SW_LAB_FOREST => "Lab: la vision, en el bosque", SW_LAB_BACK => "Lab: de vuelta de la vision" })
