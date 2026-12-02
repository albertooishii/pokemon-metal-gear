#===============================================================================
# Pokemon Metal Gear: placas de identificacion y la tienda de Johnny Sasaki (como el buhonero de Resident Evil 4).
#   - Cada guardia estrangulado o vencido deja su placa (una por guardia: MGTags.take, accion.rb y el combate del guardia), y las VR
#     Missions dan placas por piso (MGTags.earn, vr.rb).
#   - Johnny las cambia por objetos que no se reparten por el mapa (docs/objetos.md): evolutivos que no son piedras,
#     equipables buenos, mejoras y las MT que no caben en el mapa (como mucho 1 o 2 por mapa; una de cada, como en las tiendas
#     de Pokemon). Su surtido crece con la historia (STOCK: [interruptor o nil, {objeto => placas}]).
#===============================================================================
module MGTags
  STOCK = [
    [nil, { HPUP: 2, PROTEIN: 2, IRON: 2, CALCIUM: 2, ZINC: 2, CARBOS: 2, WHITEHERB: 2, MENTALHERB: 2,
            METALCOAT: 3, KINGSROCK: 3, DRAGONSCALE: 3, UPGRADE: 3, RARECANDY: 5 }],
    [133, { PPUP: 3, PROTECTOR: 3, ELECTIRIZER: 3, MAGMARIZER: 3, RAZORCLAW: 3, RAZORFANG: 3,                   # (tras el
            DUBIOUSDISC: 4,                                                                                       #   tanque de Raven)
            LINKINGCORD: 4, BLACKAUGURITE: 3, MALICIOUSARMOR: 3, AUSPICIOUSARMOR: 3,                            # (los que faltaban para la
            SEAINCENSE: 2, LAXINCENSE: 2, ROCKINCENSE: 2, ODDINCENSE: 2,                                         #   Pokedex de Shadow Moses,
            LUCKINCENSE: 2, FULLINCENSE: 2, WAVEINCENSE: 2,                                                       #   docs/pokedex.md: la estrella,
            #                                                                                                       ficha.rb; y los inciensos, para
            #                                                                                                       las crias que los piden)
            FOCUSSASH: 4, EXPERTBELT: 4, LEFTOVERS: 5, ASSAULTVEST: 6, LIFEORB: 7, CHOICEBAND: 8, CHOICESPECS: 8, CHOICESCARF: 8 }],
    [166, :megastones],                                                # tras la charla con Otacon (el aro): las megapiedras (megaevolucion.rb)
    # las MT que no van en el mapa: tras Ocelot (la primera MT), las de tipo Normal; tras el tanque de Raven, las que sobran del Canon
    # (Tierra, Roca y Veneno); tras Mantis, las psiquicas que no estan en su sala; y desde que se entra en la Cueva, las de Siniestro y
    # Bicho que no estan en ella
    [130, { TM05: 2, TM10: 2, TM20: 2, TM32: 2, TM42: 2, TM45: 2, TM54: 2, TM64: 2, TM67: 2, TM70: 2, TM77: 2,
            TM82: 2, TM87: 2, TM93: 2, TM96: 2, TM100: 2 }],
    [133, { TM06: 3, TM26: 3, TM28: 3, TM37: 3, TM69: 3, TM71: 3, TM76: 3, TM80: 3, TM83: 3, TM84: 3 }],
    [172, { TM16: 3, TM33: 3, TM44: 3, TM48: 3, TM85: 3, TM92: 3 }],
    [179, { TM41: 3, TM46: 3, TM56: 3, TM62: 3, TM63: 3, TM66: 3, TM78: 3, TM81: 3 }]
  ]
  MEGASTONE_PRICE = 6
  # las secciones del material (lo que no esta en ninguna, a "Para llevar"; las megapiedras, aparte)
  CATEGORIES = [[_INTL("Potenciadores"), %i[HPUP PROTEIN IRON CALCIUM ZINC CARBOS PPUP RARECANDY]],
                [_INTL("Evolutivos"), %i[METALCOAT KINGSROCK DRAGONSCALE UPGRADE PROTECTOR ELECTIRIZER MAGMARIZER RAZORCLAW
                                         RAZORFANG DUBIOUSDISC LINKINGCORD BLACKAUGURITE MALICIOUSARMOR AUSPICIOUSARMOR]],
                [_INTL("Para llevar"), nil],
                [_INTL("MT"), :tm],
                [_INTL("Megapiedras"), :mega]]
  module_function
  class << self; attr_accessor :partner, :foes; end                   # el otro guardia de un combate doble (combate_doble.rb); los soldados de
  #                                                                       un combate de escena, sus eventos (la emboscada de la puerta 6)

  def taken = ($PokemonGlobal.mg_tags ||= {})                          # [mapa, evento] de cada guardia ya "desplacado"
  def spent = ($PokemonGlobal.mg_tags_spent ||= 0)
  def earned = ($PokemonGlobal.mg_tags_earned ||= 0)                  # (las ganadas sin guardia: las VR Missions, vr.rb)
  def earn(n) = ($PokemonGlobal.mg_tags_earned = earned + n)
  def count = taken.size + earned - spent
  def spend(n) = ($PokemonGlobal.mg_tags_spent = spent + n)
  def category(item)
    return CATEGORIES.index { |_, l| l == :mega } if GameData::Item.get(item).is_mega_stone?
    return CATEGORIES.index { |_, l| l == :tm } if GameData::Item.get(item).is_TM?
    CATEGORIES.index { |_, l| l.is_a?(Array) && l.include?(item) } || CATEGORIES.index { |_, l| l.nil? }
  end

  def prices = STOCK.select { |sw, _| sw.nil? || $game_switches[sw] }.map { |_, st| st == :megastones ? MGMega.shop_stones.to_h { |k| [k, MEGASTONE_PRICE] } : st }.reduce({}, :merge)

  # el nombre del soldado, el de su combate (TrainerBattle.start(:GENOMESOLDIER, "Alfa") en su evento; o el de la unidad de la isla Akun)
  def name_of(ev)
    ev.instance_variable_get(:@event).pages.each do |pg|
      pg.list.each { |c| return $1 if c.code == 355 && c.parameters[0].to_s =~ /(?:GENOMESOLDIER|UNIDAD),\s*\\?"([^"\\]+)/ }
    end
    nil
  end
  def tag_line(name) = name ? _INTL("Placa de identificación: «{1}». Placas: {2}.", name, count) : _INTL("Placa de identificación. Placas: {1}.", count)

  # la placa del guardia (una vez por guardia), con su nombre (como en MGS2)
  def take(ev)
    k = [$game_map.map_id, ev.id]
    return if taken[k]
    taken[k] = true
    pbSEPlay("MGS item equip")
    pbMessage(tag_line(name_of(ev)))
  end

  def shop                                                              # la de Johnny: en la historia, solo placas; acabado el juego (264),
    return tag_shop if !$game_switches[264]                             #   tambien con dinero (MART)
    msg = _INTL("Johnny: Ugh... ¿No se puede ni ir al baño tranquilo? Bueno, ahora acepto de todo: placas o dinero.")
    loop do
      c = pbMessage(msg, [_INTL("Con placas"), _INTL("Con dinero"), _INTL("Nada")], 3)
      case c
      when 0 then tag_shop(greet: false, bye: false)
      when 1 then mart(MART, _INTL("Johnny: Lo que ha sobrado por la base. No preguntes cómo lo he conseguido."), _INTL("Johnny: ¿Algo más?"))
      else break
      end
      msg = _INTL("Johnny: ¿Algo más? ¿Placas o dinero?")
    end
    pbMessage(_INTL("Johnny: Venga, déjame tranquilo... y si ves papel higiénico, tráemelo."))
  end

  # la tienda con dinero (la de Johnny y la del mostrador de Otacon, vr.rb): la de Essentials, pero sin sus frases de dependiente
  # («¡Vuelve pronto!» y compania, que no cuadran: el autor): Comprar, Vender o Nada, y entre compras, el «¿Algo más?» de quien atiende
  def mart(stock, hello, again)
    stock = stock.reject { |i| GameData::Item.get(i).is_important? && $bag.has?(i) }
    msg = hello
    loop do
      c = pbMessage(msg, [_INTL("Comprar"), _INTL("Vender"), _INTL("Nada")], 3)
      break if c < 0 || c >= 2
      screen = PokemonMartScreen.new(PokemonMart_Scene.new, stock)
      c == 0 ? screen.pbBuyScreen : screen.pbSellScreen
      msg = again
    end
    $game_temp.clear_mart_prices
  end

  def tag_shop(greet: true, bye: true)                                  # (desde el menu de placas o dinero, sin su saludo ni su despedida)
    pbMessage(_INTL("Johnny: Ugh... Mi estómago... ¿Eh? ¿Placas? Si me traes placas, te cambio cosas. Aún me queda algo de material...")) if greet
    loop do
      have = ->(k) { GameData::Item.get(k).is_important? && $bag.has?(k) }   # (las MT que ya tiene, no)
      groups = prices.keys.reject(&have).group_by { |k| category(k) }.sort.to_h   # (solo las secciones que ya tienen algo)
      groups[CATEGORIES.index { |_, l| l == :tm }]&.sort_by! { |k| k.to_s[/\d+/].to_i }   # (las MT, por numero)
      names = groups.keys.map { |c| CATEGORIES[c][0] } + [_INTL("Nada")]
      cmd = pbMessage(_INTL("Johnny: ¿Qué te llevas? (Placas: {1})", count), names, names.size)
      break if cmd < 0 || cmd >= groups.size
      MGTagMartScreen.new(MGTagMart_Scene.new, groups.values[cmd]).pbBuyScreen
    end
    pbMessage(_INTL("Johnny: Vuelve cuando tengas más placas... y si ves papel higiénico, tráemelo.")) if bye
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_tags, :mg_tags_spent, :mg_tags_earned
end

class MGTagAdapter < PokemonMartAdapter
  def getMoney = MGTags.count
  def getPrice(item, _selling = false) = MGTags.prices[GameData::Item.get(item).id] || 1
  def getDisplayPrice(item, selling = false) = _INTL("{1} pl.", getPrice(item, selling))
  def canSell?(_item) = false
end

class MGTagMart_Scene < PokemonMart_Scene
  def pbRefresh
    super
    @sprites["moneywindow"].text = _INTL("Placas:\n<r>{1}", MGTags.count)
  end
end

class MGTagMartScreen < PokemonMartScreen
  def initialize(scene, stock)
    super
    @adapter = MGTagAdapter.new
  end

  def pbBuyScreen
    @scene.pbStartBuyScene(@stock, @adapter)
    loop do
      item = @scene.pbChooseBuyItem
      break if !item
      name, plural, price = @adapter.getName(item), @adapter.getNamePlural(item), @adapter.getPrice(item)
      next pbDisplayPaused(_INTL("Johnny: No tienes placas suficientes.")) if @adapter.getMoney < price
      once = GameData::Item.get(item).is_important?                     # (una MT: una sola)
      qty = once ? 1 : @scene.pbChooseNumber(_INTL("¿Cuántos {1}?", plural), item, [@adapter.getMoney / price, Settings::BAG_MAX_PER_SLOT].min)
      next if qty == 0
      next if !pbConfirm(once ? _INTL("¿{1} por {2} placas?", name, price) : _INTL("¿{1} {2} por {3} placas?", qty, qty > 1 ? plural : name, price * qty))
      added = 0
      qty.times { break if !@adapter.addItem(item); added += 1 }
      if added < qty
        added.times { @adapter.removeItem(item) }
        next pbDisplayPaused(_INTL("No te cabe en la mochila."))
      end
      MGTags.spend(price * qty)
      @stock.delete(item) if once
      pbDisplayPaused(_INTL("Johnny: Toma. Y no le digas a nadie de dónde lo has sacado.")) { pbSEPlay("Mart buy item") }
    end
    @scene.pbEndBuyScene
  end
end

# Sin dinero en la historia: al ganar a un soldado Genoma, en vez de "Has ganado X $", su placa (la del evento que lanzo el combate, o los de
# MGTags.foes en un combate de escena; una vez por guardia, con el nombre de su entrenador). Ni se pierde dinero al perder ni se recoge el
# de Dia de Pago. En el posjuego, dinero, como en Pokemon (el autor): los soldados de la unidad y su General en la isla Akun y los rivales
# de las VR Missions (menos en la vuelta dificil, noMoney); se gasta en la tienda de Otacon (MGVR::MART)
module MGTags
  # la tienda normal del posjuego (el autor): lo de una tienda Pokemon, con ese dinero; en el mostrador de Otacon (vr.rb) y, con el juego
  # acabado, en todos los Johnny, junto a su tienda de placas (shop). En la historia no hay: solo lo que se encuentra
  MART = %i[POKEBALL GREATBALL ULTRABALL POTION SUPERPOTION HYPERPOTION MAXPOTION FULLRESTORE REVIVE
            ANTIDOTE PARALYZEHEAL AWAKENING BURNHEAL ICEHEAL FULLHEAL REPEL SUPERREPEL MAXREPEL]
  def self.paying?(type) = %i[UNIDAD JEFEUNIDAD].include?(type) || type.to_s.start_with?("VR_")
end
class Battle
  alias __mg_essentials_gain_money pbGainMoney unless method_defined?(:__mg_essentials_gain_money)
  def pbGainMoney
    return if !@internalBattle || !trainerBattle?
    if @opponent.none? { |t| t.trainer_type == :GENOMESOLDIER }
      MGTags.partner = MGTags.foes = nil
      return @opponent.all? { |t| MGTags.paying?(t.trainer_type) } ? __mg_essentials_gain_money : nil
    end
    me = pbMapInterpreter&.get_self rescue nil
    (MGTags.foes || [me, MGTags.partner]).each_with_index do |ev, i|  # (en un combate doble, tambien la del otro)
      next if !ev.is_a?(Game_Event) || MGTags.taken[[$game_map.map_id, ev.id]]
      MGTags.taken[[$game_map.map_id, ev.id]] = true
      MGLevel.stay(ev)
      pbSEPlay("MGS item equip")
      pbDisplayPaused(MGTags.tag_line(@opponent[i]&.name || MGTags.name_of(ev)))
    end
    MGTags.partner = MGTags.foes = nil
  end

  def pbLoseMoney = (MGTags.partner = MGTags.foes = nil)
end
