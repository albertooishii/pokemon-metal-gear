# Patron de autotile RPG Maker XP (0..47) a partir de los vecinos del mismo tipo.
AUTOTILES = [
  [[27,28,33,34],[ 5,28,33,34],[27, 6,33,34],[ 5, 6,33,34],[27,28,33,12],[ 5,28,33,12],[27, 6,33,12],[ 5, 6,33,12]],
  [[27,28,11,34],[ 5,28,11,34],[27, 6,11,34],[ 5, 6,11,34],[27,28,11,12],[ 5,28,11,12],[27, 6,11,12],[ 5, 6,11,12]],
  [[25,26,31,32],[25, 6,31,32],[25,26,31,12],[25, 6,31,12],[15,16,21,22],[15,16,21,12],[15,16,11,22],[15,16,11,12]],
  [[29,30,35,36],[29,30,11,36],[ 5,30,35,36],[ 5,30,11,36],[39,40,45,46],[ 5,40,45,46],[39, 6,45,46],[ 5, 6,45,46]],
  [[25,30,31,36],[15,16,45,46],[13,14,19,20],[13,14,19,12],[17,18,23,24],[17,18,11,24],[41,42,47,48],[ 5,42,47,48]],
  [[37,38,43,44],[37, 6,43,44],[13,18,19,24],[13,14,43,44],[37,42,43,48],[17,18,47,48],[13,18,43,48],[ 1, 2, 7, 8]]
].flatten(1)
# Clase visual de cada cuarto (1..48): I interior, C esquina interna, L/R/T/B borde, O esquina externa
QCLASS = {}
{ O: [1,2,7,8,13,18,43,48], C: [5,6,11,12], T: [14,15,16,17], L: [19,25,31,37], R: [24,30,36,42], B: [44,45,46,47] }.each { |c, l| l.each { |q| QCLASS[q] = c } }
(1..48).each { |q| QCLASS[q] ||= :I }
# same.(dx,dy) -> true si el vecino es del mismo autotile. Devuelve el patron 0..47.
def autotile_pattern(same)
  s = ->(dx, dy) { same.call(dx, dy) }
  cls = lambda do |a, b, d, e, f|   # a,b lados (true=igual); d diagonal; e,f clases de borde si a/b faltan
    a && b ? (d ? :I : :C) : a ? e : b ? f : :O
  end
  want = [cls.(s[-1,0], s[0,-1], s[-1,-1], :T, :L), cls.(s[1,0], s[0,-1], s[1,-1], :T, :R),
          cls.(s[-1,0], s[0,1], s[-1,1], :B, :L),   cls.(s[1,0], s[0,1], s[1,1], :B, :R)]
  AUTOTILES.index { |q| q.map { |x| QCLASS[x] } == want } or raise "sin patron para #{want}"
end
