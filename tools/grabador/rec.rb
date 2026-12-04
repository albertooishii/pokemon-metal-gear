# Grabador de tomas (MG_TEST). Lo carga tools/grabador/grabar.sh delante de cada toma (tools/grabador/tomas/<toma>.rb).
# Mientras graba, cada 2 Graphics.update (30 fps) añade la pantalla en RGBA (512x384) a work/capturas/tomas/<nombre>.raw.
# El reloj del juego (System.uptime y Graphics.delta) avanza 1/60 por fotograma aunque guardar vaya más lento:
# las animaciones salen a su velocidad. A vídeo:
#   ffmpeg -f rawvideo -pix_fmt rgba -s 512x384 -r 30 -i work/capturas/tomas/<nombre>.raw -c:v libx264 -crf 12 -pix_fmt yuv420p <nombre>.mp4
# En la toma: rec_new_game o rec_load (la partida guardada, sin guardar nunca), go(mapa, x, y, dir), rec_start("nombre"),
# frames(n) (n fotogramas de juego, 60 por segundo), rec_auto(n) (pulsa [el A] cada n fotogramas: pasa los textos;
# nil lo quita), rec_stop.
OUT = "../work/capturas/tomas"
Dir.mkdir(OUT) unless Dir.exist?(OUT)
File.write("mg_test.log", "")
def lg(x) = File.open("mg_test.log", "a") { |f| f.puts x }

$mg_fake_uptime = 100.0
$rec = { file: nil, n: 0, auto: nil, t: 0 }
class << System
  alias __rec_uptime uptime
  def uptime = $mg_fake_uptime
end
module Graphics
  class << self
    alias __rec_update update
    def delta = 1.0 / 60
    def update
      __rec_update
      $mg_fake_uptime += 1.0 / 60
      $rec[:t] += 1
      return if !$rec[:file] || $rec[:t].odd?
      bmp = snap_to_bitmap
      $rec[:file].write(bmp.raw_data)
      bmp.dispose
      $rec[:n] += 1
      rec_stop if $rec[:n] >= $rec[:max]
    end
  end
end
module Input
  class << self
    alias __rec_trigger trigger?
    def trigger?(b)
      return true if $rec[:auto] && b == Input::USE && ($rec[:t] % $rec[:auto]).zero?
      __rec_trigger(b)
    end
  end
end

def rec_auto(n) = ($rec[:auto] = n)
def rec_start(name, max_s = 60)   # se corta sola a los max_s segundos (un texto que espera [el A] no la deja crecer sin fin)
  $rec[:file] = File.open("#{OUT}/#{name}.raw", "wb")
  $rec[:n] = 0
  $rec[:max] = max_s * 30
  $rec[:name] = name
end
def rec_stop
  return unless $rec[:file]
  $rec[:file].close
  $rec[:file] = nil
  lg "#{$rec[:name]}: #{$rec[:n]} fotogramas (#{($rec[:n] / 30.0).round(1)} s)"
end
def frames(n) = n.times { Graphics.update; Input.update; $scene.update }
def go(m, x, y, d = 2)
  $game_temp.player_new_map_id = m
  $game_temp.player_new_x = x
  $game_temp.player_new_y = y
  $game_temp.player_new_direction = d
  $game_temp.player_transferring = true
  frames(30)
end
def rec_new_game = (Game.start_new; $scene.createSpritesets rescue nil)
def rec_load = (Game.load(SaveData.read_from_file(SaveData::FILE_PATH)); $scene = Scene_Map.new; $scene.createSpritesets rescue nil)
