# Uso: ruby -e 'require_relative "tools/savelib"; s = load_save(f) ... File.binwrite(f, Marshal.dump(s))' (partidas de
# ~/.local/share/Pokemon Metal Gear/Game.rxdata; antes, una copia en work/backup_saves/)
# Carga una partida de Essentials sin el juego: clases sustituidas por "stubs" que guardan sus datos tal cual.
module StubBase
  def self.included(c)
    c.define_singleton_method(:_load) { |s| o = allocate; o.instance_variable_set(:@__raw, s); o }
  end
  def respond_to?(m, priv = false)
    return instance_variable_defined?(:@__raw) if m == :_dump
    return instance_variable_defined?(:@__mdata) if m == :marshal_dump
    super
  end
  def _dump(_lv) = @__raw
  def marshal_dump = @__mdata
  def marshal_load(d) = (@__mdata = d)
end
def stub_path(path)
  parent = Object
  path.split("::").each do |n|
    parent = parent.const_defined?(n, false) ? parent.const_get(n, false) : parent.const_set(n, Class.new { include StubBase })
  end
end
def load_save(f)
  data = File.binread(f)
  loop do
    begin
      return Marshal.load(data)
    rescue ArgumentError, NameError => e
      n = e.message[/undefined class\/module ([\w:]+)/, 1] or raise
      stub_path(n)
    end
  end
end
