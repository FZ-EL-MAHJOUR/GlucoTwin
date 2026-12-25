"""Composite credited reference artwork onto the GlucoTwin visual background."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent / "assets"
W,H=840,520
yy,xx=np.mgrid[0:H,0:W]
d=np.sqrt(((xx/W-.54)/.78)**2+((yy/H-.34)/.9)**2)
v=np.clip(1-d,0,1)[...,None]
bg=np.array([10,24,44])+(np.array([40,76,105])-np.array([10,24,44]))*v
background=Image.fromarray(bg.astype("uint8"),"RGB").convert("RGBA")
draw=ImageDraw.Draw(background,"RGBA")
for rad in (290,328):
    draw.ellipse((420-rad,260-rad*.53,420+rad,260+rad*.53),outline=(132,197,219,33),width=1)

def stage(foreground, name, size):
    foreground.thumbnail(size, Image.Resampling.LANCZOS)
    scene=background.copy()
    shadow=Image.new("RGBA",(W,H))
    ImageDraw.Draw(shadow).ellipse((150,435,690,477),fill=(0,6,20,135))
    scene=Image.alpha_composite(scene,shadow.filter(ImageFilter.GaussianBlur(14)))
    scene.alpha_composite(foreground,((W-foreground.width)//2,(H-foreground.height)//2-8))
    scene.convert("RGB").save(ROOT/"images"/(name+".png"),optimize=True)

# The HRA thumbnail is a shaded gray render on white. Preserve its geometry
# and remap its luminance to a warm tissue palette.
raw=np.array(Image.open(ROOT/"sources"/"hra-pancreas.png").convert("RGB")).astype(float)
lum=raw.mean(axis=2)
alpha=np.clip((245-lum)/12,0,1)
level=np.clip((lum-55)/115,0,1)[...,None]
col=np.array([102,46,53])+level*np.array([151,145,108])
rgba=np.dstack((col,alpha*255)).astype("uint8")
organ=Image.fromarray(rgba,"RGBA")
organ=organ.crop(organ.getbbox())
stage(organ,"pancreas",(660,385))

# Recolor the public-domain crystal structure for contrast on the dark stage.
raw=np.array(Image.open(ROOT/"sources"/"ben-mills-glucose.png").convert("RGBA")).astype(float)
rgb=raw[:,:,:3]; lum=rgb.mean(axis=2)
red=(rgb[:,:,0]>1.45*rgb[:,:,1]) & (rgb[:,:,0]>35)
base=np.array([36,100,119])+np.clip(lum/255,0,1)[...,None]*np.array([207,145,130])
base[red]=np.stack([np.minimum(255,100+rgb[:,:,0]*.65),
                     35+rgb[:,:,1]*.5,45+rgb[:,:,1]*.4],axis=2)[red]
raw[:,:,:3]=base
mol=Image.fromarray(np.clip(raw,0,255).astype("uint8"),"RGBA")
mol=mol.crop(mol.getbbox())
stage(mol,"glucose",(430,410))
