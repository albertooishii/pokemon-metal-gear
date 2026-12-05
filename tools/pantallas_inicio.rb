# Las pantallas de antes del titulo, con partida guardada (el autor): texto blanco centrado sobre negro, con la letra del juego, como las
# de cortesia de Essentials que sustituyen (intro.rb las muestra con la musica de la intro). Se dibujan con el propio motor:
#   cd game && MG_TEST=../tools/pantallas_inicio.rb ./mkxp-z.x86_64   -> Graphics/Titles/aviso1.png y aviso2.png
SCREENS = {
  "aviso1" => [["Basado en", :small], ["Pokémon", :big], ["Game Freak · Creatures · Nintendo", :small], ["", :gap], ["", :gap], ["", :gap],
               ["Metal Gear Solid", :big], ["de Hideo Kojima · Konami", :small]],
  "aviso2" => [["Un juego hecho por fans, para fans.", :big], ["Gratuito y sin ánimo de lucro.", :big], ["", :gap],
               ["No está afiliado ni respaldado por Nintendo,", :small], ["The Pokémon Company, Game Freak, Creatures", :small],
               ["ni Konami. Pokémon y Metal Gear son marcas", :small], ["de sus respectivos propietarios.", :small], ["", :gap],
               ["Si te gusta, apoya los juegos originales.", :small]]
}
begin
  SCREENS.each do |name, lines|
    b = Bitmap.new(Graphics.width, Graphics.height); b.fill_rect(0, 0, b.width, b.height, Color.new(0, 0, 0))
    pbSetSystemFont(b)
    h = lines.sum { |_, k| k == :gap ? 10 : (k == :big ? 34 : 26) }
    y = (b.height - h) / 2
    lines.each do |t, k|
      next y += 10 if k == :gap
      b.font.size = k == :big ? 30 : 22
      b.font.color = k == :big ? Color.new(240, 240, 240) : Color.new(190, 190, 190)
      b.draw_text(0, y, b.width, k == :big ? 34 : 26, t, 1)
      y += k == :big ? 34 : 26
    end
    b.to_file("Graphics/Titles/#{name}.png")
  end
ensure
  exit!
end
