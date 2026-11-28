# (MG_TEST, desde tools/recuerdos_lore.py) Captura en el motor los tres recuerdos de la conversacion con Liquid sobre REX:
#   - bosque (mapa 129, 1968): Mew junto al lago acercandose a los dos investigadores con el corazon encima.
#   - ditto  (mapa 123, 1970-1972): paneo por los cuatro tanques (un Ditto sin transformar en cada uno) sin los papeles del suelo.
#   - mewtwo (mapa 123, 2005): Liquid ya frente al tanque entero de Mewtwo hablando con el un rato y marchándose despues (sin papeles).
eval(File.read(ENV["MG_LORE_DATA"])) # define M2_WHOLE y NO_PAPERS desde los JSON de bloques

OUT = ENV["MG_LORE_RAW"] || "../work/capturas/lore_raw"
EVERY = 4 # 15 fps (MGFlash::FPS)

module MGRadar
  def self.update = dispose
end

def kill_signpost
  ($scene.spriteset&.getAnimations || []).each { |s| s.dispose if s.is_a?(LocationWindow) }
end

def dump_snap(dir, idx)
  bmp = Graphics.snap_to_bitmap
  base = format("#{OUT}/#{dir}/%04d", idx)
  File.binwrite(base + ".rgba", [bmp.width, bmp.height].pack("VV") + bmp.raw_data)
  bmp.dispose
end

$mg_fake_uptime = 100.0
class << System
  alias __mg_real_uptime uptime
  def uptime = ($mg_fake_uptime || __mg_real_uptime)
end

def step_frames(dir, c, n_ticks, cam_x, cam_y)
  n_ticks.times do
    $mg_fake_uptime += 1.0 / 60.0
    $game_player.transparent = true
    $game_player.through = true
    kill_signpost
    MGRadar.dispose
    tx, ty = MGCam.target(cam_x, cam_y)
    $game_map.display_x = tx.round
    $game_map.display_y = ty.round
    $scene.spriteset.update if $scene.respond_to?(:spriteset) && $scene.spriteset
    Graphics.brightness = 255
    Fiber.yield
    if (c[:t] % EVERY).zero?
      dump_snap(dir, c[:i])
      c[:i] += 1
    end
    c[:t] += 1
  end
end

def wait_move(dir, c, evs, cam_x, cam_y)
  evs = Array(evs)
  step_frames(dir, c, 2, cam_x, cam_y)
  step_frames(dir, c, 1, cam_x, cam_y) while evs.any? { |e| e.moving? || e.jumping? }
  evs.each { |e| e.instance_variable_set(:@pattern, 0) }
end

def go_map(map_id, px, py)
  $game_temp.player_new_map_id = map_id
  $game_temp.player_new_x = px
  $game_temp.player_new_y = py
  $game_temp.player_new_direction = 2
  $game_temp.player_transferring = true
  Fiber.yield
  6.times do
    $mg_fake_uptime += 1.0 / 60.0
    $game_player.transparent = true
    $game_player.through = true
    kill_signpost
    MGRadar.dispose
    Graphics.brightness = 255
    Fiber.yield
  end
end

CAP_FIBER = Fiber.new do
  (242..255).each { |sw| $game_switches[sw] = false }
  MGVignette.set(false) rescue nil
  MGAlert.reset rescue nil

  # 1. BOSQUE DE MEW (Mapa 129, 1968)
  go_map(129, 0, 0)
  $game_switches[247] = false
  $game_map.refresh
  mew = $game_map.events[1]; s1 = $game_map.events[2]; s2 = $game_map.events[3]
  MGScene.show(1, "Followers/MEW", 16, 7, 2)
  MGScene.show(2, "cientifico_bw", 10, 8, 6)
  MGScene.show(3, "cientifica_bw", 10, 10, 6)
  mew.instance_variable_set(:@step_anime, true)

  c = { t: 0, i: 0 }
  mew.jump(0, 0)
  wait_move("bosque", c, mew, 13.8, 9.0)
  s1.move_speed = 3; s2.move_speed = 3; mew.move_speed = 3
  [:move_down, :move_down, :move_left, :move_left].each_with_index do |mv, idx|
    (s1.move_right; s2.move_right) if idx < 2
    mew.send(mv)
    wait_move("bosque", c, idx < 2 ? [mew, s1, s2] : [mew], 13.8, 9.0)
  end
  MGScene.heart(1) rescue nil
  step_frames("bosque", c, 36, 13.8, 9.0)
  s2.move_right
  wait_move("bosque", c, s2, 13.8, 9.0)
  step_frames("bosque", c, 32, 13.8, 9.0)

  # 2. SALA DE INVESTIGACION — DITTO (Mapa 123, 1970-1972, sin papeles por el suelo)
  (242..255).each { |sw| $game_switches[sw] = false }
  go_map(123, 0, 0)
  $game_map.refresh
  MGTiles.swap(NO_PAPERS)
  [11, 60, 63, 66].each { |id| $game_map.events[id]&.instance_variable_set(:@character_name, "Followers/DITTO") }   # (en el recuerdo, los cuatro, Ditto sin transformar: el autor)
  MGScene.show(18, "cientifico_bw", 10, 22, 8)
  MGScene.show(35, "cientifica_bw", 17, 23, 8)
  sci1 = $game_map.events[18]; sci2 = $game_map.events[35]
  sci1.move_speed = 2.5; sci2.move_speed = 2.5

  c = { t: 0, i: 0 }
  step_frames("ditto", c, 20, 11.5, 21.3)
  total_pan = 240
  total_pan.times do |step|
    k = step.to_f / (total_pan - 1)
    e = k * k * (3 - (2 * k))
    cx = 11.5 + (8.3 * e)
    sci1.move_left  if step == 20 && !sci1.moving?
    sci1.turn_up    if step == 90 && !sci1.moving?
    sci2.move_right if [30, 90, 150].include?(step) && !sci2.moving?
    sci2.turn_up    if step == 215 && !sci2.moving?
    step_frames("ditto", c, 1, cx, 21.3)
  end
  wait_move("ditto", c, [sci1, sci2], 19.8, 21.3)
  sci1.turn_up; sci2.turn_up
  step_frames("ditto", c, 28, 19.8, 21.3)

  # 3. SALA DE CONTENCION — MEWTWO & LIQUID (Mapa 123, 2005, sin papeles y tanque entero)
  #    Empieza con Liquid ya frente a Mewtwo hablando con el un buen rato, y luego se da la vuelta y se marcha.
  (242..255).each { |sw| $game_switches[sw] = false }
  $game_switches[251] = true
  $game_map.refresh
  MGTiles.swap(NO_PAPERS)
  MGTiles.swap(M2_WHOLE)
  MGScene.hide(18); MGScene.hide(35)
  MGScene.show(19, "Followers/MEWTWO", 21, 12, 2)
  MGScene.show(18, "cientifica_bw", 18, 13, 6)
  MGScene.show(35, "liquid", 21, 14, 8)
  liq = $game_map.events[35]; sci = $game_map.events[18]
  liq.opacity = 255
  liq.move_speed = 3

  c = { t: 0, i: 0 }
  # Liquid permanece un buen rato (~2.2 s = 132 ticks) hablando frente a Mewtwo
  step_frames("mewtwo", c, 132, 16.0, 12.6)

  # Se gira y se marcha hacia la puerta blindada mientras la investigadora le sigue con la mirada
  liq.turn_left
  step_frames("mewtwo", c, 10, 16.0, 12.6)
  5.times do |step_i|
    sci.turn_down if step_i == 2
    sci.turn_left if step_i == 4
    liq.move_left
    wait_move("mewtwo", c, liq, 16.0, 12.6)
  end
  liq.move_down
  wait_move("mewtwo", c, liq, 16.0, 12.6)
  liq.move_down
  fade_ticks = 0
  while liq.moving?
    fade_ticks += 1
    liq.opacity = [255 - (fade_ticks * 12), 0].max
    step_frames("mewtwo", c, 1, 16.0, 12.6)
  end
  MGScene.hide(35); liq.opacity = 255
  step_frames("mewtwo", c, 20, 16.0, 12.6)

  File.write("mg_test.log", "OK\n")
  $scene = nil
end

class Scene_Map
  alias __mg_lore_cap_update update
  def update
    __mg_lore_cap_update
    CAP_FIBER.resume if CAP_FIBER.alive?
  end
end

if File.exist?(SaveData::FILE_PATH)
  Game.load(SaveData.read_from_file(SaveData::FILE_PATH))
else
  Game.start_new
end
(242..255).each { |sw| $game_switches[sw] = false }
$game_temp.player_new_map_id = 129
$game_temp.player_new_x = 0
$game_temp.player_new_y = 0
$game_temp.player_new_direction = 2
$game_temp.player_transferring = true
$scene = Scene_Map.new
$scene.main until $scene.nil?
