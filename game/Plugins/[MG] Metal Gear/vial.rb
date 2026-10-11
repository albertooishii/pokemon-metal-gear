#===============================================================================
# Pokemon Metal Gear: el Vial (jeringa de primeros auxilios, objeto clave).
#   Cada carga cura del todo al equipo. No se recarga al guardar: solo descansando en el catre de las carpas
#   medicas. Cada carpa nueva que se visita sube en uno las cargas maximas (max = carpas visitadas).
#   Icono: VIAL (llena) o VIAL_EMPTY (sin cargas); en la Mochila se ven las cargas (1/1).
#===============================================================================
module MGVial
  TENTS = [81]                                  # mapas de las carpas medicas (anadir aqui las nuevas)

  def self.tents = ($PokemonGlobal.mg_tents ||= [])
  def self.max = tents.length
  def self.charges = [$PokemonGlobal.mg_vial || 0, max].min
  def self.charges=(v)
    $PokemonGlobal.mg_vial = v.clamp(0, max)
  end
  def self.has? = $bag&.has?(:VIAL)
  def self.fill = (self.charges = max)
  def self.label = "#{charges}/#{max}"

  def self.visit(map_id)
    return if !TENTS.include?(map_id) || tents.include?(map_id)
    tents.push(map_id)
  end

  # Catre de la carpa: el equipo descansa (fundido a negro), se cura del todo y se rellena el Vial.
  # once: catres de fuera de las carpas (celdas...): se descansa una vez en cada uno (once: su numero en el mapa)
  def self.rest(once: nil)
    key = [$game_map.map_id, 0, "Catre#{once}"]
    return pbMessage(_INTL("Ya has descansado aquí. No hay tiempo para otra siesta.")) if once && $game_self_switches[key]
    text = once ? _INTL("Es un catre. ¿Quieres que tus Pokémon descansen?") : _INTL("Es un catre de campaña. ¿Quieres que tus Pokémon descansen?")
    return if !pbConfirmMessage(text)
    $game_self_switches[key] = true if once
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 12); pbWait(0.4)
    pbMEPlay("Pkmn healing")
    pbWait(2.0)
    $player.heal_party
    fill if has?
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12); pbWait(0.4)
    if has?
      pbMessage(_INTL("Tus Pokémon se han recuperado del todo\ny el Vial se ha rellenado ({1}).", label))
    else
      pbMessage(_INTL("Tus Pokémon se han recuperado del todo."))
    end
  end

  # El equipo se cura del todo con el sonido de usar un objeto curativo (el mismo del Vial)
  def self.heal_party
    $player.heal_party
    pbSEPlay("MGS item used")
    pbWait(0.6)
  end

  # Tras derrotar a un jefe (como en MGS1, donde Snake recupera la vida): el equipo se cura del todo. No gasta el Vial.
  def self.boss_heal
    heal_party
    pbMessage(_INTL("¡El equipo de {1} se ha recuperado por completo!", $player.name))
  end

  def self.use
    if charges <= 0
      pbMessage(_INTL("El Vial está vacío. Se rellena descansando en el catre de una carpa médica."))
      return false
    end
    if $player.party.none? { |p| !p.egg? && (p.hp < p.totalhp || p.status != :NONE || p.moves.any? { |m| m.pp < m.total_pp }) }
      pbMessage(_INTL("Tus Pokémon están en plena forma. No hace falta usar el Vial."))
      return false
    end
    self.charges = charges - 1
    $player.heal_party
    pbSEPlay("MGS item used")
    pbMessage(_INTL("Has usado el Vial. Tus Pokémon se han recuperado del todo.\nCargas: {1}.", label))
    true
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_vial, :mg_tents
end

EventHandlers.add(:on_enter_map, :mg_vial_tent, proc { |_old| MGVial.visit($game_map.map_id) })

ItemHandlers::UseFromBag.add(:VIAL, proc { |_item| next MGVial.use ? 1 : 0 })
ItemHandlers::UseInField.add(:VIAL, proc { |_item| next MGVial.use })   # desde el boton de objeto registrado

# Icono: jeringa vacia sin cargas
module GameData
  class Item
    class << self
      alias __mg_vial_icon_filename icon_filename unless method_defined?(:__mg_vial_icon_filename) || private_method_defined?(:__mg_vial_icon_filename)
      def icon_filename(item)
        if !item.nil? && self.try_get(item)&.id == :VIAL && $PokemonGlobal && MGVial.charges <= 0
          return "Graphics/Items/VIAL_EMPTY"
        end
        __mg_vial_icon_filename(item)
      end
    end
  end
end

# Mochila: cargas del Vial a la derecha de su nombre
class Window_PokemonBag
  alias __mg_vial_drawItem drawItem unless method_defined?(:__mg_vial_drawItem) || private_method_defined?(:__mg_vial_drawItem)
  def drawItem(index, count, rect)
    __mg_vial_drawItem(index, count, rect)
    return if index == self.itemCount - 1
    thispocket = @bag.pockets[@pocket]
    item = (@filterlist) ? thispocket[@filterlist[@pocket][index]][0] : thispocket[index][0]
    return if item != :VIAL
    r = Rect.new(rect.x + 16, rect.y + 16, rect.width - 16, rect.height)
    txt = MGVial.label
    x = r.x + r.width - 72 - self.contents.text_size(txt).width - 8
    pbDrawTextPositions(self.contents, [[txt, x, r.y + 2, :left, self.baseColor, self.shadowColor]])
  end
end
