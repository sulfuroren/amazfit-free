import math
from PIL import Image, ImageDraw, ImageFilter
import nyhands as N
W,C,Z=466,233,4; P=N.P
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def shaft(lay,L,w,tail,c1,c2,band=None):
    d=ImageDraw.Draw(lay)
    m=Image.new('L',lay.size,0); ImageDraw.Draw(m).polygon([P(-w,tail),P(w,tail),P(w*.8,-L),P(-w*.8,-L)],255)
    st=Image.new('RGBA',lay.size,(0,0,0,0)); sd=ImageDraw.Draw(st)
    sd.polygon([P(-w,tail),P(w,tail),P(w*.8,-L),P(-w*.8,-L)],c1)
    for k in range(-3,int((L+tail)/10)+3):           # spiral twist
        y=tail-k*10; sd.polygon([P(-w-1,y),P(w+1,y-6),P(w+1,y-10),P(-w-1,y-4)],c2)
    sd.polygon([P(0,tail),P(w,tail),P(w*.8,-L),P(0,-L)],(0,0,0,60))
    sd.line([P(-w*.45,tail),P(-w*.38,-L)],(255,255,255,90),int(1.2*Z))
    if band:
        for y in band: sd.rectangle([P(-w-1.5,y-2.5),P(w+1.5,y+2.5)],(240,200,90))
    lay.paste(st,(0,0),Image.composite(st,Image.new('RGBA',lay.size,(0,0,0,0)),m).split()[3]) if False else None
    lay.alpha_composite(Image.composite(st,Image.new('RGBA',lay.size,(0,0,0,0)),m))
    if band:
        for y in band: d.rounded_rectangle([P(-w-1.8,y-2.6),P(w+1.8,y+2.6)],int(1.5*Z),(232,190,80))
def orb(d,cx,cy,r,dark,light):
    for i in range(14):
        t=i/13; rr=r*(1-t*0.75); ox,oy=cx-r*0.28*t,cy-r*0.28*t
        d.ellipse([P(ox-rr,oy-rr)[0],P(ox-rr,oy-rr)[1],P(ox+rr,oy+rr)[0],P(ox+rr,oy+rr)[1]],lerp(dark,light,t))
    d.ellipse([*P(cx-r*.5,cy-r*.62),*P(cx-r*.18,cy-r*.32)],(255,255,255))
def glow(lay,cx,cy,r,col):
    g=Image.new('RGBA',lay.size,(0,0,0,0)); ImageDraw.Draw(g).ellipse([*P(cx-r,cy-r),*P(cx+r,cy+r)],col+(150,))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(5*Z)))
def v_silver(L,w,tail,R):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0))
    shaft(lay,L-R*1.6,w,tail,(214,224,238),(150,166,190),band=[-L+R*2.2])
    d=ImageDraw.Draw(lay)
    glow(lay,0,-L+R,R*1.8,(120,190,255)); d=ImageDraw.Draw(lay)
    orb(d,0,-L+R,R,(30,80,170),(170,220,255)); N.flake(d,0,-L+R,R*.7,(240,250,255)); return lay
def v_gold(L,w,tail,R):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0))
    shaft(lay,L-R*2,w,tail,(240,206,110),(176,128,40),band=[-L+R*2.3])
    d=ImageDraw.Draw(lay); cx,cy=0,-L+R
    d.ellipse([*P(cx-R,cy-R),*P(cx+R,cy+R)],None,(236,196,90),int(w*0.9*Z))
    d.arc([*P(cx-R,cy-R),*P(cx+R,cy+R)],100,280,(170,120,36),int(w*0.9*Z))
    N.star(d,cx,cy+1,R*.62,(252,224,120),(196,146,44)); return lay
def v_ice(L,w,tail,R):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0))
    shaft(lay,L-R*1.8,w,tail,(236,246,255),(160,200,230))
    glow(lay,0,-L+R,R*1.9,(170,230,255)); d=ImageDraw.Draw(lay); cx,cy=0,-L+R
    pts=[(cx,cy-R*1.25),(cx+R*.8,cy),(cx,cy+R*1.1),(cx-R*.8,cy)]
    d.polygon([P(*pts[0]),P(*pts[3]),P(cx,cy)],(236,250,255)); d.polygon([P(*pts[0]),P(*pts[1]),P(cx,cy)],(170,220,250))
    d.polygon([P(*pts[3]),P(*pts[2]),P(cx,cy)],(140,200,240)); d.polygon([P(*pts[1]),P(*pts[2]),P(cx,cy)],(90,160,220))
    for s in (-1,1):
        q=[(cx+s*R*.55,cy+R*.15),(cx+s*R*1.15,cy-R*.55),(cx+s*R*.95,cy+R*.35)]
        d.polygon([P(*p) for p in q],(190,232,255))
    return lay
def v_red(L,w,tail,R):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0))
    shaft(lay,L-R*1.6,w,tail,(210,44,52),(150,24,32),band=[-L*0.35,-L+R*2.2])
    d=ImageDraw.Draw(lay)
    glow(lay,0,-L+R,R*1.6,(255,210,110)); d=ImageDraw.Draw(lay)
    orb(d,0,-L+R,R,(170,110,20),(255,236,150)); N.star(d,0,-L+R,R*.5,(255,255,240),(240,220,160)); return lay
V={'silver':(v_silver,(200,214,232)),'gold':(v_gold,(236,196,90)),'ice':(v_ice,(200,232,252)),'red':(v_red,(232,190,80))}
def build(name):
    f,c=V[name]
    return N.finish(f(122,8,24,19)), N.finish(f(192,6.5,28,15)), c
