"""Camera setups and key poses for A Sasizza, second edition."""
from math import sin,cos
from ink import *
from face import portrait,mouths
from costume import coat,sleeve,pinch,on_counter,close_coat
from market import wall,price,rack,garland,cut,chop,counter,board,price_tag

def title(c):
    c.rect(PINE,0,0,256,208)
    c.rect(K,8,7,240,184)
    for x in range(0,272,24):
        c.fill(RED,x,0,x+12,0,x+8,20,x+4,23,x-3,23,x-6,19)
        c.fill(WINE,x-6,17,x+8,17,x+8,20,x+4,23,x-3,23)
        c.fill(LINEN,x+12,0,x+24,0,x+20,20,x+16,23,x+10,23,x+8,19)
        c.fill(SLATE,x+9,17,x+21,17,x+20,20,x+16,23,x+10,23)
    c.line(BRASS,15,32,241,32,241,179,15,179,15,32)
    c.text('BRIGANTONY',128,44,BRASS,2,1)
    c.rect(PINE,21,70,214,44)
    c.text('A',42,82,LINEN,3,1)
    c.text('SASIZZA',144,81,INDIGO,4,1)
    c.text('SASIZZA',143,78,LINEN,4,1)
    c.line(JADE,21,115,234,115,w=2)
    for i in [31,194]:
        c.line(BRASS,i,53,i+29,53)
        c.fill(BRASS,i+11,53,i+15,49,i+19,53,i+15,57)
    garland(c,[(67,139),(86,146),(111,150),(138,151),(163,145),(185,137)],7)
    for i in (67,185):c.line(CREAM,i-4,136,i,131,i+4,136,i,139,i-4,136)
    c.text('BRIGANTONYTV',128,164,CREAM)
    c.lock(1,16,64,224,48)
    c.lock(2,32,128,192,48)

def assistant(c,n):
    p=c.local(lambda a,b:(181+.87*a,82+.9*b))
    coat(p)
    sleeve(p,'rest')
    # The assistant has a narrower jaw, short, combed hair and a downcast gaze.
    c.fill(UMBER,167,61,191,60,195,82,180,92,166,80)
    c.fill(ROSE,169,66,182,68,188,76,182,85,174,80)
    a=c.local(lambda u,v:(180+u,49+v))
    a.edge(ROSE,-19,-23,-1,-27,15,-17,18,0,14,14,1,25,-10,24,-19,16,-24,2)
    a.fill(HONEY,-17,-14,-8,-21,8,-17,13,1,8,10,-1,20,-9,20,-19,12,-21,-1)
    a.fill(K,-25,-7,-24,-22,-18,-29,-6,-33,12,-31,21,-24,22,-9,17,1,
           14,-13,6,-18,-14,-19,-22,-13,-22,-5)
    a.line(UMBER,-19,-24,-8,-28,6,-28,13,-24)
    a.line(UMBER,-18,-26,-9,-31,5,-30,10,-28)
    a.fill(ROSE,14,-4,18,-7,21,-4,19,3,14,7,13,5)
    a.line(UMBER,15,-2,18,-4,17,1,15,2)
    a.fill(ROSE,-19,-3,-14,-5,-9,-3,-13,1,-17,2)
    a.fill(ROSE,-5,-3,1,-5,6,-3,3,0,-1,2,-5,1)
    a.line(ROSE,-19,7,-16,10,-15,14)
    a.line(ROSE,-3,6,0,9,1,14)
    a.fill(K,-4,-6,3,-7,8,-4,1,-5,-5,-4)
    a.fill(K,-20,-6,-18,-8,-11,-7,-9,-5)
    a.line(UMBER,-18,-3,-14,0,-12,0)
    a.line(K,-4,-1,0,0,5,-2)
    a.line(UMBER,-9,-4,-10,1,-13,5,-12,6,-7,7,-4,5)
    a.line(ROSE,-8,3,-7,5,-5,4)
    a.line(K,-11,6,-9,6)
    a.line(UMBER,-11,17,-8,18,-4,18)
    a.fill(ROSE,-14,10,-7,10,-1,10,1,11,-6,14,-10,13)
    a.line(UMBER,-14,10,-7,11,1,10)
    a.line(ROSE,-10,15,-5,16,0,14)
    # His hand and cleaver share the same pivot throughout the stroke.
    y=[109,115,126,133][n%4]
    angle=[-.47,-.28,-.04,.265][n%4]
    c.fill(SLATE,153,87,144,90,134,106,131,127,140,132,153,126,161,99)
    c.fill(LINEN,154,88,142,99,136,117,148,121,153,115,154,103)
    c.edge(ROSE,133,117,142,114,155,y-4,164,y-3,163,y+6,141,132,131,129)
    c.fill(HONEY,134,119,141,115,155,y-2,156,y+2,138,128,134,127)
    b=c.local(lambda u,v:(155+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle)))
    b.edge(SLATE,0,-4,16,-4,16,-8,52,-7,51,13,15,12,15,4,0,4)
    b.line(LINEN,16,9,50,10,w=2)
    b.line(LINEN,30,-5,24,7,w=2)
    b.rect(INDIGO,44,-4,2,2)
    pinch(b.local(lambda u,v:(7-v*.74,u*.78)))

def upper_body(c,x,n,style):
    # Forearms are drawn over the body after the neck is seated.
    left=right='rest'
    turn=[-.45,-.27,-.11,.04,.22,.35,.17,0][n]
    expr=['down','sing','sing','laugh','sing','accent','sing','sing'][n]
    if style=='work':
        left=['touch','touch','grip','high','high','grip','touch','offer'][n]
        right='rest'
        turn=[-.9,-.85,-.76,-.54,-.74,-.88,-.75,-.62][n]
        expr='down' if n<2 or n>5 else 'sing'
    elif style=='raise':
        left,right=[('rest','rest'),('offer','rest'),('offer','offer'),('spread','spread'),
                    ('wave','spread'),('high','rest')][n]
        turn=[.14,-.33,0,.2,-.12,-.72][n]
    elif style=='clasp':
        left=right=('offer','fold','pray')[n]
        expr=('sing','sing','laugh')[n]
        turn=[-.1,-.38,-.2][n]
    elif style=='duo':turn=.62
    # Perspective compresses the side facing the edge of frame.
    reach=min(1.,(248-x)/116) if right in ('spread','offer') else 1.
    up=round(2*sin(n*1.35)) if style!='duo' else 0
    p=c.local(lambda a,b:(x+a,80+b))
    coat(p)
    sleeve(p.local(lambda a,b:(-a,b*.90 if left=='rest' else b)),left)
    sleeve(p.local(lambda a,b:(a if a<36 else 36+(a-36)*reach,b*.90 if right=='rest' else b)),right)
    portrait(c,x,21+up,.38,turn,expr,'small')
    if (style=='work' and n in (3,4,5)) or (style=='raise' and n==5):
        garland(c,[(x-79,43),(x-84,66),(x-76,87),(x-77,106)],5)
    return [side for side,arm in [(-1,left),(1,right)] if arm=='rest']

def shot(style,n):
    c=Ink()
    if style=='black':return c
    if style=='title':
        title(c)
        return c
    if style=='chop':
        board(c,n)
        return c
    wall(c)
    if style in ('work','raise','clasp','wide'):
        c.rect(K,64,20,144,122)
        price(c)
        rack(c,n)
        x=147 if style=='raise' and n in (2,3,4) else 160
        forearms=upper_body(c,x,n,style)
        counter(c)
        for side in forearms:on_counter(c,x,side)
    elif style=='duo':
        c.rect(K,32,20,176,122)
        rack(c,n)
        upper_body(c,85,n,style)
        assistant(c,n)
        counter(c)
        on_counter(c,85,-1)
    elif style in ('medium','swing'):
        x=156 if style=='medium' else 176
        pose=[-.9,-.67,-.38,-.16,.06,.36,.57][n]
        c.rect(K,0,0,256,200)
        if style=='medium':rack(c,n)
        else:price(c,16,16)
        p=c.local(lambda u,v:(x+u*1.8,115+v*1.65))
        coat(p)
        sleeve(p,'rest')
        if style=='swing':
            arm=c.local(lambda u,v:(x-1.72*u,115+1.6*v))
            sleeve(arm,'high')
        else:sleeve(p.local(lambda u,v:(-u,v)),'rest')
        portrait(c,x,18+round(sin(n*1.6)*2),.67,pose,
                 ['down','sing','accent','sing','laugh','sing','sing'][n],'bust')
        if style=='swing':
            drift=[0,5,1,-7][n]
            garland(c,[(29,52),(24,86),(20+drift,122),(31+drift,158),
                       (55+drift,174),(77+drift,167),(85+drift,137)],8)
    elif style=='macro':
        c.rect(K,0,17,176,183)
        price(c,176,48)
        rack(c,n,True)
        garland(c,[(199,104),(218,144),(212,185)],10)
    elif style=='close':
        c.rect(K,0,0,256,208)
        sign=c.local(lambda u,v:(u-4+.085*v,35+v-.085*u))
        sign.rect(LINEN,0,0,61,72)
        sign.text('SALSICCIA',32,12,INDIGO)
        sign.text('4,50',32,32,INDIGO,2)
        sign.text('KG',50,50,INDIGO)
        sign.line(SLATE,3,65,56,65,w=2)
        c.lock(1,0,16,64,112)
        close_coat(c)
        yaw=[-1,-.8,-.52,-.25,0,.25,.52,.8,1][n]
        expr=['down','sing','sing','laugh','sing','accent','sing','sing','down'][n]
        portrait(c,128,4,1,yaw,expr,'full')
        c.lock(1,64,0,128,48)
        c.lock(0,64,64,128,80)
    c.rect(K,0,201,256,39)
    return c
