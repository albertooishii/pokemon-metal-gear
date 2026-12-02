#===============================================================================
# Pokemon Metal Gear: version de los soldados Genoma segun la zona. En los interiores (Hangar de tanques, sus
# almacenes, sus sotanos, las oficinas del almacen y la Torre A) van de interior: pasamontanas negro y uniforme verde oliva; en el almacen de cabezas nucleares,
# con mascara de gas. Se cambia solo el dibujo (mapa: de pie,
# caido...; combate) si existe el archivo con el sufijo; los nombres logicos ("genome_down"...) siguen igual.
#===============================================================================
module MGGenome
  VARIANTS = { 78 => "interior", 86 => "interior", 87 => "interior", 88 => "interior", 89 => "interior", 92 => "gas", 94 => "interior", 115 => "gas", 100 => "interior", 101 => "interior", 102 => "interior", 124 => "interior",
               125 => "pesado", 126 => "pesado", 127 => "pesado", 128 => "pesado" }
  # (115: el alto horno, como en el almacen de cabezas nucleares: el autor; 78: Hangar con sus almacenes; 86-87: sotano B1 y su conducto; 88-89: la Armeria B2 y su zona sur; 92: almacen de cabezas nucleares, la
  #  unidad NBC; 94: su B1, las oficinas; 100: el ala de la sala de tortura; 101-102: la planta baja y los pisos de la Torre A; 124: el Pasaje subterraneo (el autor); 125-128: la base de REX, los pesados)
  module_function

  def variant = VARIANTS[$game_map&.map_id]
  # combate con otro modelo que el de la zona (p. ej. los pesados que entran en el bloque de celdas): MGGenome.battle = "pesado"
  def battle=(v)
    @battle = v
    @camo = false if v.nil?
  end
  # con camuflaje optico (la emboscada del ascensor de la Torre B): en combate, casi transparentes y temblando (se quita con battle = nil)
  def camo=(v); @camo = v; end
  def camo? = @camo
  def battle_variant = @battle || variant
  def file_for(name, folder, suffix)
    @cache ||= {}
    @cache[[name, folder, suffix]] ||= (pbResolveBitmap("Graphics/#{folder}/#{name}#{suffix}") ? "#{name}#{suffix}" : name)
  end
end

class Game_Event
  alias __mg_variant_character_name character_name unless method_defined?(:__mg_variant_character_name) || private_method_defined?(:__mg_variant_character_name)
  def character_name
    n = __mg_variant_character_name
    v = MGGenome.variant
    return n if !v || n.nil? || n.empty? || !n.downcase.include?("genome")
    MGGenome.file_for(n, "Characters", "_#{v}")
  end
end

module GameData
  class TrainerType
    class << self
      alias __mg_variant_front_sprite front_sprite_filename unless method_defined?(:__mg_variant_front_sprite) || private_method_defined?(:__mg_variant_front_sprite)
      def front_sprite_filename(tr_type)
        v = MGGenome.battle_variant
        if v && tr_type.to_s == "GENOMESOLDIER"
          alt = "Graphics/Trainers/#{tr_type}_#{v.upcase}"
          return alt if pbResolveBitmap(alt)
        end
        __mg_variant_front_sprite(tr_type)
      end
    end
  end
end

class Battle::Scene
  alias __mg_camo_graphics_update pbGraphicsUpdate unless method_defined?(:__mg_camo_graphics_update) || private_method_defined?(:__mg_camo_graphics_update)
  def pbGraphicsUpdate                                                          # (antes de pintar: las animaciones de entrada les ponen opacidad entera)
    if MGGenome.camo?
      o = 75 + (Math.sin(System.uptime * 11) * 25).round
      @sprites.each { |k, s| s.opacity = o if k.start_with?("trainer_") && s && !s.disposed? }
    end
    __mg_camo_graphics_update
  end
end
