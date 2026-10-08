#===============================================================================
# Pokémon Metal Gear: efectos del mundo
#===============================================================================
PUDDLE_ANIMATION_ID = 11

# Chapoteo (animación + sonido) al pisar agua poco profunda (terrain tag Puddle)
EventHandlers.add(:on_step_taken, :puddle_splash,
  proc { |event|
    next if !$scene.is_a?(Scene_Map)
    event.each_occupied_tile do |x, y|
      next if $map_factory.getTerrainTagFromCoords(event.map.map_id, x, y, true).id != :Puddle
      $scene.spriteset(event.map_id)&.addUserAnimation(PUDDLE_ANIMATION_ID, x, y, true, 0)
      pbSEPlay("Puddle step", (event == $game_player) ? 80 : 50)
    end
  }
)

#===============================================================================
# Artículo en español: "un {objeto}" -> "una" cuando el objeto es femenino (una Ración, una Poké Ball...)
#===============================================================================
module MGArticles
  FEM_WORDS = %w[Moto MT MO Ball]                 # femeninos que no acaban como tal
  MASC_WORDS = %w[Agua Mapa Día Tema Sistema]     # acaban en -a pero llevan "un"
  def self.feminine?(name)
    words = name.split(" ")
    return true if words.any? { |w| FEM_WORDS.include?(w) || w.start_with?("MT", "MO") && w[2..].to_s[/^\d*$/] }
    first = words.first.to_s
    return false if MASC_WORDS.include?(first)
    first[/(a|ión|dad|tud|umbre)$/i] ? true : false
  end
  def self.regex
    @regex ||= begin
      names = []
      GameData::Item.each { |i| names.push(i.name) if feminine?(i.name) }
      names.empty? ? nil : /\b([Uu])n ((?:\\c\[\d+\])?)(?=(?:#{names.uniq.sort_by { |n| -n.length }.map { |n| Regexp.escape(n) }.join("|")})\b)/
    end
  end
  def self.fix(str)
    return str if !str.is_a?(String) || !str.include?("n ") || !(r = regex)
    str.gsub(r) { "#{$1}na #{$2}" }
  rescue
    str
  end
end

alias __mg_intl _INTL unless defined?(__mg_intl)
def _INTL(*arg)
  MGArticles.fix(__mg_intl(*arg))
end
