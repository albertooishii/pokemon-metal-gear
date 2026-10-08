#!/usr/bin/env ruby
# Uso: ruby tools/scripts.rb extract | pack
# extract: game/Data/Scripts.rxdata -> src/scripts/NNN_nombre.rb (+ _ids.json)
# pack:    src/scripts/*.rb -> game/Data/Scripts.rxdata
require "zlib"; require "json"; require "fileutils"
ROOT = File.expand_path("..", __dir__)
RXD  = "#{ROOT}/game/Data/Scripts.rxdata"
DIR  = "#{ROOT}/src/scripts"
IDS  = "#{DIR}/_ids.json"

def slug(n) = n.to_s.gsub(/[^\w\-.]+/, "_").gsub(/^_+|_+$/, "")[0, 60]

case ARGV[0]
when "extract"
  FileUtils.mkdir_p(DIR)
  Dir["#{DIR}/*.rb"].each { |f| File.delete(f) }
  list = Marshal.load(File.binread(RXD))
  ids = {}
  list.each_with_index do |(id, name, code), i|
    f = format("%03d_%s.rb", i, slug(name))
    ids[f] = [id, name]
    File.binwrite("#{DIR}/#{f}", Zlib::Inflate.inflate(code))
  end
  File.write(IDS, JSON.pretty_generate(ids))
  puts "#{list.size} scripts -> #{DIR}"
when "pack"
  ids = JSON.parse(File.read(IDS))
  list = Dir["#{DIR}/*.rb"].sort.map do |f|
    id, name = ids[File.basename(f)] || [rand(1_000_000), File.basename(f, ".rb")]
    [id, name, Zlib::Deflate.deflate(File.binread(f))]
  end
  File.binwrite(RXD, Marshal.dump(list))
  puts "#{list.size} scripts -> #{RXD}"
else
  abort "uso: ruby tools/scripts.rb extract|pack"
end
