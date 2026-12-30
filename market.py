"""Objects and environment. All paths drawn directly on the logical pixel grid."""
from ink import (Ink,K,UMBER as D,ROSE as S,HONEY as F,INDIGO as N,SLATE as B,
                 LINEN as W,WINE as R,RED as T,CREAM as P,PINE as H,JADE as U,BRASS as G)
from math import hypot,sin,cos,pi

def wall(c):
    c.rect(H,0,0,256,200)
    # Grout, two rows of bevelled ceramic trim, hatch into the back room.
    for y in range(0,160,32):
        c.rect(K,0,y,256,1)
        for x in range(0,256,32):
            c.line(K,x,y,x,y+31)
            c.line(U,x+2,y+5,x+2,y+2,x+11,y+2)
    for x in range(0,256,16):
        c.fill(K,x,9,x+5,4,x+10,9,x+5,14)
        c.line(G,x+1,9,x+5,5,x+9,9)
    c.rect(K,0,16,256,4);c.rect(U,0,16,256,2)
    c.rect(K,208,19,48,128)
    c.rect(H,216,36,40,58)
    c.rect(U,219,32,37,2)
    c.rect(G,224,31,32,2)
    c.rect(H,213,114,42,30)
    for j in (114,121,126):c.rect(U,214,j,42,1)
    c.rect(K,210,98,46,5)
    c.rect(U,214,99,42,2)
    c.rect(K,0,20,80,124)
    c.rect(H,4,22,6,122)
    c.rect(H,13,22,2,122)

def price(c,x=80,y=32):
    # The card borrows the caption alphabet when converted to a tilemap.
    c.rect(K,x-1,y-1,51,36)
    c.rect(W,x,y,48,32)
    c.rect(N,x,y,48,9)
    c.text('AL KG',x+24,y+1,W)
    c.text('4,50',x+24,y+13,N,2)
    c.line(B,x+1,y+30,x+46,y+30)
    c.lock(1,x,y,48,32)

def garland(p,path,r=4):
    # Twists follow a hanging catenary. The long curved casing continues
    # through the constrictions rather than breaking into disconnected links.
    for i,((x,y),(xx,yy)) in enumerate(zip(path,path[1:])):
        dx,dy=xx-x,yy-y
        length=max(1,hypot(dx,dy))
        def curve(u,v):
            bow=sin(v*pi/23)*(1.2 if i%3 else -1.)
            return (x+dx*v/23+(u+bow)*dy/length*r/5,
                    y+dy*v/23-(u+bow)*dx/length*r/5)
        q=p.local(curve)
        q.edge(R,-1,-1,2,-1,2,1,5,4,6,9,5,17,3,21,1,23,-2,23,-3,20,-5,18,-6,10,-5,5,-2,2)
        q.fill(T,-2,2,1,2,4,5,4,11,3,16,0,21,-4,17,-4,9,-3,5)
        q.fill(P,-3,6,0,3,-1,7,-2,12,-4,13)
        q.line(R,2,5,2,8,1,9)
        q.line(P,1,12,2,11)
        q.line(P,-2,16,-1,17)
        if r>=8:
            q.line(R,-1,10,0,11)
            q.line(P,3,14,2,16)
            q.line(P,-2,7,-2,9)
            q.line(R,-3,15,-1,14)
        q.line(P,-1,0,1,0)

def rack(c,n,large=False):
    a=1 if not large else 2
    p=c.local(lambda x,y: (x*a+1,(y-17)*a+18))
    p.line(B,6,21,33,-7,w=a)
    p.line(B,70,20,43,-5,w=a)
    p.fill(N,4,22,9,18,24,16,56,16,74,19,79,22,74,25,11,26)
    p.line(W,5,21,15,19,47,18,66,19,77,22,w=2*a)
    p.line(B,8,24,42,25,73,23,w=a)
    p.line(K,39,19,44,19,44,24,39,24,w=a)
    # Three lengths of rope draped over the round rail.
    shift=[round(4*sin(i*1.7+n*1.05)) for i in range(3)]
    for i in range(3):
        x=[13,36,59][i]+shift[i]
        base=[94,120,86][i]+round(4*cos(n+i*1.4))
        swing=round(5*sin(i+n*.86))
        p.line(W,x+3,18,x+1,23,x,29,x+3,32,x+7,31,x+8,28,w=a)
        path=[(x,30),(x-3,51),(x-4+swing//2,73),(x-4+swing,base-3)]
        if i==1:path.insert(3,(x-6+swing,94))
        path.extend([(x+3+swing,base+10),(x+13+swing,base+3)])
        if i==1:path.extend([(x+12+swing,96),(x+11+swing,74)])
        else:path.append((x+12+swing,73))
        path.extend([(x+12,51),(x+9,31)])
        garland(p,path,4 if i!=1 else 4.5)

def cut(p):
    # Rib roast: pale cap, diagonal lines of fat, and a deep-red cut face.
    p.edge(R,-44,-1,-43,-10,-34,-22,-22,-27,-6,-28,3,-25,19,-27,34,-23,
           42,-17,44,-6,42,4,34,11,25,14,10,13,-5,17,-21,14,-37,10)
    p.fill(T,-42,-4,-39,-12,-29,-22,-18,-25,-7,-24,1,-22,13,-24,27,-22,
           39,-17,42,-8,40,1,32,8,31,1,22,-4,14,-7,7,-6,-1,-9,-14,-8,-22,-5,-33,-7)
    p.fill(P,-40,-10,-31,-21,-21,-25,-8,-24,3,-22,16,-24,26,-21,36,-19,39,-15,
           16,-19,8,-17,-3,-18,-16,-21,-26,-19)
    p.line(P,-41,-3,-33,-10,-20,-12,-13,-10,1,-13,15,-10,18,-12,32,-6,38,1,w=2)
    p.fill(R,-25,-17,-14,-19,-6,-17,-12,-15,-21,-14)
    p.fill(R,4,-16,11,-17,24,-15,29,-11,19,-13,10,-13)
    p.line(T,-36,3,-26,-1,-13,-2,2,-1,9,3,14,10)
    p.line(T,-19,10,-10,6,1,6,7,9)
    p.line(P,-13,-9,-6,-4,8,-4,18,0,28,9)
    p.line(P,-9,-5,-12,1,-18,3)
    p.line(P,9,-4,16,-7,19,-6)
    p.line(K,-33,9,-21,12,-7,12,-1,14)

def chop(p):
    # Irregular T-bone and its narrow strip of connective tissue.
    p.edge(R,-27,3,-22,-8,-13,-13,-5,-12,3,-7,16,-6,26,-2,33,-4,36,1,
           32,6,18,8,10,12,-4,13,-17,11,-25,9)
    p.fill(T,-24,2,-20,-6,-12,-10,-2,-9,4,-5,23,-2,25,3,14,6,8,9,-11,8)
    p.fill(R,-20,1,-13,-7,-4,-7,4,-3,1,1,-5,4,-15,5)
    p.fill(R,4,5,10,-1,18,0,17,4,10,7)
    p.line(P,-24,2,-19,-6,-13,-10,-6,-10,6,-5,16,-4,26,-1,33,-2,w=2)
    p.line(P,4,-4,2,0,-8,7,-16,7)
    p.line(P,-5,4,2,5,8,9)
    p.line(T,-20,7,-16,9,-8,10,7,10)

def price_tag(c,x,y):
    p=c.local(lambda u,v:(x+u,y+v))
    p.rect(K,-2,-2,36,28)
    p.rect(P,0,0,32,23)
    p.rect(T,1,1,30,21)
    p.rect(P,2,2,28,19)
    p.fill(R,6,8,10,4,18,4,22,6,25,5,24,8,27,9,26,11,22,11,21,14,
           19,14,18,11,11,11,10,14,8,14,8,10,5,8)
    p.line(R,6,8,4,6,5,5)
    p.line(R,2,16,29,16)
    p.rect(T,8,18,16,1)
    p.rect(R,13,23,5,5)
    c.lock(2,x,y,32,24)

def counter(c):
    c.fill(B,0,150,67,144,191,150,255,144,255,200,0,200)
    c.fill(W,0,155,56,149,140,154,255,147,255,190,0,190)
    c.fill(T,0,167,28,163,70,166,74,190,0,190)
    cut(c.local(lambda u,v:(u*.85+102, v*.85+172)))
    chop(c.local(lambda u,v:(u*1.18+205,v*1.12+174)))
    chop(c.local(lambda u,v:(u+23,v+181)))
    c.fill(K,148,190,147,178,158,149,162,149,164,153,154,184)
    c.line(B,148,186,154,162,158,163,151,185)
    c.line(N,157,157,161,151,w=3)
    price_tag(c,32,160)
    c.lock(2,0,160,144,32)
    c.lock(2,176,160,80,32)
    c.rect(K,0,192,256,16)
    c.rect(U,0,192,256,2)
    c.rect(H,0,195,256,3)
    c.rect(G,0,199,256,1)

def board(c,n):
    c.rect(H,0,0,256,208)
    c.fill(W,0,0,256,0,256,97,170,114,88,105,0,113)
    c.fill(B,0,91,36,86,87,44,60,101,110,96,164,105,135,75,196,98,256,82,256,113,0,126)
    c.line(N,128,0,128,62,132,88)
    for y in (18,44):c.rect(N,136,y,3,3)
    # The moving hand is silhouetted against the open door next to
    # the coat. Black ink is shared by the skin, cotton and steel ramps.
    c.fill(K,0,0,93,0,95,21,91,44,96,56,95,78,101,95,94,115,0,115)
    c.line(N,97,8,98,40,104,51,100,67,103,84)
    c.rect(G,0,112,256,79)
    c.rect(H,0,181,256,18)
    cut(c.local(lambda u,v:(130+u*2.35,149+v*2)))
    chop(c.local(lambda u,v:(30+u*1.4,184+v*.9)))
    c.lock(2,31,112,193,80)
    # The blade rotates around the grip and bites into the roast.
    def blade(u,v):
        a=.25-.13*n
        return (84+u*cos(a)-v*sin(a),84-11*n+u*sin(a)+v*cos(a))
    p=c.local(blade)
    p.edge(N,-19,-8,22,-9,26,-11,114,-7,113,32,21,35,19,14,-19,12)
    p.fill(B,25,-8,112,-5,110,28,24,32)
    p.fill(W,24,29,111,25,110,30,23,34)
    p.fill(W,53,-7,66,-7,39,29,30,31)
    p.fill(W,70,-7,73,-7,46,29,42,29)
    p.rect(K,100,0,4,4)
    p.rect(K,-46,-6,67,15)
    p.rect(B,8,-2,4,4)
    p.fill(S,-104,-34,-63,-28,-42,-20,-23,-17,-10,-13,-1,-7,-2,6,-5,15,-15,19,
           -24,14,-35,16,-42,10,-56,8,-83,9)
    p.fill(F,-85,-25,-39,-17,-21,-14,-8,-10,-4,-5,-6,5,-13,4,-12,12,-18,13,
           -24,9,-34,11,-41,6,-67,4)
    p.line(K,-62,-28,-42,-20,-23,-17)
    p.line(K,-42,10,-35,16,-24,14,-15,19,-5,15,-2,6,-1,-7,-10,-13,-23,-17)
    p.line(D,-12,-8,-11,3,-13,12,-19,17)
    p.line(D,-24,-10,-22,6,-26,13)
    p.line(D,-34,-8,-32,7,-36,13)
    p.line(D,-42,-10,-42,2,-46,5)
    p.line(D,-37,-11,-35,-14,-30,-14)
    p.line(D,-25,-11,-21,-14,-18,-13)
    p.line(D,-13,-9,-10,-10,-7,-9)
    p.line(D,-26,13,-21,10,-17,11)
    p.line(D,-13,11,-8,8,-4,9)
    p.fill(B,-110,-42,-62,-36,-55,-10,-58,11,-107,13)
    p.fill(W,-110,-33,-67,-28,-60,-5,-66,4,-110,7)
