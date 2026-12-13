import cairocffi as cairo, math, sys
out=sys.argv[1]
def surf(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h); c=cairo.Context(s); return s,c
def text(c,t,x,y,size,color=(0,0,0),bold=True,center=True):
    c.select_font_face("DejaVu Sans",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); xb,yb,w,h,xa,ya=c.text_extents(t)
    c.move_to(x-(w/2+xb if center else 0),y); c.set_source_rgb(*color); c.show_text(t)
def triangulo(c,cx,cy,r):
    pts=[(cx,cy-r),(cx+r*0.95,cy+r*0.72),(cx-r*0.95,cy+r*0.72)]
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    c.set_source_rgb(0.98,0.80,0.0); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(r*0.09); c.stroke()
    # rayo
    s=r/100.0
    bolt=[(8,-55),(-22,8),(-2,8),(-14,58),(24,-8),(4,-8),(18,-55)]
    c.move_to(cx+bolt[0][0]*s,cy+12*s+bolt[0][1]*s)
    for bx,by in bolt[1:]: c.line_to(cx+bx*s,cy+12*s+by*s)
    c.close_path(); c.set_source_rgb(0,0,0); c.fill()
# 1 riesgo electrico
s,c=surf(512,512); c.set_source_rgb(1,1,1); c.paint(); triangulo(c,256,215,190)
text(c,"RIESGO ELÉCTRICO",256,470,44); s.write_to_png(out+"/riesgo_electrico.png")
# 2 alta tension
s,c=surf(1024,512); c.set_source_rgb(1,1,1); c.paint(); c.set_source_rgb(0.8,0,0); c.set_line_width(18); c.rectangle(14,14,996,484); c.stroke()
triangulo(c,190,245,150); text(c,"ALTA TENSIÓN",640,200,84,(0.8,0,0)); text(c,"PELIGRO DE MUERTE",640,310,58)
text(c,"No pasar sin autorización",640,400,40,bold=False); s.write_to_png(out+"/alta_tension.png")
# 3 indicadores analogicos
def dial(fn,unidad,vmax,valor,paso,rojo=None):
    s,c=surf(512,512); c.set_source_rgb(0.12,0.12,0.13); c.paint()
    c.set_source_rgb(0.97,0.97,0.94); c.rectangle(28,28,456,456); c.fill()
    cx,cy,R=256,310,205; a0,a1=math.radians(200),math.radians(340)
    ang=lambda v: a0+(a1-a0)*v/vmax
    if rojo:
        c.set_source_rgb(0.85,0.1,0.1); c.set_line_width(16); c.arc(cx,cy,R-8,ang(rojo),ang(vmax)); c.stroke()
    c.set_source_rgb(0,0,0); c.set_line_width(5); c.arc(cx,cy,R,a0,a1); c.stroke()
    n=int(vmax/paso)
    for i in range(n*5+1):
        v=i*paso/5; a=ang(v); big=(i%5==0); l=30 if big else 15
        c.set_line_width(5 if big else 2); c.move_to(cx+R*math.cos(a),cy+R*math.sin(a)); c.line_to(cx+(R-l)*math.cos(a),cy+(R-l)*math.sin(a)); c.stroke()
        if big: text(c,"%g"%v,cx+(R-58)*math.cos(a),cy+(R-58)*math.sin(a)+10,26)
    a=ang(valor); c.set_source_rgb(0.75,0,0); c.set_line_width(7); c.move_to(cx,cy); c.line_to(cx+(R-92)*math.cos(a),cy+(R-92)*math.sin(a)); c.stroke()
    c.set_source_rgb(0,0,0); c.arc(cx,cy,18,0,7); c.fill()
    text(c,unidad,256,445,80); s.write_to_png(out+"/"+fn)
dial("voltimetro.png","V",500,400,100,rojo=440)
dial("amperimetro.png","A",1000,620,200,rojo=900)
# 4 display digital
def display(fn,txt):
    s,c=surf(512,256); c.set_source_rgb(0.1,0.1,0.11); c.paint(); c.set_source_rgb(0.02,0.07,0.03); c.rectangle(24,24,464,208); c.fill()
    c.select_font_face("DejaVu Sans Mono",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(120)
    xb,yb,w,h,xa,ya=c.text_extents(txt); c.move_to(256-w/2-xb,172); c.set_source_rgb(0.25,1.0,0.35); c.show_text(txt); s.write_to_png(out+"/"+fn)
display("display_kv.png","20.1 kV"); display("display_temp.png","62 °C")
# 5 sinoptico celda MT
s,c=surf(256,512); c.set_source_rgb(0.80,0.82,0.83); c.paint(); c.set_source_rgb(0.75,0,0); c.set_line_width(8)
c.move_to(20,60); c.line_to(236,60); c.stroke(); c.move_to(128,60); c.line_to(128,170); c.stroke()
c.move_to(128,170); c.line_to(170,250); c.stroke(); c.move_to(128,260); c.line_to(128,430); c.stroke()
c.arc(128,170,9,0,7); c.fill(); c.arc(128,260,9,0,7); c.fill()
c.move_to(128,340); c.line_to(60,340); c.line_to(60,400); c.stroke()
for i,w in enumerate((44,30,16)): c.move_to(60-w/2,400+i*12); c.line_to(60+w/2,400+i*12); c.stroke()
c.move_to(108,430); c.line_to(148,430); c.line_to(128,465); c.close_path(); c.fill()
text(c,"24 kV  SF6",128,500,24); s.write_to_png(out+"/sinoptico_celda.png")
# 6 franjas de peligro
s,c=surf(256,256); c.set_source_rgb(0.98,0.80,0.0); c.paint(); c.set_source_rgb(0.05,0.05,0.05)
for k in range(-4,8):
    x=k*64; c.move_to(x,256); c.line_to(x+32,256); c.line_to(x+288,0); c.line_to(x+256,0); c.close_path(); c.fill()
s.write_to_png(out+"/franjas_peligro.png")
# 7 placa trafo
s,c=surf(512,256); c.set_source_rgb(0.75,0.76,0.74); c.paint(); text(c,"TRANSFORMADOR  T1",256,70,40)
text(c,"630 kVA   20 kV / 420 V",256,135,34,bold=False); text(c,"Dyn11   ONAN   50 Hz",256,195,34,bold=False); s.write_to_png(out+"/placa_trafo.png")
