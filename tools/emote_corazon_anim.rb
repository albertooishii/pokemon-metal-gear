# (MG_TEST, desde tools/emote_corazon.py) El "Heart bubble" de Pokemon Anil, en nuestras animaciones de mapa con el numero MGScene::HEART_ANIMATION_ID
begin
  anil = Marshal.load(File.binread("../referencias/anil/Pokemon Anil v4.14/Data/Animations.rxdata"))
  ours = Marshal.load(File.binread("Data/Animations.rxdata"))
  heart = anil.find { |a| a&.name == "Heart bubble" }
  id = MGScene::HEART_ANIMATION_ID
  ours[id] = heart.tap { |a| a.id = id }
  File.binwrite("Data/Animations.rxdata", Marshal.dump(ours))
  File.write("mg_test.log", "Heart bubble (#{heart.animation_name}, #{heart.frame_max} fotogramas) -> animacion #{id}")
rescue Exception => e
  File.write("mg_test.log", "#{e.class}: #{e.message}")
end
exit!
