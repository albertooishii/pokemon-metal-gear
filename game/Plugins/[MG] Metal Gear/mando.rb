#===============================================================================
# Pokemon Metal Gear: el mando. Su vibracion (como el DualShock de MGS1) y, en los de Nintendo, los botones por su letra (MGPad). mkxp-z no la trae en Ruby, pero lleva SDL dentro y exporta sus
# funciones (en Linux y en Game.exe): se llaman con Fiddle (compilado en el motor, sin su parte en Ruby: su last_error=, aqui). Vibran
# todos los mandos conectados que puedan; sin mando, o si algo falla (otra plataforma), no hace nada.
#   MGRumble.on?                      -> la Vibracion de las Opciones esta en Si (en No, el mando no vibra y Naomi y Mantis no lo mencionan)
#   MGRumble.available?               -> hay un mando conectado que vibra (lo que se dice de el, solo entonces: Naomi, Mantis)
#   MGRumble.pulse(ms, fuerza = 1.0)  -> una vibracion (fuerza de 0 a 1, de MAX); MGRumble.stop, la para
#   MGRumble.massage                  -> el masaje de Naomi (MGS1: "pon el mando sobre el brazo"), unos 3 s a pulsos; espera a que acabe
#   MGRumble.shake(segundos)          -> sacudidas sin parar (Mantis moviendo el mando con la mente); espera a que acabe
# Vibra (como en MGS1): las explosiones (MGMoveAnim :EXPLOSION, el fogonazo de la aturdidora), los golpes que recibe el equipo fuera del
# combate (pbMGHurtParty: Wolf, Ninja, Mantis, Ocelot, el tanque, las minas), los golpes de Snake al Ninja y a Mantis, la culata de la
# emboscada, las descargas de la tortura, Mantis moviendo el mando y el masaje de Naomi
#===============================================================================
module MGRumble
  MAX = 0.45                                                           # (la fuerza mas alta: al maximo del mando, la culata se pasaba)
  module_function

  def sdl
    return @sdl if defined?(@sdl)
    @sdl = begin
      require "fiddle"
      Fiddle.singleton_class.send(:define_method, :last_error=) { |_| } if !Fiddle.respond_to?(:last_error=)
      h = [-> { Fiddle::Handle::DEFAULT }, -> { Fiddle::Handle.new("Game.exe") }].each do |f|
        x = (f.call rescue nil)
        break x if x && (x["SDL_GameControllerRumble"] rescue nil)
      end
      f = ->(n, args, ret) { Fiddle::Function.new(h[n], args, ret) }
      i, ui, p = Fiddle::TYPE_INT, -Fiddle::TYPE_INT, Fiddle::TYPE_VOIDP
      { num: f.("SDL_NumJoysticks", [], i), id: f.("SDL_JoystickGetDeviceInstanceID", [i], i),
        pad: f.("SDL_GameControllerFromInstanceID", [i], p), has: f.("SDL_GameControllerHasRumble", [p], i),
        rumble: f.("SDL_GameControllerRumble", [p, -Fiddle::TYPE_SHORT, -Fiddle::TYPE_SHORT, ui], i),
        type: f.("SDL_GameControllerGetType", [p], i), name: f.("SDL_GameControllerName", [p], p), map: f.("SDL_GameControllerMapping", [p], p),
        add_map: f.("SDL_GameControllerAddMapping", [p], i), free: f.("SDL_free", [p], Fiddle::TYPE_VOID) }
    rescue Exception
      nil
    end
  end

  def pads
    s = sdl or return []
    s[:num].call.times.map { |k| s[:pad].call(s[:id].call(k)) }.reject { |pad| !pad || pad.null? }
  rescue Exception
    []
  end

  def on? = !$PokemonSystem || $PokemonSystem.mg_rumble == 0
  def available? = on? && pads.any? { |pad| (sdl[:has].call(pad) != 0 rescue false) }

  def pulse(ms, strength = 1.0)
    return if !on? && strength > 0                                     # (parar, siempre)
    v = (0xFFFF * MAX * strength.clamp(0, 1)).round
    pads.each { |pad| sdl[:rumble].call(pad, v, v, ms) }
  rescue Exception
    nil
  end

  def stop = pulse(0, 0)

  def wait(secs)
    t0 = System.uptime
    (Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t0 < secs
  end

  def massage = 6.times { pulse(320, 0.8); wait(0.5) }

  def shake(secs)
    t0 = System.uptime
    while System.uptime - t0 < secs
      pulse(260, rand(0.7..1.0)); wait(rand(0.12..0.3))
    end
    stop
  end
end

class PokemonSystem
  attr_writer :mg_rumble
  def mg_rumble = @mg_rumble || 0                                      # (0: Si, 1: No)
end

MenuHandlers.add(:options_menu, :mg_rumble, {
  "name"        => _INTL("Vibración"),
  "order"       => 94,
  "type"        => EnumOption,
  "parameters"  => [_INTL("Sí"), _INTL("No")],
  "description" => _INTL("Elige si vibra el mando."),
  "get_proc"    => proc { next $PokemonSystem.mg_rumble },
  "set_proc"    => proc { |value, _scene|
    next if $PokemonSystem.mg_rumble == value
    $PokemonSystem.mg_rumble = value
    MGRumble.pulse(200) if value == 0                                  # (al encenderla, un toque para notarla)
  }
})

#===============================================================================
# Los mandos de Nintendo (Switch Pro, Joy-Con juntos) por su letra: en Linux, con su controlador del kernel (hid_nintendo), SDL los toma
# por la posicion, como uno de Xbox (el de abajo, su B, hacia de A; el de la izquierda, su Y, de X). Al conectarlos, se les cambia la
# asignacion (SDL_GameControllerAddMapping, que vale tambien para el ya abierto): A por B y X por Y. Los que SDL lee el mismo (HIDAPI: en
# Windows, por ejemplo; su identificador lleva una "h"), ya van por la letra: esos no. Se mira cada segundo (por si se conecta luego).
#===============================================================================
module MGPad
  NINTENDO = [5, 13]                                                   # (SDL: Switch Pro y la pareja de Joy-Con)
  MARK = " (por letra)"                                                # (en su nombre: ya cambiado)
  module_function

  def check
    return if @next && System.uptime < @next
    @next = System.uptime + 1.0
    s = MGRumble.sdl or return
    MGRumble.pads.each do |pad|
      next if !NINTENDO.include?(s[:type].call(pad)) || s[:name].call(pad).to_s.end_with?(MARK)
      m = s[:map].call(pad); next if m.null?
      text = m.to_s; s[:free].call(m)
      guid, name, *binds = text.split(",")
      next if guid[28, 2] == "68"                                      # (HIDAPI: ya por la letra)
      swap = { "a" => "b", "b" => "a", "x" => "y", "y" => "x" }
      binds = binds.map { |b| k, v = b.split(":", 2); swap[k] ? "#{swap[k]}:#{v}" : b }
      s[:add_map].call([guid, name + MARK, *binds].join(",") + ",")   # (acaba en coma, como las de SDL)
    end
  rescue Exception
    nil
  end
end

module Input
  class << self
    alias __mg_pad_update update unless method_defined?(:__mg_pad_update) || private_method_defined?(:__mg_pad_update)
    def update(*args)
      MGPad.check
      __mg_pad_update(*args)
    end
  end
end
