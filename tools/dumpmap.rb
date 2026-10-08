require_relative "rxdata"
id = ARGV[0].to_i
m = rx_load(format("game/Data/Map%03d.rxdata", id))
puts "map #{id} #{m.instance_variable_get(:@width)}x#{m.instance_variable_get(:@height)}"
(m.instance_variable_get(:@events) || {}).sort.each do |eid, ev|
  puts "--- event #{eid} #{ev.instance_variable_get(:@name).inspect} @#{ev.instance_variable_get(:@x)},#{ev.instance_variable_get(:@y)}"
  ev.instance_variable_get(:@pages).each_with_index do |pg, pi|
    puts "  page #{pi}"
    pg.instance_variable_get(:@list).each do |c|
      puts "    #{'  ' * c.instance_variable_get(:@indent)}#{c.instance_variable_get(:@code)} #{c.instance_variable_get(:@parameters).inspect[0, 220]}"
    end
  end
end
