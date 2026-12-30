"""Parametric analysis and independent pulse-response bank for the 2A03."""
from pathlib import Path
import numpy as np
import os

PAL_MODE = os.environ.get('SASIZZA_TV')=='PAL'
CPU = 1662607.125 if PAL_MODE else 1789772.727
NTSC_FPS = 1789772.727 / 29780.5
FPS = CPU / 33247.5 if PAL_MODE else NTSC_FPS
SAMPLES = 132 if PAL_MODE else 118
RATE = FPS * SAMPLES
FRAMES = round(215.58 * FPS)
BASE = Path(__file__).resolve().parent

def analyze(path):
    import cv2
    import pyworld
    import soundfile as sf
    from scipy.signal import resample_poly
    from scipy.ndimage import median_filter, gaussian_filter1d
    assert not PAL_MODE, 'Run source analysis in the master NTSC time base'
    data, rate = sf.read(path, always_2d=True)
    x = resample_poly(data.mean(1),16000,rate)
    f,t = pyworld.dio(x,16000,f0_floor=70,f0_ceil=420,frame_period=5,channels_in_octave=3)
    f = pyworld.stonemask(x,f,t,16000)
    env = pyworld.cheaptrick(x,f,t,16000,fft_size=1024)
    tc = (np.arange(FRAMES)+.5)/FPS
    f = median_filter(f,5)[np.round(tc/.005).astype(int)]
    # Coarse spectral envelopes only. Discard phase and the original excitation.
    grid = np.round(np.linspace(0,RATE/2,36)/16000*1024).astype(int)
    sp = gaussian_filter1d(env[:,grid],1.3,axis=0)[np.round(tc/.005).astype(int)]
    sp = .5*np.log(1e-10 + sp)
    sp -= sp.mean(axis=1,keepdims=True)
    ix = np.round(tc[:,None]*16000).astype(int)+np.arange(-165,165)
    w = x[ix.clip(0,len(x)-1)]
    rms = w.std(axis=1)
    treble = np.diff(w).std(axis=1)
    voiced = (f>75)&(rms>.002)
    active = np.zeros(len(tc),bool)
    for begin,end in [(24.20,63.37),(82.25,121.43),(140.26,179.6),(188.62,205.32)]:
        active |= (tc>=begin)&(tc<end)
    voiced &= active
    hiss = active & ~voiced & (treble>.0015)
    cv2.setRNGSeed(1986)
    criteria = (cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_MAX_ITER,80,.001)
    _,labels,centers = cv2.kmeans(sp[voiced].astype('float32'),128,None,criteria,4,cv2.KMEANS_PP_CENTERS)
    codes = np.zeros((FRAMES,4),np.uint8)
    steps = np.rint(65536*np.where(voiced,f,0)/RATE).astype(int)
    codes[:,0]=steps%256
    codes[:,1]=steps//256
    codes[voiced,2]=labels.ravel()
    gain = np.clip(13*(rms/.04)**.58*np.sqrt(215/np.maximum(f,90)),1,15)
    codes[voiced,3]=np.rint(gain[voiced])
    codes[hiss,3]=np.rint(np.clip(7*(treble[hiss]/.013)**.75,1,12))
    # Viseme: jaw aperture from vowel energy, lip rounding from the second formant.
    jaw = np.zeros(FRAMES,np.uint8)
    jaw[hiss]=1
    rounded = (sp[:,7:13].mean(axis=1) > sp[:,16:24].mean(axis=1)+1.55)
    jaw[voiced]=np.where(rms[voiced]>.032,3,np.where(rms[voiced]>.013,2,1))
    jaw[voiced & rounded & (rms>.013)]=4
    jaw=median_filter(jaw,3)
    np.savez_compressed(BASE/'phonemes.npz',controls=codes, envelope=centers, jaw=jaw)

def instruments():
    score = np.load(BASE/'phonemes.npz')
    responses=[]
    for shape in score['envelope']:
        freq=np.linspace(0,RATE/2,129)
        logmag=np.interp(freq,np.linspace(0,NTSC_FPS*118/2,len(shape)),shape)
        # Mild presence boost. Reconstruct the minimum phase impulse of each filter.
        logmag += .35*np.log(1+freq/450)
        logmag[0:4] -= [6,3,1.3,.5]
        c=np.fft.irfft(logmag)
        c[1:128]*=2
        c[129:]=0
        a=np.fft.irfft(np.exp(np.fft.rfft(c)))[:64]
        a[25:] *= np.cos(np.linspace(0,np.pi/2,39))**2
        a/=np.linalg.norm(a)
        responses.append(np.rint(a*107).clip(-94,94).astype('int8'))
    # Signed pulse sums index a soft limiter through the 8-bit Y register.
    y=np.arange(256,dtype='uint8').view('int8')
    tables=np.rint(64+61*np.tanh(y[None,:]*np.arange(16)[:,None]/600)).astype('uint8')
    noise = np.random.default_rng(77).normal(size=257)
    hiss=np.rint(np.diff(noise)*15).clip(-72,72).astype('int8')
    controls,jaw=score['controls'],score['jaw']
    if PAL_MODE:
        sel=np.minimum(len(jaw)-1,np.rint(np.arange(FRAMES)*NTSC_FPS/FPS).astype(int))
        controls,jaw=controls[sel],jaw[sel]
        phase=controls[:,0]+256*controls[:,1].astype(int)
        phase=np.rint(phase*NTSC_FPS*118/RATE).astype(int)
        controls[:,0]=phase%256
        controls[:,1]=phase//256
    return np.array(responses).tobytes(),tables.tobytes()+hiss.tobytes(),controls,jaw

if __name__ == '__main__':
    import sys
    analyze(sys.argv[1])
