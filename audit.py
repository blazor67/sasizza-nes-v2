"""Cross-check the V2 artwork, cartridge and libretro framebuffer."""
from functools import lru_cache
from pathlib import Path
import numpy as np


def score_length(data):
    # The PPU control byte is always $90 or $91. PRG padding is zero.
    control=data[16+19:16+51*8192:32].rstrip(b'\x00')
    assert control and len(control)%16==0 and set(control)=={144,145}
    return len(control)


def expand(pages):
    raw=np.frombuffer(pages,np.uint8).reshape(-1,64,2,8,1)
    bits=np.unpackbits(raw,axis=4)
    return bits[:,:,0]+2*bits[:,:,1]


class Screen:
    """Decode the actual ROM, independently of the 6502 and emulator PPU."""
    def __init__(self,data):
        n=score_length(data)
        self.score=np.frombuffer(data,np.uint8,n*32,16).reshape(n,32)
        self.pages=expand(data[16+524288:])
        self.maps=np.frombuffer(data,np.uint8,9*8192,16+51*8192).reshape(-1,1024)
        self.captions=np.frombuffer(data,np.uint8,8192,16+60*8192).reshape(-1,32)
        self.splits=np.fromfile('.work/splits.bin',np.uint8).reshape(6,64)
        assert self.splits.tobytes() in data[16+62*8192:16+64*8192]

    @lru_cache(maxsize=384)
    def draw(self,i,top):
        m=self.maps[i]
        attr=m[960:].reshape(8,8).repeat(2,0).repeat(2,1)
        shift=np.tile([[0,2],[4,6]],(8,8))
        pal=((attr>>shift)&3).repeat(16,0).repeat(16,1)[:240]
        nt=m[:960].reshape(30,32)
        banks=[top,(*self.splits[:3,i],top[3]),(*self.splits[3:,i],0)]
        ids=np.repeat(banks,[10,9,11],axis=0)
        data=self.pages[ids[np.arange(30)[:,None],nt//64],nt%64]
        image=data.transpose(0,2,1,3).reshape(240,256)
        return np.where(image==0,0,image+4*pal).astype(np.uint8)

    def at(self,index):
        rows=self.score
        n=index%len(rows)
        frame=int(rows[(n+1)%len(rows),29])
        top=tuple(rows[n,15:19])
        cue=rows[n//8*8-2,27:29]
        line=(int(cue[1])-128)*8+int(cue[0])//32 if cue[1] else 0
        return frame,top,line,int(rows[n,21])

    def image(self,i,top,line):
        a=self.draw(i,top).copy()
        glyphs=self.pages[0,self.captions[line]%64].transpose(1,0,2).reshape(8,256)
        a[208:216]=np.where(glyphs==0,0,glyphs+4)
        return a


# Default FCEUmm XRGB8888 colour table for the sixteen palette slots in ink.py.
RGB=np.array([[16,16,16],[98,22,0],[255,120,120],[255,212,168],
              [16,16,16],[0,0,168],[76,160,255],[255,255,255],
              [16,16,16],[112,0,0],[208,32,32],[255,196,196],
              [16,16,16],[0,64,96],[0,116,156],[255,232,144]],np.uint8)


class FCEUmm(Screen):
    @lru_cache(maxsize=256)
    def rgb(self,i,top,line):
        return RGB[self.image(i,top,line)]

    def compare(self,index,actual):
        i,top,line,y=self.at(index)
        # Exclude only the wrap into the next nametable at the bottom.
        expected=self.rgb(i,top,line)[y:]
        if not np.array_equal(expected,actual[:240-y]):
            bad=np.argwhere(np.any(expected!=actual[:240-y],axis=2))
            r,c=bad[0]
            raise AssertionError((index,i,len(bad),r,c,expected[r,c],actual[r,c]))


def test_no_intro():
    for suffix in ('','-PAL'):
        base='A-Sasizza-v2'
        def load(tag):
            rom=Path(base+tag+suffix+'.nes').read_bytes()
            return np.frombuffer(rom,np.uint8,32*score_length(rom),16).reshape(-1,32)
        old,new=load(''),load('-No-Intro')
        active=(old[:,0]&15)|(old[:,3]&15)|(old[:,7]&128)|(old[:,8]&15)
        first=int(np.flatnonzero(active)[0])
        assert first+len(new)>np.flatnonzero(active)[-1]
        assert np.array_equal(old[first:first+len(new),:15],new[:,:15])
        store=int(np.flatnonzero(old[:,29]>1)[0])-1
        assert np.all(new[1:store-first+1,29]>1)
        def cues(rows):
            pointers=rows[6::8,27:29].copy()
            return pointers[np.r_[True,np.any(pointers[1:]!=pointers[:-1],axis=1)]]
        assert np.array_equal(cues(old),cues(new))
        print('No Intro',suffix or 'NTSC','first note',first,'all instrument and voice events match')


def test():
    from tiles import compile_all
    from face import mouths
    from art import shot
    from ink import PAL
    chars,maps,poses=compile_all()
    checks=0
    for suffix in ('','-PAL'):
        name='A-Sasizza-v2'+suffix+'.nes'
        data=Path(name).read_bytes()
        assert data[16+524288:]==chars and data[16+51*8192:16+60*8192]==maps
        assert data[16+62*8192+0x1140:16+62*8192+0x1150]==PAL
        cart=Screen(data)
        for key,(i,base,faces) in poses.items():
            ref=shot(*key)
            if ref.patch is None:continue
            base_image=np.array(ref.im)%4
            masks=mouths(ref.patch)
            region=(masks!=255).any(axis=0)
            for k,face in enumerate(faces):
                img=cart.draw(i,(*base,face))
                assert np.array_equal(img[ref.nose],base_image[ref.nose]),(key,k,'nose')
                pixels=np.where(masks[k]==255,base_image,masks[k])
                assert np.array_equal(img[region],pixels[region]),(key,k,'lips')
                if k==0:rest=img
                else:assert np.all(rest[~region]==img[~region]),(key,k,'outside lip mask')
                checks+=1
        earlier=Path('../sasizza-nes/A-Sasizza'+suffix+'.nes')
        if earlier.exists():
            old=earlier.read_bytes()
            controls=np.frombuffer(old,np.uint8,cart.score.size,16).reshape(-1,32)
            assert np.array_equal(controls[:,:15],cart.score[:,:15])
            assert data[16+61*8192:16+62*8192+0x1140]==old[16+61*8192:16+62*8192+0x1140]
    print('OK',checks,'cartridge lip poses, nose colours and pixels outside lip mask')

if __name__=='__main__':
    import sys
    if '--no-intro' in sys.argv:test_no_intro()
    else:test()
