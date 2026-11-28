# Las laderas altas de la isla Akun (posjuego, isla de Mewtwo, piso 4 de 5: docs/isla_mewtwo.md), mapa 140, tileset 83, hechas con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/laderas_blocks.py; boceto work/planos/laderas_plano.py). Musica, salvajes (hielo y montana) y
# fondo de combate (el del campo nevado), del autor; su ficha y sus salvajes, en tools/pbs.rb. Por la boca del risco de abajo a la izquierda, a
# los tuneles de lava (tools/tuneles.rb). El lago helado, con su puzle: su objeto, en el hielo (lake_item).
# Por hacer (docs/isla_mewtwo.md): la salida de arriba a la cima (piso 5: north), la gruta de hielo (el pasadizo, grotto), los soldados de la
# unidad del Presidente (soldiers) y su jefe (boss).
# Uso: ruby tools/laderas.rb
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

LADERAS = 140
LADERAS_PTS = JSON.parse(File.read("work/blocks/laderas_points.json"))

def laderas_events
  ev = {}
  ev[1] = item_ball(1, *LADERAS_PTS["items"][0], ":NEVERMELTICE")          # (junto a la hierba nevada de arriba a la izquierda)
  ev[2] = item_ball(2, *LADERAS_PTS["lake_item"], ":ICESTONE")              # (en medio del lago helado: su puzle)
  north = JSON.parse(File.read("work/blocks/tuneles_points.json"))["north"]
  LADERAS_PTS["tunnel"].each_with_index do |(x, y), i|                     # (la boca del risco: baja a los tuneles, delante de su boca de luz)
    ev[3 + i] = event(3 + i, "A los tuneles", x, y, [page(trigger: 1, list: cmds { transfer 139, north[i][0], north[i][1] + 1, 2 })])
  end
  ev
end

build_blocks_map(json: "work/blocks/laderas_blocks.json", tileset_id: 83, map_id: LADERAS, name: "Akun Island Slopes", bgm: "Islands",
                 events: laderas_events)
