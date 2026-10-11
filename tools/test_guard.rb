module System; def self.uptime = Process.clock_gettime(Process::CLOCK_MONOTONIC); end
module MGLevel; def self.map? = false; def self.same?(*) = true; end
src = File.read("game/Plugins/[MG] Metal Gear/sigilo.rb")
eval(src[src.index("module MGGuard")...src.index("module MGAlert")])
def MGGuard.player_hidden? = false
GRID = [
  "..........",
  "..####....",
  "..####....",
  "..........",
  "..........",
]
Map = Struct.new(:g) do
  def width = g[0].size
  def height = g.size
  def passable?(x, y, _d, _s = nil) = y.between?(0, g.size - 1) && x.between?(0, g[0].size - 1) && g[y][x] == "."
end
$game_player = Struct.new(:x, :y).new(0, 0)
Ev = Struct.new(:x, :y, :direction, :map) do
  def passable?(x, y, d)
    ox, oy = MGGuard::DIRS[d]; nx, ny = x + ox, y + oy
    map.passable?(nx, ny, 0) && !($game_player.x == nx && $game_player.y == ny)
  end
end
m = Map.new(GRID)
g = Ev.new(0, 3, 6, m)                               # mirando a la derecha en la fila 3
$game_player.x, $game_player.y = 5, 3; raise "debe verle al frente" unless MGGuard.sees?(g, 6, false)
$game_player.x, $game_player.y = 5, 0; raise "no debe verle en patrulla fuera de su linea" if MGGuard.sees?(g, 6, false)
g2 = Ev.new(3, 0, 2, m)                              # encima del bloque, mirando abajo
$game_player.x, $game_player.y = 3, 3; raise "el bloque debe tapar" if MGGuard.sees?(g2, 6, false)
raise "en alerta tampoco a traves del bloque" if MGGuard.sees?(g2, 6, true)
$game_player.x, $game_player.y = 1, 0; raise "en alerta ve de cerca" unless MGGuard.sees?(g2, 6, true)
# BFS rodea el bloque: de (1,1)... guardia en (1,1) hacia jugador en (7,1)
g3 = Ev.new(1, 1, 6, m); $game_player.x, $game_player.y = 7, 1
d = MGGuard.step_toward(g3, 7, 1); raise "primer paso debe rodear (arriba o abajo), fue #{d}" unless [2, 8].include?(d)
# pegado al jugador: el paso es hacia el jugador (para disparar el contacto)
g4 = Ev.new(6, 1, 6, m); raise "debe ir hacia el jugador" unless MGGuard.step_toward(g4, 7, 1) == 6
# sin camino (encerrado): nil; con closest, hacia la casilla alcanzable mas cercana
g5 = Ev.new(9, 4, 6, Map.new(["..#.......", "..#.......", "..#.......", "..#.......", "..#......."]))
raise "sin camino debe ser nil" unless MGGuard.step_toward(g5, 0, 4).nil?
raise "debe acercarse a la pared" unless MGGuard.step_toward(g5, 0, 4, closest: true) == 4
puts "ok: vision y persecucion"
