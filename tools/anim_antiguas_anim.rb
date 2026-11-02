# (MG_TEST, desde tools/anim_antiguas.py) Move:<MOVIMIENTO> = la de antes de BES (Essentials de serie), en su mismo sitio
begin
  anims = Marshal.load(File.binread("Data/PkmnAnimations.rxdata"))
  old = Marshal.load(File.binread("../work/backup_data/PkmnAnimations_original.rxdata"))
  find = ->(set, name) { (0...set.length).find { |k| set[k]&.name == name } }
  log = ENV["MG_ANIMS"].split(",").map do |m|
    i = find.(anims, "Move:#{m}")
    anims[i] = an = old[find.(old, "Move:#{m}")]
    "Move:#{m} (#{i}) = la de antes (#{an.graphic}, #{an.length} fotogramas)"
  end
  File.binwrite("Data/PkmnAnimations.rxdata", Marshal.dump(anims))
  File.write("mg_test.log", log.join("\n"))
rescue Exception => e
  File.write("mg_test.log", "#{e.class}: #{e.message}")
end
exit!
