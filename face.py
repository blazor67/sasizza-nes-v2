"""Paired frontal / three-quarter drawings. A control point on the nose
and a point on the cheek have different trajectories during a turn.
Lips are drawn directly onto a copy of the complete portrait."""
from ink import Ink, K, UMBER as D, ROSE as S, HONEY as F, INDIGO as N, SLATE as B
import numpy as np
from math import sin,cos

def tween(front, turned, t):
    assert len(front)==len(turned)
    return [a+(b-a)*t for a,b in zip(front,turned)]

def portrait(c,x,y,scale,yaw,expression='sing',kind='bust'):
    t=abs(yaw)*.9
    flip=1 if yaw>=0 else -1
    small=scale<.49
    mid=scale<.8
    # The cap and cranium stay almost stationary while the jaw swings out.
    # Lean from the neck. Use the same basis for both lip and nose landmarks.
    angle=-(.22 if kind=='full' else .145)*t
    cs,sn=cos(angle),sin(angle)
    p=c.local(lambda u,v:(x+flip*scale*(cs*u-sn*(v-95)),
                          y+scale*(95+sn*u+cs*(v-95))))
    def patch(color,f,s):
        p.fill(color,*tween(f,s,t))
    def pen(color,f,s):
        p.line(color,*tween(f,s,t))
    # Hair behind the ears. On a turn it clears the entire forward contour.
    patch(K,[-61,33,-70,50,-69,66,-75,79,-78,91,-75,104,-80,117,-74,114,-73,127,-64,135,-53,139,-40,130, 38,136,51,140,68,132,71,125,78,118,74,114,77,102,72,86,71,69,67,54,60,37],
            [-61,33,-75,52,-76,70,-82,85,-84,99,-81,109,-86,118,-81,116,-78,132,-69,140,-52,147,-35,137,-26,129,-17,119,-8,112,-4,102,5,96,7,88,9,83,10,78,12,69,15,54,19,37])
    for j in (0,1,2):
        u=-68-6*t+j*4
        p.line(D,u-3,77+j*11,u-6,86+j*11,u-5,94+j*11,u-1,98+j*11)
    if t<.44:
        p.fill(S,53,85,61,81,65,82,67,87,64,101,60,110,55,110)
        p.line(F,60,85,63,84,65,87,65,90)
        p.fill(D,58,90,62,87,64,90,61,98,58,101)
        p.line(F,62,100,59,106,57,106)
    # The cheek outline breaks inwards at the outer eye and under the lip.
    patch(K,[-57,43,-57,94,-54,115,-50,127,-42,139,-31,151,-17,161,-6,165,
              8,166,19,164,29,158,43,145,52,132,57,120,59,103,59,93,57,85,58,71,55,52,43,36],
             [-48,43,-43,94,-37,115,-29,128,-17,140,1,151,17,159,27,162,
              38,161,46,157,53,151,57,144,58,136,62,127,62,112,64,100,59,88,61,73,55,52,43,36])
    patch(D,[-56,42,-55,93,-52,115,-48,127,-40,139,-30,150,-16,160,-3,164,13,163,26,158,40,146,49,135,55,121,58,102,56,85,56,62,52,43],
            [-47,42,-41,93,-36,115,-28,127,-16,139,1,150,17,158,28,161,39,159,48,153,55,144,56,136,60,126,63,101,58,85,59,62,52,43])
    patch(S,[-53,42,-54,84,-50,107,-43,125,-30,140,-12,149,6,152,23,148,37,140,48,128,55,111,55,94,52,85,55,69,51,42],
            [-42,42,-41,84,-36,107,-25,125,-8,138,12,148,33,152,46,149,54,142,58,128,61,110,60,94,56,85,59,69,52,42])
    patch(F,[-45,42,-47,68,-45,82,-48,93,-45,106,-36,115,-28,129,-15,137,-9,143,6,145,18,140,24,134,35,124,39,113,48,103,50,91,47,83,49,67,45,43],
            [-26,42,-30,68,-25,82,-22,93,-14,105,-4,116,7,127,17,134,25,142,37,145,47,141,52,136,56,124,57,111,59,104,57,92,55,83,57,67,48,43])
    # Soft folded neck, temple and near ear.
    pen(D,[-34,139,-24,145,-13,149,1,151,13,150],[-18,132,-6,139,9,147,23,151,36,151])
    p.fill(K,-60,44,-45+t*20,42,-48+t*20,61,-55+t*20,73,-57+t*20,94,-62+t*20,88)
    e=p.local(lambda u,v:(u+6+17*t,v+4*t))
    e.edge(S,-54,88,-61,82,-66,82,-70,86,-69,96,-65,104,-63,111,-57,115,-53,112,-52,105)
    e.line(F,-68,94,-68,87,-65,85,-62,86)
    e.fill(D,-65,91,-63,88,-58,91,-56,99,-58,105,-61,98,-65,97)
    e.line(F,-64,100,-62,105,-61,108,-58,110)
    e.line(D,-52,76,-53,82,-51,94)
    if t<.6:p.fill(K,46+14*t,41,57,43,60,65,57,76,53+7*t,60)
    # Eyebrows and upper eyelids follow the orbit. Keep both pupils in
    # the sockets and looking together, also when the far eye foreshortens.
    for side in (-1,1):
        near=side==-1
        lift=-2 if expression=='accent' else 1 if expression=='down' else 0
        center=(-25+36*t) if near else (25+27*t)
        width=(1-.08*t) if near else (1-.61*t)
        eye=p.local(lambda u,v:(center+side*width*u,v+lift-(1 if near else 0)))
        eye.fill(S,-17,72,-6,65,7,66,19,72,18,78,14,82,7,84,-5,83,-10,86,-15,82)
        eye.fill(D,-17,72,-12,66,-3,64,6,65,14,69,18,74,10,71,1,69,-9,70)
        eye.fill(K,-17,70,-14,66,-8,64,2,63,10,66,16,70,19,74,10,69,3,68,-7,68,-14,71)
        eye.fill(F,-12,75,-3,71,6,71,12,74,5,73,-3,73)
        if expression in ('down','laugh'):
            eye.line(D,-13,80,-7,82,0,83,8,81,15,78)
            eye.line(K,-11,80,0,81,8,80,13,78,w=1 if mid else 2)
        else:
            eye.fill(F,-13,81,-6,78,3,77,12,80,7,82,1,83,-7,83)
            eye.fill(D,-14,80,-7,76,2,75,10,77,15,81,6,79,-2,78,-10,80)
            eye.fill(K,-13,80,-6,77,4,77,14,80,4,79,2,83,-3,83,-6,79)
            if not mid:eye.line(F,-3,79,-2,79)
        eye.line(S,-8,86,1,88,9,86,15,83)
        if not small:
            eye.line(D,13,81,18,79)
            eye.line(S,13,84,21,83)
    # The near smile fold starts under the eye, not at the mouth.
    pen(S,[-19,99,-25,103,-32,112,-34,121], [29,99,21,102,15,109,12,116])
    pen(D,[-19,103,-25,107,-29,113,-30,118], [28,103,23,106,17,111,15,116])
    if not small:
        pen(S,[-17,88,-10,90,-7,89], [29,88,36,90,39,89])
        pen(S,[-10,135,-6,137,3,138,9,136],[32,135,36,137,42,138,47,136])
        pen(S,[-40,113,-32,122,-30,129],[-12,113,0,124,5,129])
        pen(S,[-4,62,-2,67,-3,71],[38,61,40,67,39,71])
    if t<.6:
        pen(S,[19,100,27,106,32,115,31,123],[58,102,61,108,61,115,61,122])
    # Lips have a local tangent and separate corners at every angle.
    # Only the ink of the curves changes. No rectangular region is erased.
    mouth=p.local(lambda u,v:(u*(1-.30*t)+39*t, v+122-1.6*t+.018*t*u))
    # Profiled nose: separate break at the bridge, convex bulb and nostril.
    # The lowest point sits above the articulation of the upper lip.
    def nose():
        patch(S,[-7,78,-5,85,-7,92,-13,97,-15,102,-13,105,-8,106,-3,108,3,109,8,107,13,105,15,102,14,99,10,95,7,90,5,85,5,80,1,85,-2,89],
                [39,78,40,85,38,92,32,97,31,102,34,106,38,107,45,108,52,110,58,109,64,107,67,104,67,99,65,96,62,94,58,86,56,81,52,85,47,89])
        patch(F,[-4,81,0,80,4,87,7,94,10,98,9,101,6,103,1,103,-5,100,-11,100,-8,97,-4,95],
                [41,81,53,81,54,88,58,94,63,97,64,100,61,103,54,104,48,101,35,101,38,97,42,94])
        pen(D,[-15,100,-16,104,-13,106,-9,105,-4,106,1,108,7,107,12,105,16,104],
              [33,98,32,102,35,105,40,103,43,104,47,107,54,108,61,106,65,104])
        pen(K,[-11,105,-8,104,-5,105],[38,104,41,103,44,104])
        if t<.5:pen(D,[6,105,10,104,13,105],[48,105,53,105,57,104])
        if t>.22:
            pen(D,[6,84,7,90,10,95,13,98,14,101,13,104,11,105],
                  [56,84,59,90,64,95,66,97,67,101,65,104,62,106])
    # Record the silhouette for the compiler's occlusion check.
    head=p
    p=Ink(bg=255,project=head.project)
    nose()
    c.nose=np.array(p.im)!=255
    head.im.paste(p.im,(0,0),p.im.point(lambda v: 0 if v==255 else 255))
    p=head
    # Cap. The asymmetric peak, seam and folded cloth rotate with the head.
    patch(K,[-66,56,-66,31,-61,22,-58,15,-42,9,-25,6,2,5,26,7,49,12,60,20,65,33,65,56,38,47,8,44,-19,45,-43,50],
            [-68,58,-69,33,-64,21,-57,16,-40,10,-22,6,0,5,23,7,45,11,56,19,60,32,60,48,41,44,15,42,-14,46,-46,53])
    patch(N,[-64,53,-64,32,-60,23,-56,17,-42,11,-22,8,3,7,27,9,49,14,58,22,63,34,63,53,39,45,9,42,-18,43,-44,48],
            [-66,55,-67,34,-63,23,-55,18,-40,12,-20,8,0,7,22,9,45,13,54,21,58,32,58,46,41,42,15,40,-14,44,-46,51])
    # Consistent light from screen left even while passing through centre.
    light=p.local(lambda u,v:(u*flip,v))
    light.fill(B,-57,27,-52,19,-41,14,-22,11,-40,16,-50,22,-52,26,-53,21)
    light.line(K,-37+9*t*flip,15,-41+10*t*flip,25,-40+10*t*flip,38)
    if kind!='full' or yaw<.3:light.line(B,-57,42,-39,40,-21,39)
    # Only the ink mask is stored here. The underlying background,
    # including any occlusion from props, is composited in the tile compiler.
    px,py=mouth.point(0,0)
    c.patch=(px,py,scale,t,flip,angle)
    c.lock(0,px-round(23*scale),py-round(8*scale),round(46*scale),round(19*scale))

def mouths(info):
    px,py,scale,t,flip,angle=info
    cs,sn=cos(angle),sin(angle)
    def project(u,v):
        v-=.052*t*u
        u*=1-.32*t
        return px+scale*flip*(cs*u-sn*v),py+scale*(sn*u+cs*v)
    planes=[]
    for vowel in range(5):
        d=Ink(bg=255)
        p=d.local(project)
        if vowel==0:
            p.fill(S,-18,0,-6,3,3,4,14,1,9,5,1,7,-9,6)
            p.line(D,-23,-4,-17,-1,-5,1,5,1,15,-1,22,-5,w=2 if scale>.7 else 1)
        elif vowel==4:
            p.fill(S,-14,-2,-9,-6,-2,-7,4,-7,10,-5,14,-2,12,5,7,9,-5,10,-12,6)
            p.fill(D,-11,-2,-8,-5,4,-5,10,-2,10,3,6,6,-5,7,-11,4)
            p.fill(K,-7,-2,-4,-4,4,-4,7,-1,7,3,4,5,-4,5,-7,3)
            p.line(F,-5,7,1,8,4,7)
        else:
            low=(0,2,6,11)[vowel]
            p.fill(S,-24,-4,-5,-5,0,-4,6,-5,23,-6,17,low-1,7,low+3,-6,low+4,-15,low)
            p.fill(D,-24,-5,-12,-4,-2,-4,14,-5,24,-7,15,low-1,6,low+1,-7,low+2,-15,low)
            p.fill(K,-22,-4,-12,-3,10,-3,22,-6,14,low-1,6,low,-5,low,-14,low-2)
            p.fill(F,-16,-3,-5,-2,6,-2,16,-4,11,-1 if vowel==1 else 0,1,0 if vowel==1 else 1,-9,0)
            if vowel>=2:p.fill(S,-10,low-1,-5,low-3,0,low-2,5,low-3,10,low-1,2,low,-6,low)
            if t>.5:p.line(D,-23,-5,-20,-4)
        planes.append(np.array(d.im))
    return np.stack(planes)
