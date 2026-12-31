from pathlib import Path
import sys, math
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'portable'))
from motion import Motion
W,H=700,382;panels=[(16,76,344,366),(356,76,684,366)]
base=Image.new('RGBA',(W,H),(249,245,236,255));d=ImageDraw.Draw(base)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F=lambda n: ImageFont.truetype(font,n)
B=lambda n: ImageFont.truetype(bold,n)
d.text((W/2,20),'TigerTrail · Storybook',font=B(24),anchor='mt',fill=(83,55,42,255))
d.text((W/2,52),'Illustrated pets that chase your cursor',font=F(13),anchor='mt',fill=(126,101,78,255))
for i,(x1,y1,x2,y2) in enumerate(panels):
    col=(255,251,241,255) if i==0 else (246,242,249,255)
    outline=(232,216,189,255) if i==0 else (221,211,231,255)
    d.rounded_rectangle((x1,y1,x2,y2),radius=14,fill=col,outline=outline,width=1)
    d.text((x1+14,y1+14),'Little tiger' if i==0 else 'Black kitten',font=B(16),fill=(105,68,48,255) if i==0 else (90,79,112,255))
    for x in range(x1+26,x2-16,24):
        for y in range(y1+58,y2-18,24):d.ellipse((x,y,x+1,y+1),fill=outline)
knots=[(0,74,168),(.25,74,168),(1.1,245,155),(1.65,245,155),(2.4,226,245),(2.9,226,245),(3.75,87,232),(4.3,87,232),(5.1,115,126),(5.9,115,126),(6.55,74,168),(7.1,74,168)]
def position(t,idx):
    for a,b in zip(knots,knots[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u)
            x=a[1]+(b[1]-a[1])*u;y=a[2]+(b[2]-a[2])*u
            return ((source_width-x if idx else x)+panels[idx][0], y+panels[idx][1]-40)
    x,y=knots[-1][1:];return ((source_width-x if idx else x)+panels[idx][0],y+panels[idx][1]-40)
source_width=328
pets=['tiger_2d','kitten_2d'];m=[Motion(),Motion()]
for i,x in enumerate(m):
    x.reset(*position(0,i));x.x=panels[i][0]+(50 if i==0 else 270);x.y=panels[i][1]+210
cache={};frames=[]
def drawframe(t,nap=False):
    frame=base.copy()
    for i,model in enumerate(m):
        mx,my=position(t,i)
        if not nap:model.step(mx,my,1/24,size=112,speed=225)
        key=(pets[i],model.frame_key())
        if key not in cache:cache[key]=Image.open(root/'assets'/key[0]/(key[1]+'.png')).convert('RGBA').resize((128,128),Image.Resampling.LANCZOS)
        frame.alpha_composite(cache[key],(round(model.x-64),round(model.y-64)))
        dc=ImageDraw.Draw(frame);x,y=round(mx),round(my)
        dc.polygon([(x,y),(x+2,y+22),(x+8,y+16),(x+13,y+24),(x+16,y+22),(x+12,y+15),(x+19,y+14)],fill=(50,45,44),outline=(255,255,255),width=1)
        if nap:dc.text((panels[i][2]-15,panels[i][3]-15),'After 8 s idle',font=F(11),anchor='rs',fill=(128,103,89))
    return frame.convert('RGB')
for i in range(172):frames.append(drawframe(i/24))
for j in range(9*60):
 for i,model in enumerate(m):model.step(*position(7.1,i),1/60,size=112,speed=225)
for j in range(30):
 for i,model in enumerate(m):model.step(*position(7.1,i),1/24,size=112,speed=225)
 frames.append(drawframe(7.1,True))
frames[0].save(root/'preview'/'Storybook-2D-preview.gif',save_all=True,append_images=frames[1:],duration=42,loop=0,optimize=True,disposal=2)
frames[38].save(root/'preview'/'Storybook-2D-still.png')
