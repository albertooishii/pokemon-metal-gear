# Arranca el juego desde la partida guardada, pero en otro sitio: para probar una zona sin ir andando hasta ella. Despues se juega normal
# (no guarda nada por su cuenta: si guardas tu, se guarda donde estes). Con MG_ON / MG_OFF se encienden o apagan interruptores antes de llegar.
# Uso (desde game/): MG_TEST=../tools/ir_a.rb MG_MAPA=132 MG_X=1 MG_Y=7 [MG_DIR=6] [MG_ON=198] [MG_OFF=265] ./mkxp-z.x86_64
Game.load(SaveData.read_from_file(SaveData::FILE_PATH))
ENV["MG_ON"].to_s.split(",").each { |s| $game_switches[s.to_i] = true }
ENV["MG_OFF"].to_s.split(",").each { |s| $game_switches[s.to_i] = false }
$game_temp.player_new_map_id = ENV["MG_MAPA"].to_i
$game_temp.player_new_x, $game_temp.player_new_y = ENV["MG_X"].to_i, ENV["MG_Y"].to_i
$game_temp.player_new_direction = (ENV["MG_DIR"] || 2).to_i
$game_temp.player_transferring = true
$scene = Scene_Map.new
$scene.main until $scene.nil?
