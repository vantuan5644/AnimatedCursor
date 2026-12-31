from pathlib import Path
import sys, math
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'portable'))
from motion import Motion
species=sys.argv[1] if len(sys.argv)>1 else "tiger"
asset_folder=root/"assets"/species if species in ("kitten","tater") else root/"assets"
W,H=640,360
bg=Image.new('RGBA',(W,H),(247,242,232,255));d=ImageDraw.Draw(bg)
# A calm simulated desktop, with a small cursor and no UI obstruction.
for x in range(20,W,28):
    for y in range(16,H,28):d.ellipse((x,y,x+1,y+1),fill=(223,222,209,255))
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.rounded_rectangle((16,12,207,55),radius=14,fill=(255,252,245,255))
d.text((30,19),'TigerTrail',font=ImageFont.truetype(bold,19),fill=(68,48,34,255))
d.text((30,42),'Your original Tater' if species=='tater' else ('Black kitten companion' if species=='kitten' else 'Tiger companion'),font=ImageFont.truetype(font,10),anchor='lm',fill=(126,98,62,255))
def pos(t):
    # eased movements separated by pauses, returning to start
    knots=[(0,120,140),(.4,120,140),(1.5,510,125),(1.9,510,125),(2.85,465,270),(3.5,465,270),(4.6,170,270),(5.2,170,270),(6.4,120,140),(7.4,120,140)]
    for a,b in zip(knots,knots[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u)
            return (a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u)
    return knots[-1][1:]
m=Motion();m.reset(*pos(0));m.x=88;m.y=200
frames=[];cache={}
for i in range(178):
    t=i/24;mx,my=pos(t);m.step(mx,my,1/24,size=100,speed=260)
    key=m.frame_key()
    if key not in cache:cache[key]=Image.open(asset_folder/(key+'.png')).convert('RGBA').resize((112,112),Image.Resampling.LANCZOS)
    frame=bg.copy();frame.alpha_composite(cache[key],(round(m.x-56),round(m.y-56)))
    dc=ImageDraw.Draw(frame);x,y=round(mx),round(my)
    points=[(x,y),(x+2,y+23),(x+8,y+17),(x+13,y+26),(x+17,y+24),(x+12,y+15),(x+20,y+14)]
    dc.polygon(points,fill=(31,29,28),outline=(255,255,255),width=2)
    dc.text((W-16,H-14), 'Pounce · run · blink · nap',font=ImageFont.truetype(font,13),fill=(126,98,62),anchor='rs')
    frames.append(frame.convert('RGB'))
frames[0].save(root/'preview'/('Tater-preview.gif' if species=='tater' else ('KittenTrail-preview.gif' if species=='kitten' else 'TigerTrail-preview.gif')),save_all=True,append_images=frames[1:],duration=42,loop=0,optimize=True,disposal=2)
frames[25].save(root/'preview'/('Tater-still.png' if species=='tater' else ('KittenTrail-still.png' if species=='kitten' else 'TigerTrail-still.png')))
