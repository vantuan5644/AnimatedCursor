#!/usr/bin/env python3
"""Original 2D animation cells. Pens, flat watercolor-like colors and ink contours.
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
 'tiger':dict(ink='#694232',body='#eda257',head='#f6b464',light='#fbda9c',shade='#cf763d',cream='#fff2d4',accent='#df855d',inner='#eaac95',stripe='#85533f',eye='#492d2d',shine='#fff8e5'),
 'kitten':dict(ink='#2e2938',body='#514e62',head='#605c71',light='#928da1',shade='#424053',cream='#c8bdcf',accent='#da9bac',inner='#bf8c9a',stripe='#514e64',eye='#403443',shine='#fff5de'),
}
def svg(pet, state, frame, direction, press=None, reaction=None):
    n=COUNTS[state];t=frame/n;a=math.tau*t;c=PALETTES[pet];cat=pet=='kitten'
    run=state=='run';pounce=state=='pounce';sleep=state=='sleep'
    bounce=(-4.8*(1-math.cos(2*a))/2 if run else -1.1*math.sin(a))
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
    squash=(1+.055*math.cos(2*a)) if run else (1-.07*math.sin(math.pi*t) if pounce else (1-.055 if sleep else 1+.014*math.sin(a)))
    stretch=(1+.05*math.sin(math.pi*t)) if pounce else 1+(1-squash)*.5
    group(f'translate(0 {bounce:.3f}) rotate({rotate} 72 82) translate(72 106) scale({stretch:.4f} {squash:.4f}) translate(-72 -106)')
    # Helpers provide little rounded ink-stroked paws and bright faces.
    def paw(x,y,dx=0,lift=0,far=False):
        x+=dx;y-=lift
        fill=c['shade'] if far else (c['cream'] if not cat else c['body'])
        e(x,y,8.4,5.8,fill,c['ink'],2.1)
        if not far:
            line(f'M{x-2.6},{y+1.6} l.4,2.2 M{x+2.5},{y+1.6} l-.3,2.2',c['ink'],1.2)
    def eye(x,y,scale=1):
        if blink:
            line(f'M{x-5*scale},{y} q{5*scale},{-3.2*scale} {10*scale},0',c['ink'],2.2)
        elif cat:
            e(x,y,5.6*scale,7.0*scale,'#f1cd75',c['ink'],1.4)
            e(x+.8*scale,y+.2*scale,3.0*scale,5.0*scale,c['eye'])
            e(x-1.2*scale,y-2.5*scale,1.6*scale,1.6*scale,c['shine'])
        else:
            e(x,y,4.6*scale,6.2*scale,c['eye'])
            e(x-1.3*scale,y-2.5*scale,1.6*scale,1.8*scale,c['shine'])
    def blush(x,y,scale=1):
        e(x,y,4.7*scale,2.2*scale,c['accent'],None,0,'opacity=".68"')

    def ear(x,y,mirror=1):
        group(f'translate({x} {y}) scale({mirror} 1)')
        if cat:
            path('M-8,11 Q-10,-2 -8,-17 Q-6,-20 0,-15 Q9,-7 14,4 L12,12 Z',c['head'],c['ink'])
            path('M-4,3 L-4,-11 Q1,-8 8,3 Z',c['inner'])
            line('M-7,-15 Q-6,-17 -4,-15',c['light'],1.3)
        else:
            path('M-12,8 Q-16,-2 -9,-10 Q-2,-18 9,-10 Q17,-4 10,9 Z',c['head'],c['ink'])
            e(-1,-2,6.7,6,c['inner'],c['ink'],1.1)
            line('M-10,-6 Q-6,-12 -2,-11',c['light'],1.5)
        end()
    def stripe_side():
        # organic tapered stripe marks, separate from the graphic silhouette
        path('M46,63 Q54,59 59,62 Q57,73 50,83 Q52,72 46,63 Z',c['stripe'])
        path('M64,61 Q71,58 75,62 Q74,79 64,90 Q66,77 64,61 Z',c['stripe'])
        path('M81,64 Q89,64 93,69 Q88,81 82,84 Q84,73 81,64 Z',c['stripe'])
    def tail_path(d):
        line(d,c['ink'],12 if cat else 15)
        line(d,c['body'],8.2 if cat else 10.6)
        if not cat:
            path(d,stroke=c['stripe'],w=9.5,extra='stroke-dasharray="4 15" stroke-dashoffset="8"')
    def face_front(is_back=False):
        # Front view: tail appears off one shoulder. Back: body/tail seen from above.
        ty=60+5*math.sin(a*.9)
        td=f'M90,89 Q110,88 112,69 Q111,{ty-8:.2f} 104,{ty-10:.2f}' if not is_back else f'M76,86 Q83,112 106,108 Q118,104 114,{94+5*math.sin(a):.2f}'
        if press:
            (reach, lift, spread, dip, swing), leg = press
            td = f'M90,89 Q{114+10*swing},88 {112+8*swing},69 Q111,{52-14*swing} {104-15*swing},{50-7*swing}'
        if not is_back:tail_path(td)
        # body behind head
        path('M47,77 Q48,63 70,62 Q94,61 99,77 Q107,99 92,106 Q71,115 48,104 Q39,98 47,77 Z',c['body'],c['ink'])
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
        ear(45,47,-1);ear(99,47,1)
        head='M39,54 Q35,45 48,39 Q69,30 91,37 Q108,40 110,56 Q114,76 102,87 Q91,99 72,99 Q48,99 38,86 Q30,73 39,54 Z'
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
                path('M58,81 Q72,76 86,81 Q88,88 81,90 Q72,93 63,90 Q56,87 58,81 Z',c['light'],extra='opacity=".22"')
            else:
                path('M51,79 Q60,73 72,77 Q84,73 93,79 Q95,87 86,93 Q72,97 58,93 Q49,88 51,79 Z',c['cream'])
            eye(57,67,1.05);eye(87,67,1.05)
            blush(46,76);blush(98,76)
            path('M68.5,78 Q72,75.5 75.5,78 Q75,81 72,82.5 Q69,81 68.5,78 Z',c['inner'] if cat else c['stripe'],c['ink'],1.25)
            line('M72,82.5 Q70.5,87 67,86 M72,82.5 Q73.5,87 77,86',c['ink'],1.65)

        else:
            if cat:path('M53,45 Q71,36 88,43 Q81,44 72,45 Q57,47 53,54 Z',c['light'],extra='opacity=".55"')
            tail_path(td)

        if press: end()

    def face_side():
        near_back=42;near_front=92
        lift1=max(0,stride)*7;lift2=max(0,-stride)*7
        step=stride*7
        if pounce: step=11*math.sin(math.pi*t);lift1=5;lift2=3
        # Tail inked silhouette with wag: curl above the body, not a detached sprite
        end_y=47+7*math.sin(a*.75);tx=22+4*math.cos(a)
        td=f'M45,83 Q26,85 15,68 Q7,{end_y+2:.1f} {tx:.1f},{end_y:.1f} Q28,{end_y-4:.1f} 29,{end_y+4:.1f}'
        if sleep:td=f'M45,92 Q27,105 14,99 Q8,92 17,87'
        tail_path(td)

        paw(50,99,-step,lift2,True);paw(86,99,step,lift1,True)
        body='M34,81 Q31,66 48,60 Q66,53 84,59 Q99,64 101,81 Q101,99 84,105 Q57,114 39,100 Q31,92 34,81 Z'
        path(body,c['body'],c['ink'])
        path('M38,78 Q41,65 58,63 Q75,60 83,63 Q54,65 48,79 Z',c['light'],extra='opacity=".55"')
        if not cat:
            stripe_side();path('M52,92 Q65,100 87,95 Q92,104 82,107 Q61,111 47,101 Z',c['cream'])
        else:path('M51,91 Q66,101 84,96 Q76,106 56,104 Z',c['light'],extra='opacity=".22"')
        paw(near_back,106,step,lift1);paw(near_front,106,-step,lift2)
        # chibi head slightly larger and forward of the body
        ear(83,46,-1);ear(109,46,1)
        head='M72,61 Q71,48 85,43 Q100,37 115,44 Q130,49 131,66 Q134,79 121,88 Q108,97 88,89 Q72,84 69,74 Q67,66 72,61 Z'
        path(head,c['head'],c['ink'])
        path('M76,57 Q82,46 96,44 Q109,43 115,48 Q90,46 82,58 Q79,62 77,68 Z',c['light'],extra='opacity=".48"')
        if not cat:
            path('M90,43 Q95,41 100,43 L97,54 Q92,51 90,43 Z M105,43 Q110,43 114,46 L109,55 Q105,52 105,43 Z M70,66 Q80,63 87,69 Q81,72 72,73 Z M73,77 Q84,76 90,81 Q84,84 77,83 Z',c['stripe'])
        if view!='rear3':
            path('M112,79 Q119,75 125,76 Q132,76 132,81 Q128,88 120,89 Q112,88 112,79 Z',c['light'] if cat else c['cream'],extra='opacity=".22"' if cat else '')
            eye(107,65,1.13)
            if view=='front3':eye(124,65,.67)
            blush(103,78)
            path('M127,75 Q130,73 132,75 Q132,78 129,79 Q127,78 127,75 Z',c['inner'] if cat else c['stripe'],c['ink'],1.1)
            line('M129,79 Q129,82 125,83',c['ink'],1.7)
        else:
            if cat:path('M79,55 Q94,43 111,48 Q94,49 84,64 Z',c['light'],extra='opacity=".52"')
            if not cat:path('M93,45 Q100,42 106,44 L106,58 Q98,51 93,45 Z',c['stripe'])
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
    return '<svg xmlns="http://www.w3.org/2000/svg" width="144" height="144" viewBox="0 0 144 144"><g transform="translate(72 72) scale(.88) translate(-72 -72)">'+''.join(parts)+'</g></svg>'
def render(pet,state,f,d):
    data=cairosvg.svg2png(bytestring=svg(pet,state,f,d).encode(),output_width=288,output_height=288)
    return Image.open(io.BytesIO(data)).convert('RGBA').resize((144,144),Image.Resampling.LANCZOS)
def generate(pet):
    folder=ROOT/'assets'/f'{pet}_2d';folder.mkdir(parents=True,exist_ok=True)
    for state,n in COUNTS.items():
        for d in range(8):
            for f in range(n):
                render(pet,state,f,d).save(folder/f'{state}_{d}_{f:02}.png',optimize=True)
        print(pet,state,n*8,flush=True)
    (folder/'manifest.json').write_text(json.dumps({'size':144,'directions':8,'states':COUNTS,'fps':{'idle':6,'run':14,'pounce':20,'sleep':3},'style':'storybook-2d'},indent=2))
if __name__=='__main__':
    for pet in ('tiger','kitten'):generate(pet)
