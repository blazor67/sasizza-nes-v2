"""Run one whole loop with a local libretro NES core and inspect the CPU RAM.
Usage: python check.py PATH_TO_CORE [--capture]
"""
import hashlib,argparse,ctypes as ct,os,wave
from pathlib import Path
import numpy as np
from PIL import Image

class Game(ct.Structure):
    _fields_=[('path',ct.c_char_p),('data',ct.c_void_p),('size',ct.c_size_t),('meta',ct.c_char_p)]

class AV(ct.Structure):
    _fields_=[('width',ct.c_uint),('height',ct.c_uint),('maxw',ct.c_uint),('maxh',ct.c_uint),
              ('aspect',ct.c_float),('fps',ct.c_double),('rate',ct.c_double)]

def run(core,frames,capture,pal,baseline,verify,no_intro=False):
    out=Path('.work') if capture else Path('.work')/Path(core).stem
    core=ct.CDLL(str(Path(core).resolve()))
    out.mkdir(exist_ok=True)
    pixels=0
    count=0
    screen=None
    sound=[]
    directory=ct.create_string_buffer(os.fsencode(str(out.resolve())))
    @ct.CFUNCTYPE(ct.c_bool,ct.c_uint,ct.c_void_p)
    def environment(op,data):
        nonlocal pixels
        if op==10:
            pixels=ct.c_int.from_address(data).value
            return True
        if op in [9,31,30]:
            ct.c_void_p.from_address(data).value=ct.addressof(directory)
            return True
        if op in [11,16,18]:return True
        if op==3:
            ct.c_bool.from_address(data).value=True
            return True
        return False
    @ct.CFUNCTYPE(None,ct.c_void_p,ct.c_uint,ct.c_uint,ct.c_size_t)
    def video(ptr,w,h,pitch):
        nonlocal screen
        if not ptr:return
        if not (capture or verify) and count%30!=0:return
        length=4 if pixels==1 else 2
        a=np.frombuffer(ct.string_at(ptr,pitch*h),dtype='uint'+str(length*8)).reshape(h,-1)[:,:w]
        if pixels==1:
            screen=a.astype('<u4').view(np.uint8).reshape(h,w,4)[:,:,2::-1].copy()
        else:
            screen=np.stack([a>>(11 if pixels==2 else 10)<<3,
                (a>>5)<<(2 if pixels==2 else 3),a<<3],axis=-1).astype('uint8')
    @ct.CFUNCTYPE(ct.c_size_t,ct.c_void_p,ct.c_size_t)
    def audio(ptr,n):
        sound.append(ct.string_at(ptr,n*4))
        return n
    @ct.CFUNCTYPE(None,ct.c_short,ct.c_short)
    def sample(l,r):
        sound.append(np.array([l,r],dtype='<i2').tobytes())
    @ct.CFUNCTYPE(None)
    def poll():pass
    @ct.CFUNCTYPE(ct.c_short,ct.c_uint,ct.c_uint,ct.c_uint,ct.c_uint)
    def state(*a):return 0
    for func,cb in [('environment',environment),('video_refresh',video),('audio_sample_batch',audio),
                    ('audio_sample',sample),('input_poll',poll),('input_state',state)]:
        getattr(core,'retro_set_'+func)(cb)
    core.retro_init()
    stem='../sasizza-nes/A-Sasizza' if baseline else 'A-Sasizza-v2'
    if no_intro:stem+='-No-Intro'
    path=Path(stem+('-PAL' if pal else '')+'.nes').resolve()
    data=path.read_bytes()
    if verify:
        from audit import FCEUmm
        assert not baseline
        checker=FCEUmm(data)
    rom=ct.create_string_buffer(data)
    game=Game(os.fsencode(str(path)),ct.addressof(rom),len(data),None)
    core.retro_load_game.restype=ct.c_bool
    assert core.retro_load_game(ct.byref(game))
    core.retro_get_memory_data.restype=ct.c_void_p
    ram=core.retro_get_memory_data(2)
    av=AV()
    core.retro_get_system_av_info(ct.byref(av))
    print(av.width,av.height,av.fps,av.rate,'NTSC' if core.retro_get_region()==0 else 'PAL',flush=True)
    assert ram and core.retro_get_memory_size(2)>=2048 and core.retro_get_region()==int(pal)
    pos=None
    pictures=0
    from audit import score_length
    length=score_length(data)
    raw=open(out/'video.rgb','wb') if capture else None
    stamps={60,210,390,650,840,1030,1530,1820,2100,2250,2310,2460,2670,2980,3370,
            3800,4410,4900,5260,5760,6540,7350,8170,9150,10320,11040,11820,12240,12660,12930}
    for count in range(frames):
        core.retro_run()
        block=ct.string_at(ram+0x20,35)
        current=block[34]*256+((block[33]-128)*256+block[32])//32
        if count>=6:
            assert 0<=current<length and (pos is None or current==(pos+1)%length),(count,pos,current,block.hex())
            pos=current
            assert block[:32]==data[16+32*((current-1)%length):16+32*((current-1)%length+1)],(count,current,block.hex())
        if screen is not None:
            if verify and count>=6:checker.compare(current-2,screen)
            if count in stamps:Image.fromarray(screen).save(out/f'frame{count}.png')
            if raw is not None:
                raw.write(screen.tobytes())
                pictures+=1
    if raw:
        raw.close()
        assert frames==pictures
    with wave.open(str(out/'console.wav'),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(round(av.rate))
        f.writeframes(b''.join(sound))
    assert len(sound)>0
    print(path.name,'audio SHA256',hashlib.sha256(b''.join(sound)).hexdigest())
    print('OK',frames,'frames, position',pos,'screen',screen.shape,'captured',pictures,flush=True)
    core.retro_unload_game()
    core.retro_deinit()

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('core')
    args.add_argument('--frames',type=int,default=12980)
    args.add_argument('--capture',action='store_true')
    args.add_argument('--pal', action='store_true')
    edition=args.add_mutually_exclusive_group()
    edition.add_argument('--baseline', action='store_true')
    edition.add_argument('--no-intro', action='store_true')
    args.add_argument('--verify',action='store_true',help='check default FCEUmm framebuffer against ROM')
    a=args.parse_args()
    run(a.core,a.frames,a.capture,a.pal,a.baseline,a.verify,a.no_intro)
