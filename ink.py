"""Drawing tools for the four inks of each NES attribute region."""
from PIL import Image, ImageDraw
from letters import glyphs, ALPHABET
from math import hypot

# Palette tags identify the desired ink. Zero is shared between palettes.
K=0
UMBER,ROSE,HONEY=1,2,3
INDIGO,SLATE,LINEN=5,6,7
WINE,RED,CREAM=9,10,11
PINE,JADE,BRASS=13,14,15
PAL=bytes.fromhex('0f 07 26 37  0f 02 21 30  0f 06 16 36  0f 0c 1c 38')
RGB=[(12,10,18),(110,47,5),(255,125,99),(255,204,147),
     (12,10,18),(18,24,142),(100,168,255),(254,253,248),
     (12,10,18),(121,22,6),(213,51,9),(255,182,162),
     (12,10,18),(0,61,83),(0,136,157),(248,217,113)]

class Ink:
    def __init__(self,w=256,h=240,bg=0,im=None,project=None):
        self.im=Image.new('L',(w,h),bg) if im is None else im
        self.pen=ImageDraw.Draw(self.im)
        self.project=project or (lambda x,y:(x,y))
        self.patch=None
        self.fixed={}
    def point(self,x,y):
        a,b=self.project(x,y)
        return round(a),round(b)
    def local(self,f):
        return Ink(im=self.im,project=lambda x,y:self.project(*f(x,y)))
    def coords(self,path):
        return [self.point(x,y) for x,y in zip(path[::2],path[1::2])]
    def fill(self,ink,*path):
        self.pen.polygon(self.coords(path),ink)
    def line(self,ink,*path,w=1):
        self.pen.line(self.coords(path),ink,width=w,joint='curve')
    def edge(self,ink,*path,c=0):
        self.pen.polygon(self.coords(path),ink,c)
    def rect(self,ink,x,y,w,h):
        self.fill(ink,x,y,x+w-1,y,x+w-1,y+h-1,x,y+h-1)
    def text(self,msg,x,y,c,s=1,thick=0,mid=True):
        if mid:x-=(s*(6*len(msg)-1)+thick)//2
        for char in msg:
            for j,row in enumerate(bytes.fromhex(glyphs[char])):
                for i in range(5):
                    if row&(16>>i):self.rect(c,x+i*s,y+j*s,s+thick,s)
            x+=6*s
    def lock(self,p,x,y,w,h):
        for j in range(max(y//16,0),min((y+h+15)//16,15)):
            for i in range(max(x//16,0),min((x+w+15)//16,16)):
                self.fixed[j,i]=p
