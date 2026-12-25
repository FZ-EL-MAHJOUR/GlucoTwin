"""Render original shaded 3D-inspired illustrations locally using NumPy and Pillow.

The illustrations are conceptual, and are not anatomical reference material.
Pre-rendered PNG files are included; this script is optional.
"""
from pathlib import Path
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent / "assets" / "images"
OUT.mkdir(parents=True, exist_ok=True)
S = 2
W,H = 420*S,260*S
rng = random.Random(42)
PALETTE = {"teal":(55,183,190), "bone":(112,177,193), "violet":(135,123,211),
           "warm":(232,134,103), "gold":(216,165,83), "red":(199,92,87)}

def scene():
    yy,xx=np.mgrid[0:H,0:W]
    d=np.sqrt(((xx/W-.54)/.78)**2+((yy/H-.34)/.9)**2)
    a=np.clip(1-d,0,1)[...,None]
    rgb=np.array([10,24,44])+(np.array([40,76,105])-np.array([10,24,44]))*a
    im=Image.fromarray(rgb.astype("uint8"),"RGB")
    draw=ImageDraw.Draw(im,"RGBA")
    for rad in (145,164):
        draw.ellipse(((210-rad)*S,(130-rad*.53)*S,(210+rad)*S,(130+rad*.53)*S),
                     outline=(132,197,219,33),width=1)
    shadow=Image.new("RGBA",(W,H))
    ImageDraw.Draw(shadow).ellipse((70*S,198*S,350*S,225*S),fill=(0,6,20,155))
    im=Image.alpha_composite(im.convert("RGBA"),shadow.filter(ImageFilter.GaussianBlur(8*S))).convert("RGB")
    return np.array(im,dtype=float),np.full((H,W),-1e8)

def ellipsoid(rgb, depth, x,y,z, rx,ry,rz, material, angle=0):
    # Orthographic ray intersection with a rotated ellipsoid.
    extent=max(rx,ry)+2
    x0=max(0,int((x-extent)*S)); x1=min(W,int((x+extent)*S)+1)
    y0=max(0,int((y-extent)*S)); y1=min(H,int((y+extent)*S)+1)
    if x0>=x1 or y0>=y1: return
    yy,xx=np.mgrid[y0:y1,x0:x1]
    dx=xx/S-x; dy=yy/S-y
    c=math.cos(angle); s=math.sin(angle)
    u=c*dx+s*dy; v=-s*dx+c*dy
    disc=1-(u/rx)**2-(v/ry)**2
    nz=np.sqrt(np.maximum(disc,0))
    zz=z+rz*nz
    dep=depth[y0:y1,x0:x1]
    mask=(disc>=0)&(zz>dep)
    if not np.any(mask): return
    nu=u/(rx*rx); nv=v/(ry*ry); nw=nz/rz
    nx=c*nu-s*nv; ny=s*nu+c*nv
    norm=np.sqrt(nx*nx+ny*ny+nw*nw)+1e-12
    nx/=norm; ny/=norm; nw/=norm
    diffuse=np.maximum(0,-.43*nx-.57*ny+.70*nw)
    rim=(1-np.clip(nw,0,1))**2
    spec=np.maximum(0,-.23*nx-.30*ny+.925*nw)**28
    base=np.array(PALETTE[material],dtype=float)
    color=(base[None,None,:]*(.33+.72*diffuse[...,None])
           +np.array([150,207,239])*rim[...,None]*.22
           +np.array([255,246,230])*spec[...,None]*(.25 if material=="warm" else .40))
    area=rgb[y0:y1,x0:x1]
    area[mask]=np.clip(color[mask],0,255)
    dep[mask]=zz[mask]

def segment(rgb,dep,a,b,width,mat):
    x,y,z=a; xx,yy,zz=b
    length=math.hypot(xx-x,yy-y)
    ellipsoid(rgb,dep,(x+xx)/2,(y+yy)/2,(z+zz)/2,length/2+width*.65,
              width,width,mat,math.atan2(yy-y,xx-x))

def save(name,rgb):
    Image.fromarray(np.clip(rgb,0,255).astype("uint8"),"RGB").save(OUT/(name+".png"),optimize=True)

rgb,dep=scene()
# Broad head, curved body and tapering tail.
for x,y,rx,ry,rz in [(119,151,34,35,26),(152,140,39,29,25),
                     (191,128,46,24,23),(234,114,42,20,20),
                     (271,102,37,16,16),(305,92,28,10,11)]:
    ellipsoid(rgb,dep,x,y,0,rx,ry,rz,"warm",-.28)
for _ in range(490):
    t=rng.random(); x=91+239*t
    cy=153-64*t-4*math.sin(math.pi*t)
    width=34*(1-t)**.65+5
    off=rng.uniform(-1,1)*width
    z=(22-10*t)*math.sqrt(max(0,1-(off/width)**2))
    r=rng.uniform(2.5,7.0)*(1-.3*t)
    ellipsoid(rgb,dep,x,cy+off,z,r*1.25,r*.87,r*.8,"warm",rng.uniform(-.7,.2))
save("pancreas",rgb)

rgb,dep=scene()
pts=[(123,109,6),(163,78,13),(216,90,18),(235,141,10),(192,175,5),(141,158,0)]
for a,b in zip(pts,pts[1:]+pts[:1]): segment(rgb,dep,a,b,5,"bone")
for i,(x,y,z) in enumerate(pts):
    a=(x+(-23 if i%2==0 else 20),y+(-24 if i%2==0 else 22),z+8)
    segment(rgb,dep,(x,y,z),a,3.5,"bone")
    ellipsoid(rgb,dep,*a,10,10,10,"warm" if i in (1,3,5) else "violet")
for x,y,z in pts: ellipsoid(rgb,dep,x,y,z+4,16,16,16,"teal")
save("glucose",rgb)

rgb,dep=scene()
ellipsoid(rgb,dep,210,167,0,119,43,41,"violet")
ellipsoid(rgb,dep,210,136,20,130,39,16,"bone")
ellipsoid(rgb,dep,210,132,32,117,31,12,"gold")
for _ in range(220):
    theta=rng.random()*2*math.pi; d=math.sqrt(rng.random())
    x=210+107*d*math.cos(theta); y=130+25*d*math.sin(theta)
    ellipsoid(rgb,dep,x,y,42+rng.random()*4,4,1.8,2.0,"gold",rng.random()*math.pi)
ellipsoid(rgb,dep,122,85,30,55,29,24,"gold",-.35)
for x in (99,118,138):
    ellipsoid(rgb,dep,x,76,51,3,12,2,"warm",.5)
save("nutrition",rgb)

rgb,dep=scene()
# Articulated, shaded movement study.
hip=(190,130,2); shoulder=(207,88,8); head=(220,55,10)
limbs=[(hip,(161,158,8),10,"bone"),((161,158,8),(123,190,15),8,"bone"),
       (hip,(221,152,-5),10,"violet"),((221,152,-5),(252,193,-8),8,"violet"),
       (shoulder,(171,103,15),8,"teal"),((171,103,15),(145,94,20),6,"teal"),
       (shoulder,(233,105,-1),8,"bone"),((233,105,-1),(257,83,5),6,"bone")]
for a,b,w,m in limbs: segment(rgb,dep,a,b,w,m)
segment(rgb,dep,hip,shoulder,15,"teal")
ellipsoid(rgb,dep,199,101,10,17,26,13,"teal",.4)
segment(rgb,dep,shoulder,head,6,"bone")
ellipsoid(rgb,dep,*head,17,20,17,"bone",.25)
ellipsoid(rgb,dep,233,55,15,5,5,6,"bone")
ellipsoid(rgb,dep,217,57,25,4,6,3,"bone")
ellipsoid(rgb,dep,115,194,15,15,6,7,"violet",-.2)
ellipsoid(rgb,dep,258,197,-8,15,6,7,"violet",.3)
save("activity",rgb)

rgb,dep=scene()
ellipsoid(rgb,dep,251,74,0,37,37,25,"violet")
ellipsoid(rgb,dep,212,180,0,135,28,24,"violet")
ellipsoid(rgb,dep,139,151,17,57,24,18,"bone",-.15)
ellipsoid(rgb,dep,236,158,19,91,27,19,"violet",.09)
save("sleep",rgb)

rgb,dep=scene()
ellipsoid(rgb,dep,210,128,0,77,77,74,"violet")
for j in range(1,10):
    phi=math.pi*j/10
    for i in range(20):
        th=2*math.pi*(i+(j%2)*.5)/20
        z=74*math.sin(phi)*math.sin(th)
        if z < 0: continue
        x=210+77*math.sin(phi)*math.cos(th); y=128+77*math.cos(phi)
        ellipsoid(rgb,dep,x,y,z+1,2.8,2.8,2.8,"teal")
save("assistant",rgb)

mark=Image.new("RGBA",(128,128))
pen=ImageDraw.Draw(mark)
pen.rounded_rectangle((2,2,126,126),radius=32,fill="#17365b")
pen.line([(16,70),(42,70),(55,32),(75,99),(88,63),(112,63)],
         fill="#a0f1e9",width=9,joint="curve")
mark.save(OUT/"brand-mark.png")
