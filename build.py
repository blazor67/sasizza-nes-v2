"""Compile the scene score and the APU parts into a mapper 4 image."""
from math import sin,cos,pi
from pathlib import Path
import os,shutil,subprocess
import numpy as np
import sys
if '--pal' in sys.argv:os.environ['SASIZZA_TV']='PAL'
from voice import BASE,FRAMES,FPS,SAMPLES,PAL_MODE,instruments
from band import BEAT,arrange
from art import PAL,ALPHABET
from tiles import compile_all,POSES

# Timecodes in the supplied edit. The close-ups use additional yaw poses.
CUTS=[
(0,'black'),(.55,'title'),(5.45,'work'),(10.3,'wide'),(11.9,'work'),
(15.7,'swing'),(18.6,'work'),(23.95,'wide'),(25.15,'macro'),(28,'swing'),
(30.5,'wide'),(33.8,'raise'),(36.35,'medium'),(37.48,'close'),
(39.35,'duo'),(43.55,'raise'),(46,'wide'),(48.42,'close'),(50.9,'work'),
(53,'wide'),(56.7,'raise'),(59.3,'medium'),(61.72,'chop'),(66.67,'duo'),
(68.05,'swing'),(69.7,'macro'),(74.09,'medium'),(77.9,'swing'),(80,'medium'),
(82.36,'wide'),(86.7,'raise'),(89.14,'wide'),(91.8,'medium'),(95.2,'clasp'),
(98.8,'raise'),(101.65,'wide'),(104.2,'medium'),(106.51,'close'),
(108.85,'wide'),(111.35,'raise'),(114.9,'wide'),(116.8,'raise'),
(119.1,'swing'),(123.4,'work'),(125.1,'macro'),(126.85,'swing'),
(130.4,'medium'),(133.48,'duo'),(137.35,'chop'),(138.65,'duo'),
(140.37,'wide'),(145.46,'medium'),(148.15,'wide'),(150.57,'wide'),(152.64,'clasp'),
(154.7,'medium'),(157.49,'raise'),(158.35,'clasp'),(159.75,'wide'),(162,'raise'),
(165,'swing'),(168.5,'macro'),(170.2,'swing'),(172.24,'clasp'),
(174.87,'wide'),(178.68,'swing'),(181.25,'duo'),(184.1,'work'),
(185.6,'duo'),(187.2,'swing'),(189.48,'wide'),(191.6,'work'),
(194.25,'medium'),(196.32,'wide'),(198.55,'clasp'),(200.6,'raise'),
(202.07,'clasp'),(203.19,'raise'),(205.13,'medium'),(206.5,'wide'),(208.65,'title'),(214.9,'black')]

def pose(t):
    start,style=max(c for c in CUTS if c[0]<=t)
    u=t-start
    beat=(t-5.34)/BEAT
    if style=='black':return style,0
    if style=='title':return style,0
    if style=='chop':
        n=(4,4,3,1,0,0,2,3)[int(8*beat)%8]
    elif style=='close':
        # The first close shot leans towards the other butcher, the
        # following cuts turn back from the rail and towards the audience.
        if start<39:n=round(6.5+1.5*cos(u*1.95))
        elif start<50:n=round(4-3.9*sin(u*2.7))
        else:n=round(4+3.9*sin(u*2.6-.9))
    elif style in ('medium','swing'):
        n=round((POSES[style]-1)*(.5-.49*cos(u*(2.5 if style=='medium' else 4))))
    elif style=='work':
        n=round(3.5-3.45*cos(3.8*u))
    elif style=='duo':
        n=(0,1,2,3,3,2,1,0)[int(8*beat)%8]
    elif style=='raise':
        n=round(2.5-2.45*cos(u*2.7))
    elif style=='clasp':
        length=next(t0 for t0,s in CUTS if t0>t)-start
        n=round(2*min(1,u/.62,(length-u)/.72))
    else:n=int((beat if style=='wide' else u*3)*2)%POSES[style]
    return style,n


def lyrics():
    rows=['']
    cues=[(0,0)]
    for stanza in Path('lyrics.txt').read_text(encoding='utf8').strip().split('\n\n'):
        start,*lines=stanza.splitlines()
        t=float(start)
        for line in lines:
            assert len(line)<=32 and set(line.upper())<=set(ALPHABET),line
            rows.append(line.upper())
            cues.append((t,len(rows)-1))
            t+=4*BEAT
        cues.append((min(t,205.35),0))
    blob=b''.join(bytes(224+ALPHABET.index(c) for c in row.center(32)) for row in rows)
    return blob.ljust(8192,b'\0'),cues

def assemble():
    if shutil.which('ca65') and shutil.which('ld65'):
        subprocess.run(['ca65','../player.s','-I','.','--bin-include-dir','.','-g','-o','code.o'],cwd='.work',check=True)
        subprocess.run(['ld65','-C','../player.cfg','-o','code.bin','-Ln','code.lbl','code.o'],cwd='.work',check=True)
    else:
        subprocess.run(['node','asm.mjs'],check=True)
    code=Path('.work/code.bin').read_bytes()
    assert len(code)==16384
    return code

def build(no_intro=False):
    os.chdir(BASE)
    work=Path('.work')
    work.mkdir(exist_ok=True)
    grains,filters,controls,jaw=instruments()
    chars,maps,poses=compile_all()
    captions,cues=lyrics()
    band=arrange()
    # Align the loop to both nametables. Each record is page-aligned to 32 bytes.
    size=(FRAMES+15)//16*16
    score=np.zeros((size,32),dtype=np.uint8)
    score[:FRAMES,:10]=band
    score[:FRAMES,10:12]=controls[:,:2]
    score[:FRAMES,12]=(controls[:,2]%4)*64
    score[:FRAMES,13]=160+controls[:,2]//4
    score[:FRAMES,14]=192+controls[:,3]
    score[FRAMES:,0:10]=band[0]
    score[FRAMES:,13:15]=[160,192]
    first=0
    if no_intro:
        # The opening solo starts before the first downbeat. Keep the pickup.
        active=(band[:,0]&15)|(band[:,3]&15)|(band[:,7]&128)|(band[:,8]&15)
        first=int(np.flatnonzero(active)[0])
        assert not np.any(score[:first,10:12]) and np.all(score[:first,14]==192)
        # Re-align the two nametables. Trim only silent padding at the end.
        size=(size-first)//16*16
        assert first+size>np.flatnonzero(active)[-1]
        score=score[first:first+size].copy()

    def scene(frame):
        # Extend the first gesture backwards over the notes that used to
        # play under the title. All subsequent cues retain their source times.
        t=(first+frame)/FPS
        if no_intro and t<CUTS[2][0]:
            t=2*CUTS[2][0]-t
        return pose(t)

    for i,row in enumerate(score):
        now=(first+i)/FPS
        shot=scene((i//8)*8)
        mapid,base,faces=poses[shot]
        # load_b will already have fetched the next record at raster time.
        score[(i+1)%size,29]=mapid
        mouth=jaw[min(FRAMES-1,((first+i)//3)*3)]
        row[15:19]=[*base,faces[int(mouth)]]
        visible=i//8%2
        row[19]=144+visible
        if shot[0] not in ('title','black'):
            row[21]=round(1.5+1.4*sin(now*2*pi/BEAT))
        # Fill the other nametable for the next shot, hiding all partial writes.
        ahead=((i//8+1)*8)%size
        idx=poses[scene(ahead)][0]
        part=i%8
        source=8192*(idx//8)+(idx%8)*1024+part*128
        dest=0x2000+1024*(1-visible)+128*part
        row[22:27]=[51+source//8192,source%256,128+source%8192//256,dest//256,dest%256]
        if part==6:
            cue=max(c for c in cues if c[0]<=(first+ahead)/FPS)[1]
            row[27:29]=[(cue*32)%256,128+cue//8]
    assert len(score)<=51*256
    last=len(score)*32
    start_map=poses[scene(0)][0]
    # The unvoiced synthesizer advances its noise index during silent frames.
    seed=first*SAMPLES%256
    (work/'layout.inc').write_text(f'START_MAP={start_map}\nNOISE_START={seed}\nFIRST={49 if PAL_MODE else 30}\nSECOND={83 if PAL_MODE else 66}\nOUTCOUNT={SAMPLES}\nADJUST={5 if PAL_MODE else 0}\nLAST_BANK={last//8192}\nLAST_PAGE={128+last%8192//256}\nLAST_OFFSET={last%256}\n')
    (work/'filters.bin').write_bytes(filters)
    (work/'palette.bin').write_bytes(PAL)
    code=assemble()
    header=b'NES\x1a'+bytes([32,32,0x41,8])+bytes(4)+bytes([int(PAL_MODE),0,0,0])
    prg=score.tobytes().ljust(51*8192,b'\0')+maps+captions+grains+code
    assert len(prg)==524288
    rom=header+prg+chars
    name='A-Sasizza-v2'+('-No-Intro' if no_intro else '')+('-PAL' if PAL_MODE else '')+'.nes'
    Path(name).write_bytes(rom)
    print(name,len(rom),'bytes,',size,'frames,',round(size/FPS,3),'s')

if __name__=='__main__':build('--no-intro' in sys.argv)
