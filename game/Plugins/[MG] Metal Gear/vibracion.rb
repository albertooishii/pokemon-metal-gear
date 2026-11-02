#===============================================================================
# Pokemon Metal Gear: vibracion del mando (como el DualShock de MGS1). mkxp-z no la trae en Ruby, pero lleva SDL dentro y exporta sus
# funciones (en Linux y en Game.exe): se llaman con Fiddle (compilado en el motor, sin su parte en Ruby: su last_error=, aqui). Vibran
# todos los mandos conectados que puedan; sin mando, o si algo falla (otra plataforma), no hace nada.
#   MGRumble.pulse(ms, fuerza = 1.0)  -> una vibracion (fuerza de 0 a 1)
#   MGRumble.massage                  -> el masaje de Naomi (MGS1: "pon el mando sobre el brazo"), unos 3 s a pulsos; espera a que acabe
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
        pad: f.("SDL_GameControllerFromInstanceID", [i], p), rumble: f.("SDL_GameControllerRumble", [p, -Fiddle::TYPE_SHORT, -Fiddle::TYPE_SHORT, ui], i) }
    rescue Exception
      nil
    end
  end

  def pulse(ms, strength = 1.0)
    s = sdl or return
    v = (0xFFFF * strength.clamp(0, 1)).round
    s[:num].call.times do |k|
      pad = s[:pad].call(s[:id].call(k))
      s[:rumble].call(pad, v, v, ms) if pad && !pad.null?
    end
  rescue Exception
    nil
  end

  def massage
    6.times do
      pulse(320, 0.8)
      t0 = System.uptime
      (Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t0 < 0.5
    end
  end
end
