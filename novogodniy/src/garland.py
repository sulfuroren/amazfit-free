import math
from PIL import Image, ImageDraw, ImageFilter
W,C,Z=466,233,4
COLS=[(255,70,70),(80,220,110),(255,205,60),(80,160,255)]
def layer(state):
    big=Image.new('RGBA',(W*Z,W*Z),(0,0,0,0)); d=ImageDraw.Draw(big)
    # wire with sag between bulbs
    pts=[]
    for j in range(60*8+1):
        t=j/8; a=math.radians(t*6); frac=t-math.floor(t)
        r=226-5*math.sin(math.pi*frac)
        pts.append(((C+math.sin(a)*r)*Z,(C-math.cos(a)*r)*Z))
    d.line(pts,(40,70,45),int(2.2*Z))
    glow=Image.new('RGBA',big.size,(0,0,0,0)); g=ImageDraw.Draw(glow)
    bulbs=Image.new('RGBA',big.size,(0,0,0,0)); b=ImageDraw.Draw(bulbs)
    for i in range(60):
        a=math.radians(i*6); col=COLS[i%4]; lit=(i%4)==state
        cx,cy=C+math.sin(a)*215,C-math.cos(a)*215
        # socket
        sx,sy=C+math.sin(a)*223,C-math.cos(a)*223
        b.ellipse([(sx-3)*Z,(sy-3)*Z,(sx+3)*Z,(sy+3)*Z],(60,90,60))
        # bulb: ellipse oriented radially -> draw as polygon
        ca,sa=math.sin(a),-math.cos(a)   # radial unit (outward)
        tx,ty=-sa,ca                     # tangent
        poly=[]
        for k in range(24):
            th=2*math.pi*k/24; u=math.cos(th)*7.5; v=math.sin(th)*4.8
            poly.append(((cx+ca*u+tx*v)*Z,(cy+sa*u+ty*v)*Z))
        if lit:
            g.ellipse([(cx-13)*Z,(cy-13)*Z,(cx+13)*Z,(cy+13)*Z],col+(170,))
            body=tuple(min(255,int(c*0.55+255*0.45)) for c in col)
        else:
            body=tuple(int(c*0.38) for c in col)
        b.polygon(poly,body)
        hx,hy=cx-ca*1.5+tx*-1.8,cy-sa*1.5+ty*-1.8
        hr=1.8 if lit else 1.2
        b.ellipse([(hx-hr)*Z,(hy-hr)*Z,(hx+hr)*Z,(hy+hr)*Z],(255,255,255,230 if lit else 90))
    glow=glow.filter(ImageFilter.GaussianBlur(6*Z))
    out=Image.new('RGBA',big.size,(0,0,0,0)); out.alpha_composite(glow); out.alpha_composite(big); out.alpha_composite(bulbs)
    return out.resize((W,W),Image.LANCZOS)
GARL=[layer(s) for s in range(4)]
