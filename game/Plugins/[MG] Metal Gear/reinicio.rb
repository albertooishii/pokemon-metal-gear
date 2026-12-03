#===============================================================================
# Pokemon Metal Gear: reinicio con F12. mkxp-z libera todos los sprites y vuelve a leer los plugins, pero los modulos MG*
# (la intro, el radar, el codec...) conservan sus variables, con sprites ya liberados ("disposed sprite"). Al reiniciar se
# vacian, como en un arranque limpio; sus valores iniciales los vuelven a poner los propios modulos al releer los plugins.
#===============================================================================
# (en la version web de mkxp-z no hay __reset__ ni F12: alli no hace falta)
if Graphics.respond_to?(:__reset__)
class << Graphics
  alias __mg_reset __reset__ unless method_defined?(:__mg_reset)
  def __reset__(*args)
    ret = __mg_reset(*args)
    Object.constants.grep(/\AMG/).each do |name|
      mod = Object.const_get(name) rescue next
      next if !mod.is_a?(Module)
      mod.instance_variables.each { |v| mod.remove_instance_variable(v) }
    end
    ret
  end
end
end
