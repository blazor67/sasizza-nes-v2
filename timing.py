"""Exercise the actual ROM NMI code, including mapper writes, using py65.
Emulates the CPU only. The full-loop video test is in check.py.
"""
from pathlib import Path
from itertools import product
from py65.devices.mpu6502 import MPU

class Bus(list):
    def __init__(self, prg):
        super().__init__([0]*65536)
        self.prg=prg
        self[0xa000:]=prg[61*8192:]
        self.writes=[]
        self.reg=6
    def __setitem__(self,address,value):
        if isinstance(address,int) and address>=0x2000:
            self.writes.append((self.cpu.processorCycles,address,value))
            if address==0x8000:self.reg=value
            if address==0x8001 and self.reg==6:
                self[0x8000:0xa000]=self.prg[value*8192:(value+1)*8192]
        else:
            super().__setitem__(address,value)

def test(path):
    rom=Path(path).read_bytes()
    pal=rom[12]==1
    assert len(rom)==786448 and rom[:4]==b'NES\x1a'
    prg=rom[16:16+524288]
    from audit import score_length
    frames=score_length(rom)
    clocks,count=(33247,132) if pal else (29780,118)
    ppu_deadline=7459 if pal else 2273
    costs=set(); last_ppu=set(); intervals=set()
    # Test all score pointer paths, both caption cases, both high-byte
    # writes on either pulse, and unvoiced, voiced and high-pitch samples.
    switches=[set(),set()]
    which=(3,255,frames-61,frames-9,frames-1)
    for idx,cap,high,step in product(which,(False,True),range(4),(0,7,13)):
        mem=Bus(prg)
        cpu=MPU(memory=mem,pc=int.from_bytes(prg[-6:-4],'little'))
        mem.cpu=cpu
        mem[32:64]=prg[idx*32:idx*32+32]
        mem[0x3b:0x3d]=[224,129 if cap else 0]
        mem[0x40:0x43]=[idx*32%256,128+idx%256//8,idx//256]
        mem[0x46]=mem[0x48]=160
        mem[0x49]=mem[0x4a]=63
        mem[0x4f]=mem[0x22]^(high&1)
        mem[0x50]=mem[0x25]^(high>>1)
        # Interpose a test record at the addressed score slot.
        src=bytearray(prg)
        src[idx*32+10:idx*32+15]=bytes([0,step,192,191,207])
        mem.prg=src
        mem[0x8001]=mem[0x36]
        while mem[cpu.pc]!=0x40 and cpu.processorCycles<clocks:
            cpu.step()
        # Including up to 2 clocks to finish JMP, 7 to enter NMI and 6 for RTI.
        costs.add(cpu.processorCycles+9+6)
        last_ppu.add(max(t+4+9 for t,a,_ in mem.writes if 0x2000<=a<0x2008))
        points=[t for t,a,_ in mem.writes if a==0x4011]
        assert len(points)==count and cpu.x==count
        assert sum(a==0x2007 for _,a,_ in mem.writes)==128
        assert not any(a==0x4014 for _,a,_ in mem.writes)
        assert mem[0x42]*256+(mem[0x41]-128)*8+mem[0x40]//32==(idx+1)%frames
        intervals.update(b-a for a,b in zip(points,points[1:]))
        # Include the 7..9-clock interrupt latency, camera scroll,
        # and early nametable prefetch in the seam bounds.
        reg=6
        writes=[]
        for t,address,val in mem.writes:
            if address==0x8000:reg=val
            if address==0x8001 and reg in (2,3,4,5):writes.append((t+4,reg))
        assert [r for t,r in writes]==[2,3,4,5,2,3,4,2,3,4,5] and reg==6
        for rail,region in enumerate((writes[4:7],writes[7:])):
            for t,reg in region:
                for lag,scroll,prefetch in [(7,0,0),(9,3,22)]:
                    scan=((t+lag)*(3.2 if pal else 3)+prefetch)/341-(71 if pal else 21)+scroll
                    assert 72+80*rail<=scan<80+80*rail,(pal,rail,t,scan)
                    switches[rail].add(scan)
    assert max(costs)<clocks and max(last_ppu)<ppu_deadline
    print('CHR windows with scroll',[(round(min(s),2),round(max(s),2)) for s in switches])
    print(path, 'NMI',sorted(costs),'last PPU',sorted(last_ppu),'DAC',count,
          'cycles within NMI',sorted(intervals),'minimum frame slack',clocks-max(costs))

if __name__=='__main__':
    import sys
    stem='A-Sasizza-v2'+('-No-Intro' if '--no-intro' in sys.argv else '')
    test(stem+'.nes')
    test(stem+'-PAL.nes')
