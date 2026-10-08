# Carga/guarda .rxdata de RPG Maker XP en Ruby plano (clases RPG::* creadas al vuelo).
module RPG; end
class Table
  def self._load(s) = new.tap { |t| t.raw = s }
  def _dump(_l = 0) = @raw
  attr_accessor :raw
end
class Color; def self._load(s) = new.tap { |t| t.raw = s }; def _dump(_l = 0) = @raw; attr_accessor :raw; end
class Tone;  def self._load(s) = new.tap { |t| t.raw = s }; def _dump(_l = 0) = @raw; attr_accessor :raw; end
def rx_load(path)
  Marshal.load(File.binread(path))
rescue ArgumentError => e
  raise unless e.message =~ /undefined class\/module ([\w:]+)/
  $1.split("::").inject(Object) { |m, n| m.const_defined?(n, false) ? m.const_get(n) : m.const_set(n, Class.new) }
  retry
end
def rx_save(path, obj) = File.binwrite(path, Marshal.dump(obj))
