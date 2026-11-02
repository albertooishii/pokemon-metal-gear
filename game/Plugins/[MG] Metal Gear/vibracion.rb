#===============================================================================
# Pokemon Metal Gear: vibracion del mando (como el DualShock de MGS1). mkxp-z no la trae en Ruby, pero lleva SDL dentro y exporta sus
# funciones (en Linux y en Game.exe): se llaman con Fiddle (compilado en el motor, sin su parte en Ruby: su last_error=, aqui). Vibran
# todos los mandos conectados que puedan; sin mando, o si algo falla (otra plataforma), no hace nada.
#   MGRumble.available?               -> hay un mando conectado que vibra (lo que se dice de el, solo entonces: Naomi, Mantis)
#   MGRumble.pulse(ms, fuerza = 1.0)  -> una vibracion (fuerza de 0 a 1); MGRumble.stop, la para
#   MGRumble.massage                  -> el masaje de Naomi (MGS1: "pon el mando sobre el brazo"), unos 3 s a pulsos; espera a que acabe
#   MGRumble.shake(segundos)          -> sacudidas sin parar (Mantis moviendo el mando con la mente); espera a que acabe
# Vibra (como en MGS1): las explosiones (MGMoveAnim :EXPLOSION, el fogonazo de la aturdidora), los golpes que recibe el equipo fuera del
# combate (pbMGHurtParty: Wolf, Ninja, Mantis, Ocelot, el tanque, las minas), los golpes de Snake al Ninja y a Mantis, la culata de la
# emboscada, las descargas de la tortura, Mantis moviendo el mando y el masaje de Naomi
#===============================================================================
module MGRumble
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
        rumble: f.("SDL_GameControllerRumble", [p, -Fiddle::TYPE_SHORT, -Fiddle::TYPE_SHORT, ui], i) }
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

  def available? = pads.any? { |pad| (sdl[:has].call(pad) != 0 rescue false) }

  def pulse(ms, strength = 1.0)
    v = (0xFFFF * strength.clamp(0, 1)).round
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
