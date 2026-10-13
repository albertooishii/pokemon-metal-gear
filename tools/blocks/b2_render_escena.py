"""Vista previa del almacen B2 con los eventos (puertas, objetos, torretas) al principio y tras la escena del Ninja (sangre y cuerpos), y la
comparacion con el original: work/capturas/b2_mapa_inicio.png, b2_mapa_final.png y b2_original_vs_nuestro.png.
Uso: python3 tools/blocks/b2_render_escena.py (despues de almacen_b2_blocks.py)"""
from PIL import Image
import json, sys
s=32
j=json.load(open("work/blocks/almacen_b2_blocks.json")); pts=json.load(open("work/blocks/almacen_b2_points.json"))
ts=Image.open("work/blocks/Shadow Moses Nuke B2.png").convert("RGBA")
def tile(i): return ts.crop(((i%8)*s,(i//8)*s,(i%8+1)*s,(i//8+1)*s))
base=Image.open("work/blocks/almacen_b2_preview.png").convert("RGBA"); fin=base.copy()
for name,cells in pts["story"]:
    if name=="consola": continue
    for x,y,g,_,o in cells:
        c=Image.new("RGBA",(s,s)); c.alpha_composite(tile(g)); l1=j["layers"][1][y][x]
        if l1>=0: c.alpha_composite(tile(l1))
        if o is not None and o>=0: c.alpha_composite(tile(o))
        fin.paste(c,(x*s,y*s))
def put(img,path,x,y,row=0,col=0):
    sh=Image.open(path).convert("RGBA"); fw,fh=sh.width//4,sh.height//4
    img.alpha_composite(sh.crop((col*fw,row*fh,(col+1)*fw,(row+1)*fh)),(x*s+16-fw//2,(y+1)*s-fh))
C="game/Graphics/Characters/"
lx,ly=pts["doors"]["lab"][:2]
for im in (base,fin): put(im,C+"door_b1.png",lx,ly); put(im,C+"door_gas.png",29,16)
put(fin,C+"sparks_panel.png",lx+1,ly,0,1)
for x,y,lv,inside in pts["glass"]:
    for im in (base,fin): put(im,C+(f"door_glass_in_{lv}.png" if inside else f"door_glass_{lv}.png"),x,y)
for x,y,v in pts["bodies"]: put(fin,C+f"genome_dead_{v}.png",x,y)
for x,y in [(20,29),(22,29),(20,35),(22,35),(18,36),(20,44),(40,26),(40,35),(13,12),(20,10),(44,11),(50,28)]:
    for im in (base,fin): put(im,C+"Object ball.png",x,y)
for im in (base,fin):
    put(im,C+"chest_goggles.png",21,20); put(im,C+"chest_ammo.png",41,44)
    for x,y,row in [(13,20,1),(13,31,1),(13,42,1),(1,37,2),(1,45,2),(46,47,0)]: put(im,C+"camera.png",x,y,row)
put(base,C+"trainer_GENOMESOLDIER_gas.png",lx-1,ly+1,2); put(base,C+"ninja.png",lx,ly+2,2)
fin.convert("RGB").save("work/capturas/b2_mapa_final.png"); base.convert("RGB").save("work/capturas/b2_mapa_inicio.png")
o=Image.open("work/capturas/b2_orig_crop.png").convert("RGB"); n=fin.convert("RGB")
H=1000
o=o.resize((int(o.width*H/o.height),H),Image.LANCZOS); n=n.resize((int(n.width*H/n.height),H),Image.LANCZOS)
out=Image.new("RGB",(o.width+n.width+20,H),(255,255,255)); out.paste(o,(0,0)); out.paste(n,(o.width+20,0)); out.save("work/capturas/b2_original_vs_nuestro.png")
