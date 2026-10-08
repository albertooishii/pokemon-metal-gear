# Lista los textos _INTL de los plugins que aun no estan en Text_spanish_core/SCRIPT_TEXTS.txt.
# Uso: ruby tools/plugin_texts.rb > work/tr/PLUGINS.en
def key(s) = s.gsub(/^\s+|\s+$/, "").gsub(/\s{2,}/, " ")
lines = File.read("game/Text_spanish_core/SCRIPT_TEXTS.txt", encoding: "bom|utf-8").split(/\r?\n/)[4..]
have = {}; lines.each_slice(2) { |a, _| have[key(a)] = true if a }
found = []
Dir["game/Plugins/**/*.rb"].sort.each do |f|
  src = File.read(f, encoding: "UTF-8")
  src.scan(/_INTL\(\s*"((?:[^"\\]|\\.)*)"/) do |(s)|
    t = s.gsub('\\"', '"').gsub("\\n", "<<n>>").gsub("\\\\", "\\")
    found << t unless have[key(t)] || found.include?(t)
  end
end
puts found
