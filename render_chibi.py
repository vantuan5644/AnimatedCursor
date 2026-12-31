#!/usr/bin/env python3
"""Original chibi feline animation cells: plush proportions, oversized face, short rounded muzzle.
The SVG assets are drawn from custom paths, not traced from the reference.
Requires CairoSVG and Pillow only to regenerate PNGs.
"""
import math, json, io, sys
from pathlib import Path
from PIL import Image
import cairosvg
ROOT=Path(__file__).resolve().parent
COUNTS={'idle':12,'run':8,'pounce':8,'sleep':6}
PALETTES={
 'tiger':dict(ink='#5c3932',body='#ffae59',head='#ffc16c',light='#ffdf9d',shade='#df8548',cream='#fff6df',accent='#ee927b',inner='#f0b1a3',stripe='#96553b',eye='#462537',shine='#fffdf4'),
 'kitten':dict(ink='#292536',body='#4c465f',head='#57516c',light='#9a94ad',shade='#373347',cream='#d5cada',accent='#e9a3b4',inner='#d89db1',stripe='#49445b',eye='#31263b',shine='#fff8e6'),
}
def svg(pet, state, frame, direction, press=None, reaction=None):
    n=COUNTS[state];t=frame/n;a=math.tau*t;c=PALETTES[pet];cat=pet=='kitten'
    run=state=='run';pounce=state=='pounce';sleep=state=='sleep'
    bounce=(-5.5*(1-math.cos(2*a))/2 if run else -1.1*math.sin(a))
    if pounce:bounce=-15*math.sin(math.pi*t)
    if sleep:bounce=3-1.2*math.sin(a)
    stride=math.sin(a) if run else 0
    blink=(press is not None and press[0][2] >= .8) or sleep or (state=='idle' and frame in (6,7))
    parts=[]
    def add(x):parts.append(x)
    def path(d,fill='none',stroke=None,w=2.6,extra=''):
        add(f'<path d="{d}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    def e(x,y,rx,ry,color,stroke=None,w=2.6,extra=''):
        add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{color}" stroke="{stroke or "none"}" stroke-width="{w}" {extra}/>')
    def line(d,color,w=2.4):
        path(d,stroke=color,w=w)
    def group(transform):add(f'<g transform="{transform}">')
    def end():add('</g>')
    def star(x,y,r,fill='#e8b96a'):
        path(f'M{x},{y-r} Q{x+.15*r},{y-.15*r} {x+r},{y} Q{x+.15*r},{y+.15*r} {x},{y+r} Q{x-.15*r},{y+.15*r} {x-r},{y} Q{x-.15*r},{y-.15*r} {x},{y-r}Z',fill)
    # elliptical ambient ground shadow, stays in place while pet hops
    e(72,113,40 if direction not in (0,4) else 29,6,'#a58b77',None,0,'opacity=".15"')
    e(72,112,30 if direction not in (0,4) else 21,3.4,'#93745e',None,0,'opacity=".10"')
    # Entire animal held in the same reference cell. Shape animation keeps shadow static.
    if direction in (5,6,7):group('translate(144 0) scale(-1 1)')
    else:group('translate(0 0)')
    if direction in (0,4):
        view='front' if direction==0 else 'back'
        rotate=0
    else:
        view='rear3' if direction in (3,5) else ('front3' if direction in (1,7) else 'side')
        rotate=-19 if view=='rear3' else (13 if view=='front3' else 0)
    squash=(1+.075*math.cos(2*a)) if run else (1-.07*math.sin(math.pi*t) if pounce else (1-.085 if sleep else 1+.014*math.sin(a)))
    stretch=(1+.05*math.sin(math.pi*t)) if pounce else 1+(1-squash)*.5
    group(f'translate(0 {bounce:.3f}) rotate({rotate} 72 82) translate(72 106) scale({stretch:.4f} {squash:.4f}) translate(-72 -106)')
    # Helpers provide little rounded ink-stroked paws and bright faces.
    def paw(x,y,dx=0,lift=0,far=False):
        x+=dx;y-=lift
        fill=c['shade'] if far else (c['cream'] if not cat else c['body'])
        e(x,y,9.2,6.7,fill,c['ink'],2.4)
        if not far:
            line(f'M{x-2.6},{y+1.6} l.4,2.2 M{x+2.5},{y+1.6} l-.3,2.2',c['ink'],1.2)
    def eye(x,y,scale=1):
        if blink:
            line(f'M{x-5*scale},{y} q{5*scale},{-3.2*scale} {10*scale},0',c['ink'],2.2)
        elif cat:
            e(x,y,6.6*scale,8.0*scale,'#f6d790',c['ink'],1.6)
            e(x+.6*scale,y+.2*scale,4.0*scale,5.3*scale,c['eye'])
            e(x-2.0*scale,y-3.2*scale,2.2*scale,2.2*scale,c['shine'])
            e(x+2.3*scale,y+2.8*scale,1.0*scale,1.0*scale,c['shine'])
        else:
            e(x,y,5.6*scale,7.3*scale,c['eye'])
            e(x-1.8*scale,y-3.1*scale,2.1*scale,2.3*scale,c['shine'])
            e(x+2.4*scale,y+2.6*scale,.9*scale,1.0*scale,c['shine'])
    def blush(x,y,scale=1):
        e(x,y,5.8*scale,3.0*scale,c['accent'],None,0,'opacity=".68"')

    def ear(x,y,mirror=1):
        group(f'translate({x} {y}) scale({mirror} 1)')
        if cat:
            path('M-11,10 Q-13,-5 -12,-24 Q-11,-28 -5,-23 Q10,-12 18,6 L15,14 Z',c['head'],c['ink'])
            path('M-7,4 L-7,-18 Q2,-13 12,4 Z',c['inner'])
            line('M-11,-22 Q-10,-25 -7,-22',c['light'],1.3)
        else:
            path('M-14,10 Q-20,-3 -11,-14 Q-3,-21 11,-14 Q22,-7 13,10 Z',c['head'],c['ink'])
            e(-1,-3,8.3,7.3,c['inner'],c['ink'],1.1)
            line('M-10,-6 Q-6,-12 -2,-11',c['light'],1.5)
        end()
    def stripe_side():
        # organic tapered stripe marks, separate from the graphic silhouette
        path('M46,63 Q54,59 59,62 Q57,73 50,83 Q52,72 46,63 Z',c['stripe'])
        path('M64,61 Q71,58 75,62 Q74,79 64,90 Q66,77 64,61 Z',c['stripe'])
        path('M81,64 Q89,64 93,69 Q88,81 82,84 Q84,73 81,64 Z',c['stripe'])
    def tail_path(d):
        line(d,c['ink'],18 if cat else 20)
        line(d,c['body'],13.4 if cat else 15.2)
        if not cat:
            path(d,stroke=c['stripe'],w=13.0,extra='stroke-dasharray="5 17" stroke-dashoffset="8"')
    def face_front(is_back=False):
        # Front view: tail appears off one shoulder. Back: body/tail seen from above.
        ty=60+5*math.sin(a*.9)
        td=f'M90,89 Q110,88 112,69 Q111,{ty-8:.2f} 104,{ty-10:.2f}' if not is_back else f'M76,86 Q83,112 106,108 Q118,104 114,{94+5*math.sin(a):.2f}'
        if press:
            (reach, lift, spread, dip, swing), leg = press
            td = f'M90,89 Q{114+10*swing},88 {112+8*swing},69 Q111,{52-14*swing} {104-15*swing},{50-7*swing}'
        if not is_back:tail_path(td)
        # body behind head
        path('M49,79 Q51,68 72,67 Q94,67 96,81 Q103,96 91,105 Q72,115 50,105 Q41,97 49,79 Z',c['body'],c['ink'])
        if not cat:
            path('M58,88 Q72,81 86,88 Q96,95 87,104 Q72,110 57,103 Z',c['cream'])
            path('M46,78 Q48,70 56,68 L61,79 Q55,82 48,85 Z',c['stripe'])
            path('M96,77 Q94,70 87,68 L81,79 Q90,82 97,85 Z',c['stripe'])
        else:path('M60,94 Q72,88 83,93 Q88,99 83,104 Q71,109 62,104 Z',c['light'],extra='opacity=".42"')
        if reaction and (reaction.both or reaction.alternate):
            add(f'<g transform="translate(144 0) scale(-1 1)">{leg}</g>')
        else:
            paw(55,105,0,4*max(0,stride),False)
        if press:
            if reaction and reaction.alternate:
                paw(89,105)
            else:
                add(leg)
            angle = reaction.angle if reaction else 5*reach-6*lift
            group(f'translate({3*reach} {dip}) rotate({angle} 72 {76 if reaction else 86})')
        else:
            paw(89,105,0,4*max(0,-stride),False)
        # head silhouette and ears
        ear(44,40,-1);ear(100,40,1)
        head='M34,53 Q32,37 48,31 Q70,23 96,31 Q116,37 116,55 Q123,76 108,89 Q96,102 72,102 Q45,102 32,89 Q20,74 34,53 Z'
        path(head,c['head'],c['ink'])
        path('M42,58 Q49,43 66,41 Q76,39 82,42 Q57,42 48,57 Q43,66 41,73 Q39,67 42,58 Z',c['light'],extra='opacity=".48"')
        if not cat:
            path('M64,38 Q70,36 73,37 L73,54 Q67,49 64,38 Z',c['stripe'])
            path('M53,39 Q59,37 61,37 L65,48 Q60,47 53,39 Z',c['stripe'])
            path('M81,37 Q87,38 91,41 Q86,48 81,51 Z',c['stripe'])
            path('M36,62 Q47,62 52,68 Q43,71 36,66 Z M35,74 Q46,75 52,80 Q43,83 38,79 Z',c['stripe'])
            path('M109,62 Q98,62 93,68 Q101,71 109,66 Z M110,74 Q99,75 93,80 Q102,83 107,79 Z',c['stripe'])
        if not is_back:
            if cat:
                path('M57,82 Q72,76 87,82 Q88,89 81,92 Q72,94 63,92 Q56,88 57,82 Z',c['light'],extra='opacity=".20"')
            else:
                path('M49,81 Q59,74 72,78 Q85,74 95,81 Q97,91 87,96 Q72,102 57,96 Q47,91 49,81 Z',c['cream'])
            eye(53,64,1.24);eye(91,64,1.24)
            blush(40,74);blush(104,74)
            path('M68.5,78 Q72,75.5 75.5,78 Q75,81 72,82.5 Q69,81 68.5,78 Z',c['inner'] if cat else c['stripe'],c['ink'],1.25)
            line('M72,82.5 Q70.5,87 67,86 M72,82.5 Q73.5,87 77,86',c['ink'],1.65)

        else:
            if cat:path('M53,45 Q71,36 88,43 Q81,44 72,45 Q57,47 53,54 Z',c['light'],extra='opacity=".55"')
            tail_path(td)

        if press: end()

    def face_side():
        # Compact feline stance: head wider than torso, very short little paws.
        lift1=max(0,stride)*5;lift2=max(0,-stride)*5
        step=stride*5
        if pounce: step=7*math.sin(math.pi*t);lift1=4;lift2=2
        # Short, thick, fluffy tail curls back over rump.
        ey=54+4*math.sin(a*.7); ex=21+2.5*math.cos(a)
        td=f'M47,85 Q26,88 17,73 Q8,60 {ex:.2f},{ey:.2f} Q30,{ey-2:.2f} 29,{ey+6:.2f}'
        if sleep: td='M45,92 Q30,104 17,99 Q8,95 17,87'
        tail_path(td)
        paw(46,101,-step,lift2,True);paw(78,101,step,lift1,True)
        body='M34,84 Q30,70 44,62 Q56,55 72,63 Q86,66 90,82 Q92,96 78,105 Q52,113 40,103 Q31,97 34,84 Z'
        path(body,c['body'],c['ink'],3.0)
        path('M38,78 Q41,67 53,65 Q64,62 72,65 Q52,67 47,79 Z',c['light'],extra='opacity=".58"')
        if not cat:
            path('M43,65 Q50,61 56,62 Q53,73 45,81 Q47,73 43,65 Z M60,62 Q67,61 73,65 Q71,75 64,83 Q65,71 60,62 Z',c['stripe'])
            path('M44,91 Q58,100 76,94 Q82,101 73,107 Q55,111 46,104 Z',c['cream'])
        else:path('M45,91 Q58,100 78,94 Q69,106 50,103 Z',c['light'],extra='opacity=".28"')
        paw(43,107,step,lift1);paw(79,107,-step,lift2)
        # Big feline ears emerging from wide circular skull. Rounded muzzle is tucked in.
        ear(75,37,-1);ear(112,37,1)
        head='M60,54 Q58,38 74,31 Q93,22 112,31 Q132,39 133,58 Q141,75 128,88 Q115,103 93,99 Q73,97 61,84 Q52,72 60,54 Z'
        path(head,c['head'],c['ink'],3.1)
        path('M64,50 Q70,35 88,33 Q102,29 111,34 Q87,34 77,47 Q71,54 68,63 Q64,59 64,50 Z',c['light'],extra='opacity=".55"')
        if not cat:
            path('M83,29 Q90,27 96,28 L93,45 Q86,41 83,29 Z M101,28 Q108,29 112,32 L105,44 Q101,39 101,28 Z M57,58 Q70,57 79,64 Q71,68 58,65 Z M57,73 Q71,72 80,79 Q71,83 63,80 Z',c['stripe'])
        if view!='rear3':
            # Rounded cheeks and short snub nose at the edge of the face, no pointed snout.
            if cat:
                path('M113,82 Q121,77 129,78 Q134,81 131,86 Q124,92 116,90 Q112,87 113,82 Z',c['light'],extra='opacity=".23"')
            else:
                path('M107,83 Q113,76 124,77 Q132,77 133,82 Q129,91 116,92 Q110,91 107,83 Z',c['cream'])
            eye(104,63,1.33)
            if view=='front3':eye(124,63,.87)
            blush(90,79,1.15)
            path('M126,76 Q129,74 132,76 Q131,79 129,80 Q127,79 126,76 Z',c['inner'] if cat else c['stripe'],c['ink'],1.25)
            line('M129,80 Q128,84 124,84',c['ink'],1.8)
        else:
            if cat:path('M67,48 Q84,31 106,35 Q90,38 79,52 Q71,62 67,64 Z',c['light'],extra='opacity=".48"')
            else:path('M86,30 Q95,27 104,30 L100,44 Q93,41 86,30 Z',c['stripe'])
    face_front(view=='back') if view in ('front','back') else face_side()
    end();end()
    # Artful but tiny restrained motion accents, kept in the 144px square.
    if pounce and .20<t<.8:
        f=math.sin(math.pi*t)
        star(20,24,4.7*f,'#e7a55c');star(126,23,3.3*f,'#f1c883')
    if sleep:
        opacity=.60+.25*math.sin(a)
        # two gently floating hand-inked z shapes (paths, not system font).
        y=24-3*math.sin(a);group(f'translate(0 {y:.3f})')
        path('M107,0 L115,0 L107,8 L115,8',stroke=c['stripe'],w=2.0,extra=f'opacity="{opacity:.3f}"')
        path('M119,-6 L124,-6 L119,-1 L124,-1',stroke=c['stripe'],w=1.5,extra=f'opacity="{opacity:.3f}"')
        end()
    return '<svg xmlns="http://www.w3.org/2000/svg" width="144" height="144" viewBox="0 0 144 144"><g transform="translate(72 72) scale(.80) translate(-72 -72)">'+''.join(parts)+'</g></svg>'
def render(pet,state,f,d):
    data=cairosvg.svg2png(bytestring=svg(pet,state,f,d).encode(),output_width=288,output_height=288)
    return Image.open(io.BytesIO(data)).convert('RGBA').resize((144,144),Image.Resampling.LANCZOS)
def generate(pet):
    folder=ROOT/'assets'/f'{pet}_chibi';folder.mkdir(parents=True,exist_ok=True)
    for state,n in COUNTS.items():
        for d in range(8):
            for f in range(n):
                render(pet,state,f,d).save(folder/f'{state}_{d}_{f:02}.png',optimize=True)
        print(pet,state,n*8,flush=True)
    (folder/'manifest.json').write_text(json.dumps({'size':144,'directions':8,'states':COUNTS,'fps':{'idle':6,'run':14,'pounce':20,'sleep':3},'style':'chibi'},indent=2))
if __name__=='__main__':
    for pet in ('tiger','kitten'):generate(pet)
