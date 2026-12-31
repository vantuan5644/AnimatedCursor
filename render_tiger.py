#!/usr/bin/env python3
"""Original toy tiger sprite renderer; ray-traced ellipsoids, no imported art."""
import math, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
N=144; HI=2; R=N*HI
ORANGE=np.array([245,143,52.]); DARK=np.array([86,49,39.]); CREAM=np.array([255,226,174.])
PINK=np.array([240,143,131.]); BLACK=np.array([51,33,31.]); WHITE=np.array([255,250,234.])
# orthographic camera, above and slightly in front; each ray travels toward the model
cam=np.array([0.,-0.64,0.768]); cam/=np.linalg.norm(cam)
right=np.array([1.,0.,0.]); up=np.cross(cam,right)
grid=(np.arange(R)+.5)/R*2-1
X,Y=np.meshgrid(grid,-grid)
BASE=right[None,None,:]*(X[...,None]*2.20)+up[None,None,:]*(Y[...,None]*2.20)+np.array([0,0,.63])
ORIGIN=BASE+cam*8; D=-cam
LIGHT=np.array([-0.55,-0.65,1.0]); LIGHT/=np.linalg.norm(LIGHT)
HALF=(LIGHT+cam); HALF/=np.linalg.norm(HALF)
def rotation(z):
 c,s=np.cos(z),np.sin(z);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def orient_y(v):
    y=np.array(v);y=y/np.linalg.norm(y);x=np.cross(y,[0,0,1.])
    if np.linalg.norm(x)<1e-5:x=np.array([1.,0.,0.])
    x=x/np.linalg.norm(x);z=np.cross(x,y)
    return np.stack([x,y,z],axis=1)
def scene(state,t,press=None,reaction=None):
    a=2*math.pi*t; run=state=='run'; hop=state=='pounce'; sleep=state=='sleep'
    bob=(.09*(1-math.cos(2*a)) if run else .025*math.sin(a))
    if press:
        reach, arc, spread, dip, _ = press
        bob = -dip * .025
    if hop:bob=.45*math.sin(math.pi*t)
    if sleep:bob=-.16
    s=[]
    def ell(c,r,col,mat='',o=None):s.append((np.array(c,float),np.array(r,float),np.array(col,float),mat,np.eye(3) if o is None else o))
    # Tail: broad striped curve, tip gently swings; segment rings are deliberately irregular.
    pts=[]
    for i in range(10):
        u=i/9
        x=.32*math.sin(u*2.7+a*.45)*u
        y=.75+.93*u
        z=.67+bob+.46*math.sin(u*math.pi*.83)
        pts.append(np.array([x,y,z]))
    for i in range(9):
        v=pts[i+1]-pts[i]; q=(pts[i]+pts[i+1])/2;rad=.135-.045*i/9
        ell(q,(rad,np.linalg.norm(v)*.78,rad),DARK if i in (2,5,8) else ORANGE,'',orient_y(v))
    ell(pts[-1],(.09,.09,.09),DARK)
    # Legs and chunky cream-tipped paws
    for i,(x,y) in enumerate([(-.37,-.4),(.37,-.4),(-.37,.42),(.37,.42)]):
        alt=1 if i in (0,3) else -1
        stride=.28*math.sin(a)*alt if run else 0
        lift=.19*max(0.,math.sin(a)*alt) if run else 0
        if hop: stride=(-.38 if y<0 else .26)*math.sin(math.pi*t);lift=bob*.55
        if sleep: y*=.82; x*=1.1
        hip=np.array([x,y,.62+bob]); paw=np.array([x,y+stride,.15+lift+bob*.25])
        if sleep: hip[2]=.37;paw[2]=.13
        active_paw = press and (reaction.moves(i) if reaction else i == 1)
        if active_paw:
            # Reach toward the camera, raising the wrist before planting it.
            side = 1 if i == 1 else -1
            sweep = reaction.sweep / 33 if reaction else 0
            paw[0] += (.61*side-x)*reach + side*(.26*arc+sweep)
            paw[1] += (-1.37-y)*reach - .43*arc
            paw[2] = .14 + .38*arc - .03*spread
        v=hip-paw
        ell((hip+paw)/2,(.16,np.linalg.norm(v)*.60,.15),ORANGE,'leg',orient_y(v))
        if active_paw:
            ell(paw,(.22+.04*spread,.28,.14-.03*spread),CREAM,'paw')
            for toe in (-1,0,1):
                ell(paw+[toe*(.13+.03*spread),-.20,.01],(.106,.117,.10),CREAM)
        else: ell(paw,(.205,.28,.14),CREAM,'paw')
        for dx in [-.075,.075]:ell((paw[0]+dx,paw[1]-.20,paw[2]+.025),(.018,.026,.024),DARK)
    # Body, big pear-shaped head and bib
    ell((0,.16,.63+bob),(.53,.83,.51),ORANGE,'body')
    ell((0,-.39,.62+bob),(.40,.38,.39),CREAM)
    hy=-.74-(.13*math.sin(math.pi*t) if hop else 0); hz=1.00+bob-(.23 if sleep else 0)
    head_start = len(s)
    ell((0,hy,hz),(.65,.61,.58),ORANGE,'head')
    # Round ears rather than cat points
    for x in [-.47,.47]:
        ell((x,hy+.06,hz+.44),(.25,.18,.24),ORANGE,'ear')
        ell((x,hy-.09,hz+.45),(.16,.07,.16),DARK)
        ell((x,hy-.135,hz+.45),(.112,.045,.115),PINK)
    # ivory cheeks and muzzle, subtle blush
    for x in [-.22,.22]:
        ell((x,hy-.466,hz-.185),(.28,.185,.225),CREAM)
        ell((x*1.7,hy-.431,hz-.065),(.10,.052,.065),PINK)
    ell((0,hy-.59,hz-.27),(.19,.115,.105),CREAM)
    blink=(press is not None and spread >= .8) or sleep or (state=='idle' and .49<t<.70)
    for x in [-.25,.25]:
        ey=hy-.515;ez=hz+.045
        ell((x,ey,ez),(.115,.079,.028 if blink else .137),DARK)
        if not blink:
            ell((x-.028,ey-.071,ez+.048),(.036,.027,.038),WHITE)
            ell((x+.029,ey-.073,ez-.034),(.014,.013,.014),CREAM)
    ell((0,hy-.635,hz-.135),(.115,.062,.072),PINK)
    ell((0,hy-.683,hz-.116),(.037,.018,.014),WHITE)
    for x in [-.084,.084]:ell((x,hy-.626,hz-.245),(.073,.027,.026),DARK)
    if reaction:
        reaction.tilt_head(s, head_start, hy, hz)
    return s
def material(name,q,col):
    x,y,z=np.moveaxis(q,-1,0); stripe=np.zeros_like(x,dtype=bool)
    if name=='body':
        # tapered dark bands wrap down sides and across the back, leave cream belly
        stripe=(np.abs(np.sin((y+.07)*10.5+1.6*np.abs(x)+.55*z))<.30)&(z>-.40+.14*np.abs(y))&(np.abs(y)<.89)
    elif name=='head':
        top=(z>.25)&(y<.6)&(y>-.78)
        stripe=top&((np.abs(x)<.065)|((np.abs(np.abs(x)-.29-.15*y)<.065)&(z>.37)))
        cheek=(np.abs(x)>.66)&(z<.34)&(z>-.36)&(y<.35)
        stripe|=cheek&((np.abs(z-.19-.19*y)<.078)|(np.abs(z+.12-.14*y)<.07))
    elif name=='ear':stripe=(y>.4)&(z>.15)
    elif name=='leg':stripe=(np.abs(y-.22)<.14)&(z>.0)
    colors=np.broadcast_to(col,q.shape).copy()
    colors[stripe]=DARK
    if name=='body':
        belly=(z<-.60)&(y<.65);colors[belly]=CREAM
    return colors
def render(state,t,direction,species="tiger",press=None,reaction=None):
    from kitten_scene import kitten_scene
    # theta 0 = down; positive angle rotates local forward (-Y) toward right
    theta=direction*math.pi/4
    rot=rotation(theta)
    depth=np.full((R,R),np.inf)
    rgb=np.zeros((R,R,3),dtype=np.float64)
    alpha=np.zeros((R,R),dtype=np.float64)
    for center,radii,col,mat,ori in (kitten_scene(state,t,orient_y,press,reaction) if species=="kitten" else scene(state,t,press,reaction)):
        center=rot@center;ori=rot@ori
        rel=(ORIGIN-center)@ori/radii; dire=(D@ori)/radii
        aa=np.dot(dire,dire); bb=2*np.sum(rel*dire,axis=-1); cc=np.sum(rel*rel,axis=-1)-1
        disc=bb*bb-4*aa*cc
        u=(-bb-np.sqrt(np.maximum(0,disc)))/(2*aa)
        mask=(disc>=0)&(u>0)&(u<depth)
        if not mask.any():continue
        q=rel[mask]+u[mask,None]*dire
        n=(q/radii)@ori.T;n/=np.linalg.norm(n,axis=-1)[:,None]
        direct=np.maximum(0,n@LIGHT)
        fill=np.maximum(0,n[:,0]*.55+n[:,2]*.65)
        spec=np.maximum(0,n@HALF)**27
        shading=.57+.35*direct+.08*fill
        pix=material(mat,q,col)*shading[:,None]+spec[:,None]*32
        # warm bounce, slight rim light
        pix+=np.maximum(0,n[:,2])[:,None]*np.array([9,6,1])
        rgb[mask]=np.clip(pix,0,255);alpha[mask]=255
        depth[mask]=u[mask]
    # tiny translucent contact shadow cast onto the floor, not a big opaque background.
    ground=BASE+D*((-BASE[...,2]/D[2])[...,None])
    local=ground@rot
    shadow=np.exp(-((local[...,0]/.66)**2+(local[...,1]/1.0)**2)*2)*56
    un=alpha==0;alpha[un]=shadow[un];rgb[un]=[55,35,29]
    im=Image.fromarray(np.dstack([rgb,alpha]).astype('uint8'),'RGBA')
    return im.resize((N,N),Image.Resampling.LANCZOS)
def main():
    species=sys.argv[1] if len(sys.argv)>1 else 'tiger'
    if species not in ('tiger','kitten'):raise SystemExit('species: tiger or kitten')
    output=ASSETS/'kitten' if species=='kitten' else ASSETS
    output.mkdir(exist_ok=True)
    counts={'idle':12,'run':8,'pounce':8,'sleep':6}
    for state,n in counts.items():
        for d in range(8):
            for f in range(n):
                im=render(state,f/n,d,species)
                im.save(output/f'{state}_{d}_{f:02}.png',optimize=True)
        print(state,n*8,flush=True)
    (output/'manifest.json').write_text(json.dumps({'size':N,'directions':8,'states':counts,'fps':{'idle':6,'run':14,'pounce':20,'sleep':3}},indent=2))
if __name__=='__main__':main()
