import math
from PIL import Image, ImageDraw, ImageFilter
W,C,Z=466,233,4
def P(x,y): return ((C+x)*Z,(C+y)*Z)
def star(d,cx,cy,R,col,dark):
    pts=[(cx+(R if i%2==0 else R*.42)*math.sin(i*math.pi/5), cy-(R if i%2==0 else R*.42)*math.cos(i*math.pi/5)) for i in range(10)]
    for i in range(10):
        a,b=pts[i],pts[(i+1)%10]
        d.polygon([P(cx,cy),P(*a),P(*b)], col if (i in (8,9,0,1,2)) else dark)
def flake(d,cx,cy,R,col):
    for k in range(6):
        a=k*math.pi/3; ex,ey=cx+R*math.sin(a),cy-R*math.cos(a)
        d.line([P(cx,cy),P(ex,ey)],col,int(2.6*Z))
        for s in (-1,1):
            bx,by=cx+R*.6*math.sin(a),cy-R*.6*math.cos(a); aa=a+s*0.8
            d.line([P(bx,by),P(bx+R*.35*math.sin(aa),by-R*.35*math.cos(aa))],col,int(2*Z))
def candy(L,w,tail):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0)); d=ImageDraw.Draw(lay)
    body=[(-w,tail),(w,tail),(w*.8,-L+w),(0,-L),(-w*.8,-L+w)]
    m=Image.new('L',lay.size,0); ImageDraw.Draw(m).polygon([P(*p) for p in body],255)
    d.polygon([P(*p) for p in body],(246,246,244))
    st=Image.new('RGBA',lay.size,(0,0,0,0)); sd=ImageDraw.Draw(st)
    for k in range(-6, int(L/9)+4):
        y=tail-k*14
        sd.polygon([P(-w-2,y),P(w+2,y-9),P(w+2,y-15),P(-w-2,y-6)],(214,40,48))
    lay.paste(st,(0,0),Image.composite(st,Image.new('RGBA',lay.size,(0,0,0,0)),m).split()[3])
    sh=Image.new('RGBA',lay.size,(0,0,0,0)); ImageDraw.Draw(sh).polygon([P(0,tail),P(w,tail),P(w*.8,-L+w),P(0,-L)],(0,0,0,55))
    lay.alpha_composite(Image.composite(sh,Image.new('RGBA',lay.size,(0,0,0,0)),m))
    return lay
def tree(L,w,col,dark,tipstar):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.polygon([P(-2.5,22),P(2.5,22),P(2,-30),P(-2,-30)],(150,100,50))
    n=int((L-30)/22); 
    for i in range(n):
        y0=-30-i*22; ww=w*(1-0.55*i/max(1,n-1))
        d.polygon([P(0,y0-34),P(-ww,y0),P(0,y0-6)],col); d.polygon([P(0,y0-34),P(ww,y0),P(0,y0-6)],dark)
    if tipstar: star(d,0,-L+2,13,(250,214,90),(200,150,40))
    return lay
def ice(L,w,tail):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.polygon([P(0,tail),P(-w,0),P(0,-L+16)],(226,244,255)); d.polygon([P(0,tail),P(w,0),P(0,-L+16)],(128,180,222))
    flake(d,0,-L+6,15,(236,248,255)); return lay
def gold_star(L,w,tail,R):
    lay=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.polygon([P(0,tail),P(-w,0),P(0,-L+R)],(246,215,122)); d.polygon([P(0,tail),P(w,0),P(0,-L+R)],(176,128,40))
    star(d,0,-L+R*.3,R,(250,220,110),(190,140,40)); return lay
def finish(lay):
    a=lay.split()[3]; sh=Image.new('RGBA',lay.size,(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(5*Z)).point(lambda v:int(v*.55)))
    o=Image.new('RGBA',lay.size,(0,0,0,0)); o.alpha_composite(sh,(3*Z,5*Z)); o.alpha_composite(lay); return o.resize((W,W),Image.LANCZOS)
STYLES={
 'candy':(lambda: finish(candy(118,7,20)), lambda: finish(candy(186,5.5,24)), (214,40,48)),
 'tree': (lambda: finish(tree(118,15,(46,170,92),(26,120,62),True)), lambda: finish(tree(186,11,(70,196,116),(36,140,78),True)), (250,214,90)),
 'ice':  (lambda: finish(ice(118,11,18)), lambda: finish(ice(188,8,22)), (200,230,250)),
 'star': (lambda: finish(gold_star(118,11,18,16)), lambda: finish(gold_star(188,8,22,12)), (214,170,70)),
}
def build(name):
    h,m,c=STYLES[name]; return h(),m(),c
