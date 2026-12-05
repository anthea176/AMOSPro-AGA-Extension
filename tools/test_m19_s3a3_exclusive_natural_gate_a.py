#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P9d-derived opt-in I2f/g/h. Real 68k instructions, simulated OS/beam.
The captured LOF is an original read-only fixture, NOT a DMA timing proof."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import test_m19_s3a3_exclusive_raster_gate_a as raster
import test_m19_s3a3_exclusive_swap_gate_a as swap
import test_m19_s3a3_exclusive_stream_gate_a as stream

TRACE_SHA='25a67d33924296c3a01522d3b0a9357d28be22e3841e946ea70fff375830bf38'
WAIT=0x0e41fffe
END=0xfffffffe
f,w,r=swap.f,swap.w,swap.r

class Natural(swap.Machine):
    natural=True

def qualify_raster(code,raw,base):
    m=raster.Machine(code,base)
    n=0
    for y,h in ((0,1),(0,16),(0,256),(64,128),(255,1)):
        for x in (0,1,148,255,256,511):
            q=(44,0,256,2,y,h,x)
            n+=m.invoke(0,q,1,result=(-30,WAIT,0,stream.header(x,44+y,44+y+h)))
    for q in ((43,0,256,2,0,256,20),(45,0,256,2,0,256,20),
              (44,0,256,1,0,256,20),(44,0,256,2,0,257,20),
              (44,0,256,2,255,2,20),(44,0,256,2,0,16,512)):
        n+=m.invoke(0,q,0)
    for proof in (0,2,-1):
        n+=m.invoke(0,(44,0,256,2,0,256,20),0,proof=proof)
    for phase in (1,2):
        hdr=unpack_from('>16I',raw,phase*4160)
        assert hdr[:2]==(0x50394431,phase) and hdr[3:6]==(WAIT,0,0xffffffe2)
        assert hdr[7:10]==(4,577,577)
        words=list(unpack_from('>577I',raw,phase*4160+64))
        assert words[:6]==[WAIT,0x01200006,0x012211f8,0x01240006,0x012631f8,0x2201fffe]
        assert words.index(END)==563
        assert sum(0x180<=x>>16<=0x1be for x in words[:563])==512
        p0,p1=0x611f8,0x631f8
        def scan(v,rc,wait=WAIT,reset=0):
            return m.invoke(4,[raster.LIST,len(v),wait,p0,p1,reset],rc,words=v)
        n+=scan(words,1)
        n+=scan(words[:564],1)
        # Bytes beyond CEND are not hardware instructions.
        n+=scan(words[:564]+[0x01200000,0x008a0000],1)
        n+=scan([0x2201fffe]+words,-1)
        n+=scan(words[:5]+[0x2401fffe]+words[6:],-1)
        n+=scan(words[:3]+[0x01800000]+words[3:],-2)
        n+=scan(words[:1]+[words[1]^1]+words[2:],-2)
        n+=scan(words[:563]+[0x01400000]+words[563:],-3)
        n+=scan(words[:563]+[0x00960020]+words[563:],-3)
        n+=scan(words[:563]+[0x008a0000]+words[563:],-3)
        n+=scan(words[:563],-4)
        n+=scan(words[:6],-2)
        n+=scan(words,0,reset=0x2b00)
        n+=scan(words,0,wait=0x4c41fffe)
    assert raw[4160+64:8320]==raw[8320+64:12480]
    print('I2F_NATURAL_TRACE_CPU_PASS',hex(base),n,flush=True)
    return n

def qualify_linked(code,base,words,attach,*,late_attempts=1):
    assert late_attempts in (1,3)
    m=Natural(code,base,words,attach);n=0
    full=['tof','disable','beam','beam','enable']
    for version in (39,40,47):
        for db in (False,True):
            n+=m.setup(44,db,version);n+=m.tx(0,1,1,events=[])
            for i,(h,y,x) in enumerate(((256,0,20),(16,0,255),(128,64,256),(1,255,511))):
                n+=m.stage(h,y,x,11+i)
                n+=m.tx(1,1,2,beams=(6,9),patch=True,events=full)
                n+=m.tx(1,0,2,events=[])
                n+=m.tx(2,0,2,proof=1,events=[])
                n+=m.tx(2,1,1,events=['tof','tof'])
                n+=m.check(1,1)
                if db:
                    m.swap(1-m.rl(w.DB+8),relocate=(i==0))
                    m.l(w.DB+20,3);n+=m.check(2,0)
                    m.l(w.DB+20,0);n+=m.check(2,1);n+=m.check(1,1)
            n+=m.run_retire(1,10,r.LIVE);m.close()
            n+=m.run_retire(1,11,r.DISPOSE,action=2)
            n+=m.tx(3,1,5,events=[]);n+=m.tx(3,1,5,events=[])
            assert m.freed=={'cop','ucl','data',*swap.BANKS[0],*swap.BANKS[1]}
    for top in (30,43,45,48):
        n+=m.prep(top,width=words);n+=m.prepare(0,calls=())
    for fail in ('prefixlate','interpose','dma','badwait','badmove','palette','fmode','startup'):
        n+=m.prep(width=words);n+=m.pack_pair(256,0,20);n+=m.prepare()
        n+=m.invoke(3,-211,3,('make','rethink','tof','tof'),fail)
    n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(256,0,20,3)
    late_events=['tof','disable','beam','enable']*late_attempts
    n+=m.tx(1,0,1,beams=(7,)*late_attempts,events=late_events)
    n+=m.tx(1,0,1,beams=(44,)*late_attempts,events=late_events)
    n+=m.tx(1,1,2,beams=(6,9),patch=True,events=full)
    n+=m.tx(2,1,1)
    for beams in ((0,10),(6,5),(0,0xffffffff)):
        n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(256,0,20,5)
        n+=m.tx(1,-211,3,beams=beams,patch=True,events=full)
        n+=m.tx(2,-211,3,events=[])
    for injection in ('focus_irq','lof_irq','db_irq','ucl_irq','word_irq','opcode_irq','startup_irq'):
        n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(16,0,20,8)
        n+=m.tx(1,-211,3,injection=injection,events=['tof','disable','enable'])
        n+=m.tx(2,-211,3,events=[])
    for upper in (0,0xf000):
        n+=m.setup();m.mark_ucl(upper=upper);n+=m.tx(0,1,1,events=[])
        n+=m.stage(256,0,20,7)
        n+=m.tx(1,1,2,patch=True,events=full)
        n+=m.tx(2,1,1,events=['tof','tof'])
        assert m.rw(f.INS)==0x2001
        assert all(m.rw(f.INS+6*i)==0x2000 for i in range(1,5))
        assert m.rw(f.INS+30)==1
    print('I2GH_NATURAL_CPU_PASS',words*16,attach,hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raster',type=Path)
    p.add_argument('--linked',type=Path)
    p.add_argument('--trace',type=Path,required=True)
    p.add_argument('--words',type=int,choices=(1,2,4),default=4)
    p.add_argument('--attach',type=int,choices=(0,1),default=1)
    a=p.parse_args();raw=a.trace.read_bytes()
    assert len(raw)==16640 and sha256(raw).hexdigest()==TRACE_SHA
    assert a.raster or a.linked
    if a.raster:
        code=a.raster.read_bytes()
        n=sum(qualify_raster(code,raw,b) for b in (0x10000,0x18000))
        print('I2F_NATURAL_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
    if a.linked:
        code=a.linked.read_bytes()
        n=sum(qualify_linked(code,b,a.words,bool(a.attach)) for b in (0x10000,0x18000))
        print('I2GH_NATURAL_PRIVATE_PASS',a.words*16,a.attach,n,len(code),sha256(code).hexdigest(),flush=True)
