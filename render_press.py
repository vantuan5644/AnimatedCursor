"""Render the macOS paw press. Run from the repo with numpy, Pillow and CairoSVG."""
import base64
from pathlib import Path

import cairosvg
import render_chibi
import render_2d
import render_tiger

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'assets' / 'press'
# Shared exposure sheet: reach, wrist lift, toe spread, head dip, tail swing.
# 4..8 contact, 8 held. The leading toe stays at (92,122) in the 144px cell.
KEYS = [
    (0, 0, 0, 0, 0), (0, .65, 0, -2, -.15), (.09, 1, 0, -4, -.3),
    (.62, .55, .1, -1, -.18), (1, 0, .7, 3, .12), (1, 0, 1, 6, .34),
    (1, 0, .8, 5, .5), (1, 0, .54, 3, .56), (1, 0, .45, 2, .53),
    (.9, .2, .15, 0, .44), (.66, .56, 0, -3, .32), (.36, .82, 0, -5, .2),
    (.13, .58, 0, -3, .08), (0, .20, 0, 0, -.04), (0, 0, 0, 1, -.06),
]


def foreleg(c, cat, key, scale, sweep=0):
    reach, lift, spread, dip, _ = key
    # The arm is layered behind the cheeks. Compensate for each artist's viewBox.
    x = (92-72)/scale+72
    y = (122-72)/scale+72
    x = 89+(x-89)*reach+9*lift+sweep
    y = 105+(y-105)*reach-17*lift
    width = 10+2*reach+2*spread
    height = 8+lift-1.5*spread
    y -= (height-2)*reach
    ink, fur = c['ink'], c['body']
    paw = c['head'] if cat else c['cream']
    return f'''
    <g stroke="{ink}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
      <path d="M80 90 Q80 {y+3} {x} {y+3} Q{x+15} {y} 96 88" fill="{fur}"/>
      <path d="M{x-6} {y-7} q5 1 10 -2" stroke="{c['stripe'] if not cat else c['light']}" opacity=".65" fill="none"/>
      <g transform="translate({x} {y}) scale({width/12} {height/8})">
        <path d="M-12 0 C-12 -11 11 -12 12 -1 Q13 7 5 7 Q0 10 -5 7 Q-12 7 -12 0Z" fill="{paw}"/>
        <path d="M-5 6 Q-6 4 -4 2 M5 6 Q6 4 4 2" stroke-width="1.7" fill="none"/>
        <path d="M-6 -4 Q-3 -6 0 -6" stroke="{c['shine']}" opacity=".45" fill="none"/>
      </g>
    </g>'''


def tater(key, face, reaction=None):
    # The supplied downward gaze is the head texture. Build a new articulated
    # torso, tail, bracing paw, striped reaching arm and three separate toes.
    r, lift, spread, dip, swing = key
    x, y = 91 + r + 10*lift, 110 + 6*r - 23*lift
    if reaction: x += reaction.sweep
    elbow = 94 + 7*lift + 4*r
    toes = ''.join(f'<ellipse cx="{i*(7.3+spread)}" cy="{1-abs(i)}" rx="5.9" ry="{6.3-abs(i)*.7}" fill="url(#toe)"/>'
                   for i in (-1, 1, 0))
    angle = reaction.angle if reaction else r*4-lift*5
    arm = f'''    <path d="M81 82 Q{elbow-18} {y-4} {x-10} {y} Q{x} {y+8} {x+10} {y} Q{elbow+10} {y-12} 99 80Z" fill="url(#fur)"/>
    <path d="M{x+10} {y-15} q-6 5 -16 5 q9 3 16 0 M{x+10} {y-8} q-4 3 -10 4 q7 2 10 0" fill="#603319"/>
'''
    paw = f'''    <g transform="translate({x} {y+spread}) scale({1+.12*spread} {1-.16*spread})">
      <ellipse cy="-2" rx="12" ry="9" fill="url(#toe)"/>{toes}
    </g>'''
    brace = f'''    <rect x="40" y="76" width="21" height="35" rx="10" fill="url(#fur)"/>
    <path d="M40 91 Q48 98 57 97 Q47 101 40 96 M40 99 Q46 104 53 104 Q47 107 40 104" fill="#61351b"/>
    <g transform="translate(50 110) scale(.94 .95)">{toes}</g>
'''
    if reaction and reaction.alternate:
        def mirror(piece):
            return f'<g transform="translate(144 0) scale(-1 1)">{piece}</g>'
        brace, arm, paw = map(mirror, (brace, arm, paw))
    if reaction and reaction.both:
        brace = f'<g transform="translate(144 0) scale(-1 1)">{arm}{paw}</g>'
    return f'''
    <defs>
      <clipPath id="head"><path d="M18 0H121V65Q111 83 90 91Q71 99 53 91Q34 82 18 65Z"/></clipPath>
      <linearGradient id="fur"><stop stop-color="#994419"/><stop offset=".42" stop-color="#f5a335"/><stop offset=".8" stop-color="#ffbc52"/><stop offset="1" stop-color="#ae581c"/></linearGradient>
      <radialGradient id="toe" cx=".4" cy=".28" r=".75"><stop stop-color="#fff9dd"/><stop offset=".62" stop-color="#ffe1af"/><stop offset="1" stop-color="#b78150"/></radialGradient>
    </defs>
    <g transform="rotate({swing*29} 87 100)" fill="none" stroke-linecap="round">
      <path d="M85 102 Q121 106 114 84 Q111 78 107 82" stroke="#683719" stroke-width="11"/>
      <path d="M85 102 Q120 106 114 87" stroke="#f7a23d" stroke-width="9" stroke-dasharray="9 5"/>
    </g>
    <ellipse cx="71" cy="91" rx="31" ry="24" fill="url(#fur)"/>
    <ellipse cx="71" cy="94" rx="21" ry="20" fill="url(#toe)"/>
    {brace}
    {arm}
    <g transform="translate({r*2} {dip-4}) rotate({angle} 72 83)" clip-path="url(#head)">
      <image width="144" height="144" xlink:href="{face}"/>
    </g>
    {paw}'''


def main():
    OUT.mkdir(exist_ok=True)
    face = 'data:image/png;base64,' + base64.b64encode((ROOT/'assets/tater/run_0_00.png').read_bytes()).decode()
    for frame, key in enumerate(KEYS):
        name = f'_{frame:02}.png'
        svg = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="144" height="144">' + tater(key, face) + '</svg>'
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT/('tater'+name)), scale=2)
        for species in ('kitten', 'tiger'):
            for style, module, scale in [('chibi', render_chibi, .80), ('2d', render_2d, .88)]:
                leg = foreleg(module.PALETTES[species], species=='kitten', key, scale)
                svg = module.svg(species, 'idle', 0, 0, press=(key, leg))
                cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT/(species+'_'+style+name)), scale=2)
            render_tiger.render('press', key[4], 0, species, press=key).save(OUT/(species+name))
        print(frame, flush=True)


if __name__ == '__main__':
    main()
