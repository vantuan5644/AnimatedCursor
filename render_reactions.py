"""Render original 10-cell reaction strips. Same dependencies as render_press.py."""
import base64
from dataclasses import dataclass
from io import BytesIO
from math import cos, pi, sin

import cairosvg
import numpy as np
from PIL import Image

from render_press import ROOT, foreleg, tater
import render_2d
import render_chibi
import render_tiger

OUT = ROOT / 'assets' / 'reactions'


@dataclass(frozen=True)
class Motion:
    key: tuple  # reach, wrist lift, toe spread, head dip, tail swing
    angle: float
    sweep: float = 0
    both: bool = False
    alternate: bool = False

    def moves(self, index):
        return index < 2 and (self.both or index == (0 if self.alternate else 1))

    def tilt_head(self, parts, start, hy, hz):
        # Rotate the skull, ears, muzzle and eyes together about the neck.
        a = self.angle * pi / 180
        rot = np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])
        origin = np.array([0, hy, hz-.24])
        for i in range(start, len(parts)):
            center, radii, color, material, axes = parts[i]
            parts[i] = (origin+rot@(center-origin), radii, color, material, rot@axes)


def poses():
    # Overshoot the curious tilt, cock one wrist, then slowly straighten.
    yield 'tilt', [Motion((0, abs(a)/60, 0, -abs(a)/8, i/16), a)
                   for i, a in enumerate([0, -4, 6, 16, 23, 19, 18, 16, 8, 1])]
    # Compress, spring up with both forelegs apart, plant both paws and recover.
    yield 'jump', [Motion((r, h, s, d, sin(i*pi/5)*.55), 0, both=True)
                   for i, (r,h,s,d) in enumerate([
                       (.1,0,0,2), (.4,0,.9,7), (.9,.2,.4,1), (.8,.7,.1,-3),
                       (.6,1,0,-4), (.5,.94,0,-3), (.8,.54,0,0), (1,0,1,6),
                       (.65,0,.5,3), (.1,0,0,0)])]
    # Arc outside the cheek, rake across the body, then tuck the paw back.
    yield 'swipe', [Motion((r,h,.2,2*r,dx/34), dx*.40, dx)
                    for r,h,dx in [(0,0,0), (.1,.55,7), (.28,.86,13), (.68,.58,16),
                                   (.96,.22,8), (1,0,-3), (.84,0,-14), (.62,.1,-18),
                                   (.28,.16,-10), (0,0,0)]]
    # Keep the tail on one side while the paws trade places.
    yield 'drum', [Motion((r,h,s,d, .35-r*.56), side*(8*r-4*h), -9*r, alternate=side < 0)
                   for side in (1, -1)
                   for r,h,s,d in [(0,.05,0,0), (0,.5,0,-1), (.18,.94,0,-3),
                                   (.68,.45,.2,0), (1,0,.7,5), (1,0,.95,6),
                                   (.92,.1,.5,3), (.54,.32,.2,0), (.2,.26,0,-2), (0,0,0,0)]]


def svg_frame(svg):
    data = cairosvg.svg2png(bytestring=svg.encode(), scale=2)
    return Image.open(BytesIO(data)).convert('RGBA')


def frames(motion, face):
    key = motion.key
    yield 'tater', svg_frame('<svg xmlns="http://www.w3.org/2000/svg" '
                             'xmlns:xlink="http://www.w3.org/1999/xlink" width="144" height="144">'
                             + tater(key, face, motion) + '</svg>')
    for pet in ('tiger', 'kitten'):
        for style, module, scale in [('chibi', render_chibi, .80), ('2d', render_2d, .88)]:
            leg = foreleg(module.PALETTES[pet], pet=='kitten', key, scale, motion.sweep)
            svg = module.svg(pet, 'idle', 0, 0, press=(key, leg), reaction=motion)
            yield pet+'_'+style, svg_frame(svg)
        yield pet, render_tiger.render('reaction', key[4], 0, pet, press=key, reaction=motion)


def main():
    OUT.mkdir(exist_ok=True)
    for name, sequence in poses():
        gaze = 'idle' if name in ('tilt', 'jump') else 'run'
        texture = (ROOT / f'assets/tater/{gaze}_0_00.png').read_bytes()
        face = 'data:image/png;base64,' + base64.b64encode(texture).decode()
        strips = {}
        for i, motion in enumerate(sequence):
            for pet, frame in frames(motion, face):
                if pet not in strips:
                    strips[pet] = Image.new('RGBA', (frame.width * len(sequence), frame.height))
                strips[pet].paste(frame, (i*frame.width, 0))
        for pet, strip in strips.items():
            strip.save(OUT / f'{pet}_{name}.png')
        print(name, flush=True)


if __name__ == '__main__':
    main()
