#!/usr/bin/env python3
"""Map the user's existing ChatGPT Tater sprite atlas onto TigerTrail.
No new artwork, recoloring, rotation, or modification of their ChatGPT pet.
Provide your own authorized compatible atlas in source_art/Tater-atlas.png.
The public repo includes the ready-to-use derived frames, not the source atlas.
"""
from pathlib import Path
from PIL import Image
import math,json,hashlib
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'source_art'/'Tater-atlas.png'
OUT=ROOT/'assets'/'tater'
COUNTS={'idle':12,'run':8,'pounce':8,'sleep':6}
ROWS=[6,8,8,4,5,8,6,6,6,8,8]
def decode():
 im=Image.open(SOURCE)
 assert im.mode=='RGBA' and im.size==(1536,2288)
 cells={}
 for r,n in enumerate(ROWS):
  for c in range(8):
   cell=im.crop((c*192,r*208,(c+1)*192,(r+1)*208))
   b=cell.getchannel('A').getbbox()
   if c<n or (r==0 and c==6 and b):
    assert b,(r,c);cells[r,c]=cell
   else:assert b is None,(r,c,b)
 return cells
def look(direction):
 # Motion 0=down, 2=right, 4=up, 6=left. Pet look rows are clockwise from up.
 i=(8-2*direction)%16
 return (9+i//8,i%8)
def pick(state,d,f):
    a=math.tau*f/COUNTS[state]
    if state=='run':
        if d in (1,2,3):return (1,f),0,1
        if d in (5,6,7):return (2,f),0,1
        # The sheet has lateral locomotion, not dedicated up/down running strips.
        # Use the actual downward/upward gaze pose with a gentle bouncing motion.
        return look(d),-8*max(0,math.sin(a)),1+.015*math.cos(2*a)
    if state=='idle':
        if d==0:return (0,f//2),0,1
        return look(d),-1.3*(1-math.cos(a)),1+.012*math.sin(a)
    if state=='pounce':
        # Original five-frame jumping row, sampled to fit the common eight-frame animation.
        return (4,[0,1,1,2,2,3,3,4][f]),0,1
    # Last closed-eye resting pose from original reaction row plus tiny vertical breathing.
    return (5,7),0,1+.025*math.sin(a)
def adapt(cell,yoff=0,scale_y=1):
    # Preserve full native-alpha cell and registration; resize uniformly into square.
    # A small proportional vertical breath is a render transform, not a newly drawn pose.
    h=round(126*scale_y);w=116
    image=cell.resize((w,h),Image.Resampling.LANCZOS)
    out=Image.new('RGBA',(144,144))
    x=(144-w)//2;y=135-h+round(yoff)
    assert y>=0 and y+h<=144,(y,h)
    out.alpha_composite(image,(x,y))
    return out
def main():
    OUT.mkdir(parents=True,exist_ok=True);cells=decode();mapping={}
    for state,n in COUNTS.items():
        for d in range(8):
            for f in range(n):
                pair,dy,sy=pick(state,d,f)
                key=f'{state}_{d}_{f:02}'
                im=adapt(cells[pair],dy,sy)
                im.save(OUT/(key+'.png'),optimize=True)
                mapping[key]={'row':pair[0],'column':pair[1],'offset_y':dy,'scale_y':sy}
    (OUT/'manifest.json').write_text(json.dumps({'size':144,'directions':8,'states':COUNTS,'style':'original_tater_atlas','source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'note':'Original lateral running and jumping frames; directional look poses with gentle bob when moving vertically. Napping uses a closed-eye resting pose. Sprite art unchanged.','frames':mapping},indent=2))
    print('Adapted 272 Tater cells from exact source atlas')
if __name__=='__main__':main()
