#!/usr/bin/env python3
"""art.py: launcher pictures (the icon: icon.py), drawn here from scratch (nothing from the game): a base in the snow at night with searchlights"""
import os, struct, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=R+'/symbian/data/'; S=4
def save565(im,name):
    w,h=im.size; p=[[float(v) for v in c] for c in im.getdata()]; out=bytearray()
    for y in range(h):
        for x in range(w):
            c=p[y*w+x]; q=[]
            for k,n in enumerate((31,63,31)):
                v=max(0,min(255,c[k])); i=int(v*n/255+.5); q.append(i); e=v-i*255/n
                for dx,dy,f in ((1,0,7/16),(-1,1,3/16),(0,1,5/16),(1,1,1/16)):
                    if 0<=x+dx<w and y+dy<h: p[(y+dy)*w+x+dx][k]+=e*f
            out+=struct.pack('<H',q[0]<<11|q[1]<<5|q[2])
    open(D+name,'wb').write(out)
def mix(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def ridge(r,W,y0,amp,n):                                    # a line of mountains
    p=[(0,y0)]; 
    for i in range(1,n): p.append((W*i/n,y0-amp*r.random()*(1 if i%2 else .35)))
    return p+[(W,y0-amp*.3)]
def beam(W,H,x,y,a,l,w,k):                                  # a searchlight's cone, soft at the far end
    m=Image.new('L',(W,H)); d=ImageDraw.Draw(m)
    for q in range(24,0,-1):
        f=q/24; e=l*f; c=int(k*(1-f)**.8); d.polygon((x,y,x+math.cos(a-w)*e,y+math.sin(a-w)*e,x+math.cos(a)*e*1.02,y+math.sin(a)*e*1.02,x+math.cos(a+w)*e,y+math.sin(a+w)*e),fill=c)
    return m.filter(ImageFilter.GaussianBlur(3*S))
def scene(seed=3):                                          # a base in the snow at night: mountains, hangar, mast, two searchlights
    W,H=320*S,240*S; r=random.Random(seed); im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); hz=int(H*.70)
    for y in range(H): d.line((0,y,W,y),fill=mix((4,12,16),(22,62,62),min(1,y/hz)**1.8))
    for i in range(90): x,y=r.random()*W,r.random()*H*.5; q=r.choice((.5,.7,1.1))*S*.6; d.ellipse((x-q,y-q,x+q,y+q),fill=mix((40,80,84),(190,226,220),r.random()))
    for k,(y,a,c,s) in enumerate(((.62,.30,(18,48,52),(56,100,102)),(.68,.20,(10,30,34),(40,78,80)))):
        p=ridge(r,W,H*y,H*a,9-k); d.polygon(p+[(W,H),(0,H)],fill=c)
        for i in range(1,len(p)-1):
            if p[i][1]<p[i-1][1] and p[i][1]<p[i+1][1]:      # snow on the tops
                x,yy=p[i]; h=H*.07; L=(p[i-1][0]-x)/(p[i-1][1]-yy+1e-6)*h; Q=(p[i+1][0]-x)/(p[i+1][1]-yy+1e-6)*h; d.polygon((x,yy,x+Q,yy+h,x+Q*.35,yy+h*.62,x,yy+h*.95,x+L*.4,yy+h*.6,x+L,yy+h),fill=s)
    im=im.filter(ImageFilter.GaussianBlur(S*.5)); d=ImageDraw.Draw(im)
    for y in range(hz,H): d.line((0,y,W,y),fill=mix((58,104,104),(14,34,38),((y-hz)/(H-hz))**.7))
    dk=(5,14,16); x0,x1=W*.20,W*.60; d.rectangle((x0,hz-H*.13,x1,hz+3*S),fill=dk); d.pieslice((x0,hz-H*.22,x1,hz-H*.04),180,360,fill=dk)
    d.rectangle((W*.31,hz-H*.10,W*.49,hz+3*S),fill=(30,74,66)); 
    for i in range(1,6): x=W*(.31+.03*i); d.line((x,hz-H*.10,x,hz+2*S),fill=(14,40,38),width=S)
    d.rectangle((W*.31,hz-H*.105,W*.49,hz-H*.095),fill=(150,220,180))
    x=W*.12; top=H*.16                                       # the mast
    for q in (-1,1): d.line((x+q*W*.028,hz+4*S,x+q*W*.004,top),fill=dk,width=int(1.8*S))
    for i in range(9):
        a,b=i/9,(i+1)/9; wa,wb=W*(.028-.024*a),W*(.028-.024*b); ya,yb=hz+(top-hz)*a,hz+(top-hz)*b; d.line((x-wa,ya,x+wb,yb),fill=dk,width=S); d.line((x+wa,ya,x-wb,yb),fill=dk,width=S)
    for sx,a,w,l in ((.225,-1.02,.10,1.05),(.575,-2.10,.085,1.0)):
        px,py=W*sx,hz-H*.135; m=beam(W,H,px,py,a,H*l,w,150); im.paste((190,255,226),(0,0),m); d=ImageDraw.Draw(im); d.ellipse((px-3*S,py-3*S,px+3*S,py+3*S),fill=(236,255,244))
    g=Image.new('L',(W,H)); e=ImageDraw.Draw(g)
    for k in range(20,0,-1): q=k/20; e.ellipse((x-W*.05*q,top-W*.05*q,x+W*.05*q,top+W*.05*q),fill=int(230*(1-q)**1.6))
    im.paste((255,70,40),(0,0),g); d=ImageDraw.Draw(im); d.ellipse((x-1.6*S,top-1.6*S,x+1.6*S,top+1.6*S),fill=(255,190,170))
    for i in range(260): x,y,q=r.random()*W,r.random()*H,r.choice((1,1,1.5,2.3))*S*.45; d.ellipse((x-q,y-q,x+q,y+q),fill=mix((120,170,168),(236,248,246),r.random()))
    return im
def shade(im,f):
    p=im.load(); w,h=im.size
    for y in range(h):
        for x in range(w): k=f(x/w,y/h); p[x,y]=tuple(int(v*k) for v in p[x,y])
    return im
if __name__=='__main__':
    import numpy as np; random.seed(1); os.makedirs(D,exist_ok=True); im=scene().resize((320,240),Image.LANCZOS)
    a=shade(im.copy(),lambda x,y:1 if x<.40 else max(.40,1-(x-.40)*3.4)); b=shade(im.filter(ImageFilter.GaussianBlur(2)),lambda x,y:.30)
    save565(a,'ui0.bin'); save565(b,'ui1.bin'); a.save(R+'/build/ui0.png'); b.save(R+'/build/ui1.png')
