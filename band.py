"""Arrangement for the four tonal/percussion channels of the NTSC 2A03."""
import numpy as np
from voice import FPS, FRAMES, CPU

BEAT=.605
START=5.34


# Two beats per chord. MIDI pitches for the alternating bass and the guitar voicing.
VOICINGS={
    'a':(45,40,60,64,69),'e':(40,47,59,64,67),'b':(35,42,57,63,66),
    'E':(40,44,59,64,68),'d':(40,38,59,62,67),'t':(40,35,55,59,64),
    'f':(41,48,57,60,65),'r':(50,48,57,60,65),'g':(46,43,58,62,67),
    'c':(36,43,58,60,64),'C':(43,48,55,60,64),'B':(34,41,58,62,65),
    'p':(41,49,57,60,65),'z':(40,49,57,60,65),'q':(40,48,57,60,65)
}
INTRO='aa ee bb eE aa ee bb dt'
VERSE='ee eb bb be ee eE ae bt'
CHORUS='ee eb bb bt te eE ae be'
BRIDGE='fr fg cC cf'
CHANGES=''.join((INTRO,VERSE,CHORUS)*3+(BRIDGE,'fr fg Bp cz gq cC')).replace(' ','')
assert len(CHANGES)==164

def arrange():
    out = np.zeros((FRAMES,10),np.uint8)
    out[:,[0,3]]=0xb0
    out[:,8]=0x30
    time=np.arange(FRAMES)/FPS
    def window(t,seconds):
        a,b=np.searchsorted(time,[t,t+seconds])
        return slice(a,b),time[a:b]-t
    def period(n,div):
        return np.rint(CPU/div/(440*2**((n-69)/12))-1).astype(int).clip(8,2047)
    def pulse(k,t,d,n,vol,duty=1,decay=1.5,bend=0.):
        s,u=window(t,d)
        if not len(u):return
        amp=np.maximum(1,np.rint(vol*np.exp(-decay*u)))
        vibr=np.sin(2*np.pi*5.5*u)*np.minimum(.1,u*.48)
        pitch=n+vibr+bend*np.exp(-u*47)
        p=period(pitch,16)
        out[s,k]=duty*64+48+amp
        out[s,k+1]=p%256
        out[s,k+2]=p//256
    def bass(t,d,n):
        s,u=window(t,d)
        p=int(period(n,32))
        out[s,6]=p%256
        out[s,7]=128+p//256
    def hit(t,d,vol,rate):
        s,u=window(t,d)
        out[s,8]=48+np.rint(vol*np.exp(-u*3/d))
        out[s,9]=rate
    for j,key in enumerate(CHANGES):
        for k in range(2):
            b=2*j+k
            t=START+b*BEAT
            if t>202.58 or (j%48==15 and j<144 and k):continue
            notes=VOICINGS[key]
            bass(t,.35 if k else .27,notes[k])
            if j>=144 and b%2:
                bass(t+.328,.18,notes[k]+12)
            hit(t,.075,4 if k else 5,11)
            hit(t+.147,.045,2,2)
            hit(t+.299,.124,5 if k else 4,6)
            hit(t+.449,.05,2,3)
            for i,n in enumerate(notes[2:]):
                pulse(3,t+.284+i*.039,.043 if i<2 else .081,n,5-i,2,7)
            pulse(3,t+.012,.125,notes[2],3,1,11)
    # Solo lines transcribed from the supplied video. Each character spans a sixteenth.
    # Dashes hold a note. Dots rest. The ornaments below use eighths of a beat.
    pipes={'a':69,'b':71,'c':72,'d':74,'e':76,'g':67,'x':66,'h':68,'f':65,
           'u':70,'v':79,'w':81,'k':78,'l':83,'m':84,'z':75,'i':77,
           'r':64,'s':62,'t':60,'n':58,'o':57,'y':61,'j':63}
    def solo(t,pattern,vol=8,duty=1,step=BEAT/4):
        pat=pattern.replace(' ','')
        for i,ch in enumerate(pat):
            if ch in '.-':continue
            end=i+1
            while end<len(pat) and pat[end]=='-':end+=1
            d=(end-i)*step
            pulse(0,t+i*step,d*.92,pipes[ch],vol,duty,1.05,-.38)
    for base in (0,96,192):
        t=START+base*BEAT
        if not base:solo(t-6*BEAT/4,'e.e.d.')
        for second in (0,1):
            u=t+16*second*BEAT
            solo(u,'c--b ab-c c-e. e.c-')
            solo(u+BEAT*4,'b--a ga-b b-b. b.c.')
            solo(u+BEAT*8,'b--x -g-a -ba- g-x-' if second else 'b--x -g-a -ba- g-a-')
            if not second:
                solo(u+BEAT*12,'b-b-b-b-b-b-b-b-b-b-',step=BEAT/8)
                solo(u+BEAT*14.5,'e.e.d.')
            else:
                solo(u+BEAT*12,'g-a- x-g- b--- -...')
                pulse(3,u+BEAT*14,.675,67,6,2)
        for block in (32,64):
            start=t+block*BEAT
            for b,fill in [(2.4,'l.kv'),(6.4,'kl.z'),(10.4,'ku.k'),(14.5,'vb.v'),
                           (18.5,'w.l.'),(22.5,'i-e.'),(26.5,'v.b.'),(30.4,'b-e-')]:
                if block==64 and b>29:continue
                solo(start+b*BEAT,fill,4,2)
            if block==64:solo(start+30.5*BEAT,'e.e.d.' if base!=192 else 'a.g.f.',6)
    # Guitar break and the modulation in the last refrain.
    for i,pat in enumerate(['a--. c--. f--. c---','a--. f-dc d-i- -...','i--- -c.. u--c -g-.',
                            'g--- r-u- -c-e -i-v','v--. u--- a-c. a---']):
        solo(179.58+i*4*BEAT,pat,7,2)
    for i,pat in enumerate(['i-c- a-c- r-g- c-f-','r-j- s-y- y--- --..','t..f ....']):
        solo(204.55+i*4*BEAT,pat,8,2)
    for i,n in enumerate([46,38,41,45,36,40,41,34,37,37,36,41]):
        t=203.78+i*.51
        bass(t,.32,n)
        hit(t,.11,4,5)
        pulse(3,t,.18,n+24,5,1,6)
    for t,n in [(209.53,60),(209.92,65)]:
        pulse(0,t,.19,n,8,2,4)
        pulse(3,t,.2,n+4,6,2,4)
        hit(t,.17,6,8)
        bass(t,.23,n-24)
    return out
