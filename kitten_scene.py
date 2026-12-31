"""Independent, charcoal-black kitten model for TigerTrail."""
import math
import numpy as np
FUR=np.array([57.,54.,65.])
PAW=np.array([46.,43.,51.])
CHEEK=np.array([74.,68.,78.])
INNER=np.array([112.,77.,90.])
NOSE=np.array([145.,92.,105.])
IRIS=np.array([230.,193.,92.])
PUPIL=np.array([16.,15.,22.])
SHINE=np.array([255.,251.,241.])
def kitten_scene(state,t,orient_y,press=None,reaction=None):
    a=math.tau*t;run=state=='run';hop=state=='pounce';sleep=state=='sleep'
    bob=.055*(1-math.cos(2*a)) if run else .018*math.sin(a)
    if press:
        reach, arc, spread, dip, _ = press
        bob = -dip * .025
    if hop:bob=.43*math.sin(math.pi*t)
    if sleep:bob=-.12+.024*math.sin(a)
    out=[]
    def ell(c,r,color,mat='',o=None):
        out.append((np.array(c,float),np.array(r,float),np.array(color,float),mat,np.eye(3) if o is None else o))
    # Thin, long upright tail with a rounded curling tip, excited when running.
    nodes=[]
    for i in range(13):
        u=i/12
        x=(.18+.25*u)*math.sin(a*.55+u*2)*u
        y=.59+.72*math.sin(u*math.pi*.9)
        z=.50+bob+.94*u-(.05 if sleep else 0)
        if sleep:
            x=.38*math.sin(u*2.4);z=.40+.12*math.sin(u*math.pi)
            y=.53+.88*u
        nodes.append(np.array([x,y,z]))
    for i in range(len(nodes)-1):
        v=nodes[i+1]-nodes[i]; rad=.112-.041*i/(len(nodes)-1)
        ell((nodes[i+1]+nodes[i])/2,(rad,np.linalg.norm(v)*.86,rad),FUR,'',orient_y(v))
    ell(nodes[-1],(.072,.072,.072),FUR)
    # Alternating diagonal gait; cat paws are small and rounded, not tiger-white.
    for i,(x,y) in enumerate([(-.28,-.36),(.28,-.36),(-.28,.40),(.28,.40)]):
        sign=1 if i in (0,3) else -1
        stride=.34*math.sin(a)*sign if run else 0
        lift=.20*max(0,math.sin(a)*sign) if run else 0
        if hop: stride=(-.49 if y<0 else .28)*math.sin(math.pi*t);lift=bob*.48
        if sleep:y*=.75;x*=1.1
        hip=np.array([x,y,.48+bob]);paw=np.array([x,y+stride,.105+lift+bob*.24])
        if sleep:hip[2]=.31;paw[2]=.09
        active_paw = press and (reaction.moves(i) if reaction else i == 1)
        if active_paw:
            # Reach toward the camera, raising the wrist before planting it.
            side = 1 if i == 1 else -1
            sweep = reaction.sweep / 33 if reaction else 0
            paw[0] += (.61*side-x)*reach + side*(.26*arc+sweep)
            paw[1] += (-1.37-y)*reach - .43*arc
            paw[2] = .14 + .38*arc - .03*spread
        v=hip-paw
        ell((hip+paw)/2,(.128,np.linalg.norm(v)*.62,.125),FUR,'',orient_y(v))
        if active_paw:
            ell(paw,(.18+.035*spread,.26,.12-.02*spread),PAW)
            for toe in (-1,0,1):
                ell(paw+[toe*(.105+.02*spread),-.20,.01],(.087,.11,.08),FUR)
        else: ell(paw,(.15,.23,.107),PAW)
    # Slightly elongated torso and oversized kitten head.
    ell((0,.10,.50+bob),(.43,.70,.43),FUR)
    ell((0,-.33,.56+bob),(.34,.32,.33),CHEEK)
    hy=-.60-(.16*math.sin(math.pi*t) if hop else 0); hz=.86+bob-(.19 if sleep else 0)
    head_start = len(out)
    ell((0,hy,hz),(.53,.50,.49),FUR)
    # Pointed ears made as overlapping, tapering rounded volumes.
    for s in [-1,1]:
        base=np.array([s*.33,hy+.015,hz+.31])
        tip=np.array([s*.50,hy+.048,hz+.76])
        v=tip-base;orientation=orient_y(v)
        for j in range(7):
            u=j/6
            q=base+v*u
            rad=.176*(1-u)+.023*u
            ell(q,(rad,.115 if j<6 else .045,rad*.77),FUR,'',orientation)
        # Muted dusty-rose inside the ear remains visible only from frontal angles.
        for j in range(5):
            u=.13+.61*j/4
            q=base+v*u+np.array([0,-.089,0])
            rad=.104*(1-u)+.012
            ell(q,(rad,.09,.030),INNER,'',orientation)
    for s in [-1,1]:
        x=s*.168
        ell((x,hy-.414,hz-.135),(.205,.115,.145),CHEEK)
    ell((0,hy-.471,hz-.205),(.155,.085,.07),FUR)
    blink=(press is not None and spread >= .8) or sleep or (state=='idle' and .49<t<.7)
    for s in [-1,1]:
        x=s*.21;ey=hy-.433;ez=hz+.04
        ell((x,ey,ez),(.134,.067,.023 if blink else .128),PUPIL)
        if not blink:
            ell((x,ey-.052,ez),(.109,.032,.105),IRIS)
            ell((x,ey-.079,ez),(.072,.018,.084),PUPIL)
            ell((x-.031,ey-.095,ez+.044),(.031,.012,.029),SHINE)
            ell((x+.028,ey-.094,ez-.029),(.013,.011,.013),SHINE)
    ell((0,hy-.544,hz-.107),(.073,.047,.048),NOSE)
    for s in [-1,1]:
        ell((s*.060,hy-.508,hz-.174),(.051,.022,.018),PUPIL)
        # tiny understated whiskers
        for j in [-1,1]:
            q=np.array([s*.285,hy-.450,hz-.14+j*.043])
            v=np.array([s*.18,-.032,j*.033]);o=orient_y(v)
            ell(q+v*.5,(.011,np.linalg.norm(v)*.54,.011),CHEEK,'',o)
    if reaction:
        reaction.tilt_head(out, head_start, hy, hz)
    return out
