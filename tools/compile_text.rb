# Compila game/Text_spanish_core -> game/Data/messages_spanish_core.dat SIN abrir el juego,
# reutilizando el codigo de Essentials (Translator.compile_text_from_file). Uso: ruby tools/compile_text.rb
src = File.read("src/scripts/006_Intl_Messages.rb", encoding: "UTF-8")
module Graphics; def self.update; end; end
def _INTL(s, *a) = a.each_with_index.inject(s.dup) { |t, (v, i)| t.gsub("{#{i + 1}}", v.to_s) }
def hasConst?(m, n) = m.const_defined?(n) rescue false
def getConst(m, n) = m.const_get(n)
module Compiler
  def self.pbEachSection(f)
    name = nil; sec = []; have = false
    f.each_line.with_index do |line, i|
      line = line.dup.force_encoding(Encoding::UTF_8); line = line.sub("﻿", "") if i == 0
      next if line[/^\#/] || line[/^\s*$/]
      if line[/^\s*\[\s*(.+?)\s*\]\s*$/] then yield sec, name if have; sec = []; name = $~[1]; have = true
      else sec.push(line.strip) end
    end
    yield sec, name if have
  end
end
module MessageTypes; end
src.scan(/^\s+([A-Z_]+)\s+= (\d+)\s/) { |n, v| MessageTypes.const_set(n, v.to_i) unless MessageTypes.const_defined?(n) }
eval(src[src.index("module Translator")...src.index("class Translation")])
class Translation; end
eval("class Translation\n" + src[src.index("  def self.stringToKey")...src.index("  def initialize(filename = nil")] + "end")
all = []
Dir["game/Text_spanish_core/*.txt"].sort.each { |f| Translator.compile_text_from_file(f, all) }
tmp = "game/Data/messages_spanish_core.dat.tmp"
File.binwrite(tmp, Marshal.dump(all)); File.rename(tmp, "game/Data/messages_spanish_core.dat")   # escritura atomica
puts "messages_spanish_core.dat: #{all.compact.size} secciones"
