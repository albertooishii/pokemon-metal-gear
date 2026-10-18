# (MG_TEST, desde tools/aura_oscura.py --install) Common:Shadow = una copia de Move:HAZE con los graficos de la niebla morada.
begin
  anims = Marshal.load(File.binread("Data/PkmnAnimations.rxdata"))
  ids = (0...anims.length).to_a                                         # (PBAnimations: se recorre por indices)
  haze = anims[ids.find { |k| anims[k]&.name == "Move:HAZE" }]
  i = ids.find { |k| anims[k]&.name == "Common:Shadow" }
  an = Marshal.load(Marshal.dump(haze)); an.name = "Common:Shadow"; an.graphic = "MG Shadow mist"
  an.timing.each { |t| t.name = "MG Shadow mist FG.png" if t.name == "PRAS- Haze FG.png" }
  anims[i] = an
  File.binwrite("Data/PkmnAnimations.rxdata", Marshal.dump(anims))
  File.write("mg_test.log", "Common:Shadow (#{i}) = niebla morada")
rescue Exception => e
  File.write("mg_test.log", "#{e.class}: #{e.message}")
end
exit!
