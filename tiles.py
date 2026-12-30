"""Compile original poses into three pattern sets per shot.

The tile rows intersecting the two raster changes keep the same physical
patterns. Every animated lip tile includes the full underlying artwork.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from ink import Ink,ALPHABET,RGB
from art import shot
from face import mouths

POSES={'black':1,'title':1,'wide':8,'raise':6,'clasp':3,'work':8,'duo':4,
       'medium':6,'swing':4,'chop':5,'macro':4,'close':9}
def grid(img):
    h,w=img.shape
    return img.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,64)
def pack(tiles):
    arr=np.array(tiles,np.uint8).reshape(-1,8,8)
    return np.packbits(np.concatenate((arr&1,arr>>1),axis=1),axis=2).tobytes()

def font():
    ink=Ink(256,16)
    for i,c in enumerate(ALPHABET):
        ink.text(c,i*8+1,9,3,mid=False)
    return grid(np.array(ink.im))

def unique(a,w):
    u,r=np.unique(a.reshape(-1,64),axis=0,return_inverse=True)
    return u,np.bincount(r.ravel(),weights=w.ravel())

def features(a):
    flat=a.reshape(-1,64)
    return np.column_stack((flat,np.eye(4,dtype=np.float32)[flat].reshape(len(flat),256)*1.12)).astype(np.float32)

def distance(a,b):
    f,g=features(a),features(b)
    return np.maximum(0,(f*f).sum(axis=1)[:,None]+(g*g).sum(axis=1)[None,:]-2*f@g.T)

solids=np.repeat(np.arange(4,dtype=np.uint8)[:,None],64,axis=1)
empty=np.zeros((0,64),dtype=np.uint8)

def select(a,w,budget,known=empty,seed=empty,shared=False):
    u,weight=unique(a,w)
    if len(seed):known=np.vstack((known,seed))
    if len(known):
        already={x.tobytes() for x in known}
        want=np.array([x.tobytes() not in already for x in u])
        u,weight=u[want],weight[want]
    room=budget-len(seed)
    assert room>=0
    if len(u)<=room:
        result=u
    elif shared:
        # Pick exact recurring motifs before distributing pose-specific tiles.
        result=u[np.argsort(-weight,kind='stable')[:room]]
    else:
        d=distance(u,u)
        best=distance(u,known).min(axis=1) if len(known) else np.ones(len(u))*2000
        selected=[]
        for _ in range(room):
            savings=np.maximum(0,best[:,None]-d)
            j=(savings*weight[:,None]).sum(axis=0).argmax()
            best=np.minimum(d[:,j],best)
            selected.append(j)
        result=u[selected]
    return np.pad(np.vstack((seed,result)),((0,room-len(result)),(0,0)))

class Frame:
    def __init__(self,style,n):
        c=shot(style,n)
        a=np.array(c.im)
        votes=np.stack([((a>0)&(a//4==i)).reshape(15,16,16,16).sum(axis=(1,3))
                        for i in range(4)])
        p=np.argmax(votes*np.array([3.2,1.45,1.8,.72])[:,None,None],axis=0)
        for loc,value in c.fixed.items():p[loc]=value
        if style=='title':
            p[0:2,:]=2
            p[2:4,:]=3
            p[4:7,:]=1
            p[8:11,:]=2
        if style in ('medium','swing'):
            p[0:3,7:14]=1
            if style=='swing':p[0:3,14:15]=1
        if style=='close':
            p[0:3,3:13]=1
            p[3:9,4:13]=0
            p[8:13]=1
            p[8:10,4:12]=0
            p[10:12,6:10]=0
            p[12,7:9]=0
        # Flat black makes a continuous background behind the figure.
        # Avoid tinting hair, the tip of a cuff, or the edges of a hat.
        palette=p.repeat(16,0).repeat(16,1)
        if style not in ('title','chop','macro'):
            a[((a//4==3)&(palette!=3)) | ((a//4==1)&(palette==0)&(a==5)&
              (np.arange(240)[:,None]<65))]=0
            a[(a//4==0)&(a>0)&(palette==1)&(np.arange(240)[:,None]<70)]=0
            if style=='close':
                a[(a==1)&(palette==1)&(np.arange(240)[:,None]<145)]=0
        if style=='chop':
            # Keep the steel edge cool where it meets the cut.
            blade=(a//4==1)&(np.indices(a.shape)[0]>85)
            area=blade.reshape(15,16,16,16).sum(axis=(1,3))
            p[6:9,6:13]=np.where(area[6:9,6:13]>30,1,2)
            sel=p.repeat(16,0).repeat(16,1)
            a[(sel==1)&(a//4==2)]=0
            a[(sel==0)&(a==6)]=3

        p[13:]=1
        self.pal=np.pad(p,((0,1),(0,0)))
        self.attrs=(padded_attrs(self.pal)).astype('uint8').tobytes()
        self.change={}
        self.original=a%4
        if c.patch:
            layers=mouths(c.patch)
            assert not np.any(layers[:,c.nose]!=255), (style,n,'lip touches nose')
            self.nose=c.nose
            # Apply only the inked pixels to the complete base drawing.
            states=np.stack([grid(np.where(m!=255,m,a)%4) for m in layers])
            different=np.where(np.any(states!=states[0],axis=(0,2)))[0]
            for i in different:
                self.change[i]=states[:,i].tobytes()
                assert i//32<19
        self.tile=grid(self.original).copy()
        self.w=1.+((a//4==0)&(a>0)).reshape(30,8,32,8).sum(axis=(1,3))*.055
        if style in ('wide','work','raise','clasp'):
            self.w[4:8,10:16]*=2
        if c.patch:
            x,y,s,t,_,_=c.patch
            xx,yy=np.meshgrid(np.arange(32)*8+4,np.arange(30)*8+4)
            self.w[(abs(xx-x)<s*51)&(abs(yy-y+s*25)<s*39)]*=3.
        # Lip tiles and the immediately adjacent contour get exact priority.
        for i in self.change:
            self.tile[i]=0
            j,k=divmod(i,32)
            self.w[max(j-1,0):j+2,k-1:k+2]=32
        self.tile=self.tile.reshape(30,32,64)
        self.nt=np.zeros((30,32),np.uint8)
        self.sets=None

def padded_attrs(p):
    return p[::2,::2]+4*p[::2,1::2]+16*p[1::2,::2]+64*p[1::2,1::2]

def pool(frames,lo,hi):
    return np.vstack([v.tile[lo:hi] for v in frames]),np.vstack([v.w[lo:hi] for v in frames])

def assign_group(group,frames):
    # Layout of the first three 1 KiB pattern windows from top to bottom:
    #   A B C   ->   D E C   ->   F E G
    # Row 9 uses C exclusively, row 19 uses E exclusively.
    top=select(*pool(frames,0,9),64,seed=solids,shared=True)
    if group=='title':
        f=select(*pool(frames,0,30),192,seed=solids)
        for frame in frames:
            frame.sets=[list(np.split(f,3))]*3
        return
    same_lower=group in ('shop','board')
    if same_lower:
        shared_e=select(*pool(frames,9,20),64,seed=select(*pool(frames,19,20),44,seed=solids),shared=True)
        lower=select(*pool(frames,20,26),128,known=shared_e,shared=True)
    else:
        lower=select(*pool(frames,20,26),128,seed=solids,shared=True)
    for v in frames:
        a,w=v.tile,v.w
        if same_lower:e=shared_e
        else:
            seam=select(a[19:20],w[19:20],32,seed=solids)
            e=select(a[10:26],w[10:26],64,known=lower,seed=seam)
        mid=select(a[9:10],w[9:10],32,seed=solids)
        c=select(a[:19],w[:19],64,known=np.vstack((top,e)),seed=mid)
        b=select(a[:9],w[:9],64,known=np.vstack((top,c)))
        d=select(a[10:19],w[10:19],64,known=np.vstack((e,c)))
        f,g=np.split(lower,2)
        v.sets=[[top,b,c],[d,e,c],[f,e,g]]

def map_static(v):
    for j,(lo,hi) in enumerate(((0,10),(10,19),(19,30))):
        patterns=np.vstack(v.sets[j])
        block=v.tile[lo:hi]
        dist=distance(block,patterns).reshape(hi-lo,32,192)
        if j==0 and v.sets[0] is not v.sets[1]:dist[9,:,:128]=1e6
        if j==2 and v.sets[0] is not v.sets[1]:
            dist[0,:,:64]=1e6
            dist[0,:,128:]=1e6
        v.nt[lo:hi]=dist.argmin(axis=2)

def compile_all(preview=False):
    banks=[]
    def page(tile):
        data=pack(tile)
        assert len(data)==1024
        if data not in banks:banks.append(data)
        return banks.index(data)
    page(font())
    frames={(s,i):Frame(s,i) for s,count in POSES.items() for i in range(count)}
    groups={'title':['title','black'],'shop':['wide','work','raise','clasp','duo'],
            'bust':['medium'],'swing':['swing'],'head':['close'],'board':['chop'],'links':['macro']}
    for group,styles in groups.items():
        subset=[v for (s,i),v in frames.items() if s in styles]
        assign_group(group,subset)
        for frame in subset:
            map_static(frame)
            frame.ids=[[page(k) for k in region] for region in frame.sets]
        print(group,len(banks))
    # Pack five equivalent CHR pages for each group of simultaneous lip tiles.
    boxes=[]
    for frame in sorted(frames.values(),key=lambda f:-len(f.change)):
        keys=set(frame.change.values())
        if not keys:continue
        available=[b for b in boxes if len(b|keys)<=64]
        if available:
            box=min(available,key=lambda b:(len(keys-b),-len(b)))
        else:
            box=set();boxes.append(box)
        box.update(keys)
        frame.box=box
    mouths_per_box={}
    for b in boxes:
        labels=sorted(b)
        tiles=np.array([np.frombuffer(k,np.uint8).reshape(5,64) for k in labels])
        pages=[page(np.pad(tiles[:,i],((0,64-len(labels)),(0,0)))) for i in range(5)]
        mouths_per_box[id(b)]=(labels,pages)
    print('Lip groups',list(map(len,boxes)),len(banks),'pages total')
    maps=[];poses={}
    splits=np.zeros((6,64),np.uint8)
    for i,(key,v) in enumerate(frames.items()):
        pages=[0]*5
        if v.change:
            labels,pages=mouths_per_box[id(v.box)]
            for pos,pattern in v.change.items():
                v.nt.flat[pos]=192+labels.index(pattern)
        top,mid,bot=v.ids
        splits[:,i]=mid+bot
        poses[key]=(i,top,pages)
        maps.append(v.nt.tobytes()+v.attrs)
    if preview:
        return frames
    assert len(banks)<=256 and len(maps)<=64
    Path('.work/splits.bin').write_bytes(splits.tobytes())
    return b''.join(banks).ljust(262144,b'\0'),b''.join(maps).ljust(73728,b'\0'),poses

def inspect(v,value):
    tiles=[]
    for j in range(30):
        bank=np.vstack(v.sets[0 if j<10 else 1 if j<19 else 2])
        for i,slot in enumerate(v.nt[j]):
            if slot<192:tile=bank[slot]
            else:tile=np.frombuffer(v.change[32*j+i],np.uint8).reshape(5,64)[value]
            tiles.append(tile)
    image=np.array(tiles).reshape(30,32,8,8).transpose(0,2,1,3).reshape(240,256)
    image+=4*v.pal.repeat(16,0).repeat(16,1)[:240].astype('uint8')
    return Image.fromarray(np.array(RGB,np.uint8)[image])

if __name__=='__main__':
    data=compile_all(True)
    for name,ids in [('shop',[('wide',5),('work',2),('raise',3),('clasp',1),('raise',5),
                     ('duo',0),('duo',3),('medium',4),('swing',1),('chop',0),('macro',3),('title',0)]),
                     ('turn',[('close',i) for i in range(9)])]:
        im=Image.new('RGB',(768,208*(len(ids)//3)))
        for i,key in enumerate(ids):
            im.paste(inspect(data[key],[2,1,3,4,0][i%5]).crop((0,0,256,208)),(256*(i%3),208*(i//3)))
        im.save('.work/'+name+'.png')
