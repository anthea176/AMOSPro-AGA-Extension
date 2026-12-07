#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 public Sprite MC68020 execution of the actual linked source island.

Test State/ViewPort mode gate, hidden placement, limit normalization,
intersection, geometry and S2k published collision descriptor. The complete G2384+G4
group is source-built/linked with label receipts stripped from the image.
Only TypeOfMem-span proof is modeled; all other listed functions execute
their real VASM instructions. Not an AMOS Runtime or Compiler test.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from build_m19_g4_sprite_public_link import build,ACTIVE_SHA

CODE=0x10000
STOP=0x20000
FRAME=0x70000
STATE=0x81000
VP=0x82000
CM=0x83000
REC=0x91000
CACHE=0x92000
DESC=0x93000
REQ=0xa0000
OUT=0xa1000
STACK=0xc0000
MASK=0xffffffff
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,
   UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,
   UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,
   UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,
   UC_M68K_REG_A6)
GUARD=b'\xa7'*16

def u32(n):return n&MASK
def i32(n):return n-(1<<32) if n&0x80000000 else n
def rect_pack(l,t,r,b):return (0x80000000|(l<<16)|r,(t<<16)|b)

class CPU:
    def __init__(self,image,meta):
        _,parts,_=unpack_ap20(image)
        self.code=parts[meta['sprite_group']][len(DISPATCH_V2):]
        assert len(self.code)==meta['sprite_bytes']-len(DISPATCH_V2)
        self.symbols=meta['source_symbols']
        self.uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0,0x200000)
        self.uc.mem_write(CODE,self.code)
        self.span_on=True
        self.span_calls=0
        self.uc.hook_add(UC_HOOK_CODE,self.span_hook,begin=CODE+self.symbols['AGSP_I_SPAN'],
                         end=CODE+self.symbols['AGSP_I_SPAN'])

    def put(self,addr,n):self.uc.mem_write(addr,pack('>I',u32(n)))
    def word(self,addr,n):self.uc.mem_write(addr,pack('>H',n&0xffff))
    def get(self,addr):return unpack('>I',self.uc.mem_read(addr,4))[0]
    def data(self,addr,n):return bytes(self.uc.mem_read(addr,n))
    def span_hook(self,uc,addr,size,user):
        self.span_calls+=1
        ptr=uc.reg_read(UC_M68K_REG_A0)
        size=uc.reg_read(UC_M68K_REG_D0)
        valid=self.span_on and ptr==CM and size==52
        uc.reg_write(UC_M68K_REG_D0,int(valid))
        sp=uc.reg_read(UC_M68K_REG_A7)
        dest=self.get(sp)
        uc.reg_write(UC_M68K_REG_A7,sp+4)
        uc.reg_write(UC_M68K_REG_PC,dest)

    def call(self,label,*,regs=None,expected_preserve=()):
        uc=self.uc
        for idx,r in enumerate(D+A):uc.reg_write(r,0x13700000+idx*64)
        regs=regs or {}
        for r,v in regs.items():uc.reg_write(r,u32(v))
        before={r:uc.reg_read(r) for r in expected_preserve}
        uc.reg_write(UC_M68K_REG_SR,0x2000)
        uc.reg_write(UC_M68K_REG_A7,STACK)
        uc.mem_write(STACK-32,bytes(32))
        self.put(STACK,STOP)
        self.put(STACK+4,0xa7c3d29f)
        entry=CODE+self.symbols[label]
        try:
            uc.emu_start(entry,STOP,count=500000)
        except Exception as exc:
            raise AssertionError(('CPU exception',label,hex(uc.reg_read(UC_M68K_REG_PC)))) from exc
        assert uc.reg_read(UC_M68K_REG_PC)==STOP,(label,hex(uc.reg_read(UC_M68K_REG_PC)))
        assert uc.reg_read(UC_M68K_REG_A7)==STACK+4,label
        assert self.get(STACK+4)==0xa7c3d29f,label
        assert all(uc.reg_read(r)==v for r,v in before.items()),(
            label,{r:(v,uc.reg_read(r)) for r,v in before.items()
                  if uc.reg_read(r)!=v})
        return uc.reg_read(UC_M68K_REG_D0)

    def screen(self,w,h,colors=256,cm_count=256,mode=0x5000):
        self.uc.mem_write(STATE,bytes(64))
        self.uc.mem_write(VP,bytes(64))
        self.uc.mem_write(CM,bytes(64))
        self.put(STATE+12,w)
        self.put(STATE+16,h)
        self.put(STATE+20,colors)
        self.word(VP+24,w)
        self.word(VP+26,h)
        self.word(VP+32,mode)
        self.put(VP+4,CM)
        self.uc.mem_write(CM+1,b'\x02')
        self.word(CM+2,cm_count)
        self.uc.mem_write(FRAME,bytes(768))
        self.put(FRAME+24,STATE)
        self.put(FRAME+36,VP)

def test_display(m):
    count=0
    for w,h in ((64,64),(320,256),(352,288),(640,480),(1280,720)):
        for colors in (2,4,16,32,64,256):
            for mode in (0x5000,0x5002):
                m.screen(w,h,colors,256,mode)
                state=m.data(STATE,64);vp=m.data(VP,64);cm=m.data(CM,64)
                before=m.span_calls
                rc=m.call('p2i_display_mode',regs={UC_M68K_REG_A2:FRAME},
                          expected_preserve=D[1:4]+(UC_M68K_REG_A2,))
                assert rc==1,(w,h,colors,mode,rc)
                assert m.span_calls==before+1
                assert m.get(FRAME+44)==CM
                assert m.data(STATE,64)==state
                assert m.data(VP,64)==vp and m.data(CM,64)==cm
                count+=1
    # Invalid depth, crop mismatch, competing Copper ownership,
    # special EHB/HAM/dual playfield and insufficient ColorMap.
    tests=[
       (320,256,3,256,0x5000,'depth not power2'),
       (320,256,1,256,0x5000,'depth1'),
       (320,256,512,256,0x5000,'depth9'),
       (320,256,256,32,0x5000,'ColorMap too small'),
       (320,256,4,4,0x5000,'sprite palette missing'),
       (320,256,4,31,0x5000,'sprite palette 31'),
       (320,256,256,256,0x5800,'HAM'),
       (320,256,256,256,0x5080,'EHB'),
       (320,256,256,256,0x5400,'dual playfield'),
       (320,256,256,256,0x5040,'PFBA'),
       (320,256,256,256,0x4000,'SPRITES bit absent'),
       (15,256,256,256,0x5000,'too narrow'),
       (32768,256,256,256,0x5000,'width out of range'),
       (320,32768,256,256,0x5000,'height out of range'),
       (320,0,256,256,0x5000,'height0'),
    ]
    for w,h,colors,nc,mode,name in tests:
        m.screen(w,h,colors,nc,mode)
        before=m.span_calls
        rc=m.call('p2i_display_mode',regs={UC_M68K_REG_A2:FRAME},
                  expected_preserve=D[1:4]+(UC_M68K_REG_A2,))
        assert rc==0,(name,rc)
        assert m.get(FRAME+44)==0,(name,'CM published on fail')
        assert m.span_calls>=before
        count+=1
    for mutate,label in (
        (lambda: m.word(VP+24,319),'viewport width'),
        (lambda: m.word(VP+26,255),'viewport height'),
        (lambda: m.put(VP+20,0xbeef),'user Copper'),
        (lambda: m.put(VP+4,0),'no ColorMap pointer'),
    ):
        m.screen(320,256)
        mutate()
        assert m.call('p2i_display_mode',regs={UC_M68K_REG_A2:FRAME})==0,label
        count+=1
    m.screen(640,480)
    m.span_on=False
    assert m.call('p2i_display_mode',regs={UC_M68K_REG_A2:FRAME})==0
    m.span_on=True
    count+=1
    print('G4_PUBLIC_DISPLAY_MC68020_PASS',count,flush=True)
    return count

def test_hidden_y(m):
    """Real shared helper; independent signed-WORD MoveSprite clip oracle."""
    count=0
    for height in (1,64,200,256,288,480,720,32766,32767):
        for image_height in (1,16,40,256):
            m.screen(352,height)
            m.uc.mem_write(REC,bytes(96))
            m.put(REC+36,VP)
            m.put(REC+60,image_height)
            before=m.data(REC,96),m.data(VP,64)
            result=m.call('g4_hidden_y',regs={UC_M68K_REG_A3:REC},
                          expected_preserve=D[1:]+A)
            y=i32(result)
            expected=height+1 if height<32767 else -2*image_height-1
            assert y==expected,(height,image_height,y,expected)
            assert -32768<=y<=32767
            for lace in (0,1):
                for descriptor_height in (1,image_height):
                    # The OS compares ss_y and DHeight as signed WORDs,
                    # then tests the WORD sum of y>>LACE and ss_height.
                    bottom=((y>>lace)+descriptor_height)&0xffff
                    assert y>height or bottom&0x8000,(
                        height,image_height,y,lace,descriptor_height)
            assert before==(m.data(REC,96),m.data(VP,64))
            count+=1
    print('G4_PUBLIC_HIDDEN_Y_MC68020_PASS',count,flush=True)
    return count

def normalized(rect,sw,sh):
    x,y,w,h=rect
    if not any(rect):return 1,(0,0)
    if w<=0 or h<=0:return 0,None
    endx=x+w;endy=y+h
    if not -2147483648<=endx<=2147483647:return 0,None
    if not -2147483648<=endy<=2147483647:return 0,None
    l=max(0,x);t=max(0,y);r=min(sw,endx);b=min(sh,endy)
    if l>=r or t>=b:return 1,(0x80000000,0)
    return 1,rect_pack(l,t,r,b)

def test_normalize(m):
    count=0
    for sw,sh in ((320,256),(352,288),(640,480),(1280,720)):
        rects=((0,0,0,0),(0,0,16,16),(-5,12,24,16),
               (-10,-20,64,64),(sw-8,sh-7,25,30),
               (sw+3,0,11,11),(0,sh+2,12,7),
               (-2000,-2000,9,10),(0,0,2147483647,1),
               (2147483647,0,2,2),(0,0,-1,2),
               (0,0,0,5),(-1,-1,1,1),(sw-1,sh-1,1,1))
        for rect in rects:
            m.screen(sw,sh)
            m.uc.mem_write(FRAME+504,pack('>4I',*(u32(x) for x in rect)))
            m.put(FRAME+496,0x6a6a6a6a)
            m.put(FRAME+500,0x3c3c3c3c)
            before=m.data(STATE,64)
            rc=m.call('s2j_normalize',regs={UC_M68K_REG_A2:FRAME})
            want,limits=normalized(rect,sw,sh)
            assert rc==want,(sw,sh,rect,rc,want)
            if limits is None:limits=(0x6a6a6a6a,0x3c3c3c3c)
            got=m.get(FRAME+496),m.get(FRAME+500)
            assert got==limits,(sw,sh,rect,got,limits)
            assert m.data(STATE,64)==before
            count+=1
    print('G4_PUBLIC_LIMIT_NORMALIZE_MC68020_PASS',count,flush=True)
    return count

def test_intersect(m):
    count=0
    for sw,sh in ((320,256),(640,480),(1280,720)):
        cases=((0,0,sw,sh),(4,5,sw-2,sh-3),
               (sw-8,sh-7,sw,sh),(sw,sh,sw,sh))
        for l,t,r,b in cases:
            m.screen(sw,sh)
            m.uc.mem_write(REQ,bytes(52))
            m.put(REQ+28,0);m.put(REQ+32,0)
            m.put(REQ+36,sw);m.put(REQ+40,sh)
            m.put(REQ+44,sw);m.put(REQ+48,sh)
            old=(0,0,sw,sh)
            lr,tb=rect_pack(l,t,r,b)
            rc=m.call('s2j_intersect',regs={UC_M68K_REG_A0:REQ,
                   UC_M68K_REG_D0:lr,UC_M68K_REG_D1:tb})
            assert rc==1,(sw,sh,l,t,r,b,rc)
            new=tuple(m.get(REQ+k) for k in (28,32,36,40))
            expected=(max(0,l),max(0,t),min(sw,r),min(sh,b))
            if expected[0]>=expected[2] or expected[1]>=expected[3]:
                expected=(0,0,0,0)
            assert new==expected,(sw,sh,l,t,r,b,new,expected)
            count+=1
        for invalid in ((0,1),(0x00000010,0),
                        rect_pack(0,0,sw+1,sh),
                        rect_pack(0,0,sw,sh+1),
                        rect_pack(0,sh+1,sw,sh+1),
                        rect_pack(10,0,9,sh)):
            m.screen(sw,sh)
            for k,val in zip((28,32,36,40),(0,0,sw,sh)):m.put(REQ+k,val)
            old=m.data(REQ+28,16)
            rc=m.call('s2j_intersect',regs={UC_M68K_REG_A0:REQ,
                      UC_M68K_REG_D0:invalid[0],UC_M68K_REG_D1:invalid[1]})
            assert rc==0,(sw,sh,invalid,rc)
            assert m.data(REQ+28,16)==old
            count+=1
    print('G4_PUBLIC_LIMIT_INTERSECT_MC68020_PASS',count,flush=True)
    return count

def geometry_receipt(m,sw,sh,w,h,x,y,mode,hx=2,hy=-3):
    request=(x,y,hx,hy,w,h,mode,0,0,sw,sh,sw,sh)
    m.uc.mem_write(REQ,pack('>13I',*(u32(v) for v in request)))
    m.uc.mem_write(OUT,GUARD+bytes(32)+GUARD)
    rc=m.call('AGSP_S2J_GEOMETRY',regs={UC_M68K_REG_A0:REQ,
        UC_M68K_REG_A1:OUT+16},expected_preserve=D[1:]+A)
    assert rc in (1,2,3),(request,rc)
    assert m.data(OUT,16)==GUARD and m.data(OUT+48,16)==GUARD
    result=unpack('>8i',m.data(OUT+16,32))
    return rc,result

def test_descriptor(m):
    count=0
    for sw,sh in ((320,256),(352,288),(640,480),(1280,720)):
        for w in (16,32,64):
            for mode in (0,1,2,3):
                for x,y in ((sw//2,sh//2),(sw-w//2,sh-5),(0,0)):
                    m.screen(sw,sh,colors=16)
                    m.uc.mem_write(REC,bytes(240))
                    m.uc.mem_write(CACHE,bytes(300))
                    m.uc.mem_write(DESC,bytes(64))
                    rc,g=geometry_receipt(m,sw,sh,w,16,x,y,mode)
                    if rc==3:
                        continue
                    px,py,dx,dy,l,t,r,b=g
                    m.put(REC+24,31)
                    m.put(REC+12,w);m.put(REC+16,2)
                    m.put(REC+60,16)
                    m.put(REC+80,0)
                    m.put(REC+172,CACHE)
                    m.put(REC+168,((2&0xffff)<<16)|(-3&0xffff))
                    m.put(REC+188,x);m.put(REC+192,y)
                    m.put(REC+196,mode)
                    m.put(REC+176,((dx&0xffff)<<16)|(dy&0xffff))
                    m.put(REC+200,((l&0xffff)<<16)|(r&0xffff))
                    m.put(REC+204,((t&0xffff)<<16)|(b&0xffff))
                    old=m.data(REC,228)
                    status=m.call('s2k_sprite_desc',
                       regs={UC_M68K_REG_A2:FRAME,UC_M68K_REG_A4:REC,
                             UC_M68K_REG_A1:DESC},expected_preserve=D[1:]+A)
                    assert status==1,(sw,sh,w,mode,x,y,rc,g,status)
                    o=unpack('>14i',m.data(DESC,56))
                    ex_ox=x-(w-1-2 if mode&1 else 2)
                    ex_oy=y-(16-1+3 if mode&2 else -3)
                    assert o[:4]==(px+l,py+t,px+r,py+b),(
                        sw,sh,w,mode,x,y,o[:4],g)
                    assert o[4:8]==(ex_ox,ex_oy,w,16),(sw,sh,w,mode,x,y,o)
                    assert o[8:]==(w//8,(w//8)*16,mode,2,CACHE+84,2*(w//8)*16),(
                        sw,sh,w,mode,x,y,o)
                    assert m.data(REC,228)==old
                    count+=1
    print('G4_PUBLIC_S2K_DESCRIPTOR_MC68020_PASS',count,flush=True)
    return count

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    parser.add_argument('--reference-alpha14',required=True,type=Path)
    args=parser.parse_args()
    assert sha256(args.reference_alpha14.read_bytes()).hexdigest()==ACTIVE_SHA
    image,meta=build(args.vasm,args.reference_alpha14,return_image=True)
    assert meta['sha256']=='024bf4e91dc7c1d0af5690ef260f60a45a2b11067793aeb7a4d5d052dfe34ff2',(
        'candidate changed without explicit review',meta['sha256'])
    bob=meta['bob_dynamic_source']
    print('G4_P11_SOURCE_CHAIN_PASS',
          'alpha14',meta['alpha14_source'],'P10',meta['p10_source'],
          meta['previous_p10_sha256'],'Bob',meta['bob_group'],
          'prefix',bob['earlier_bob_bytes_unchanged'],
          'tail',bob['tail_bytes'],'unit',meta['bob_bytes'],
          'image',meta['bytes'],meta['sha256'],flush=True)
    m=CPU(image,meta)
    total=sum(fn(m) for fn in (test_display,test_hidden_y,test_normalize,
                               test_intersect,test_descriptor))
    print('G4_PUBLIC_REAL_LINKED_MC68020_CPU_PASS',total,meta['sha256'],
          'NO AMOS RUNTIME/COMPILER/DMA',flush=True)
    from test_m19_g4_pointer_guard_cpu import run as pointer_run
    pointer_run(image,meta)
    from test_m19_g4_sprite_public_api_cpu import run as public_run
    public_run(image,meta,args.vasm,args.reference_alpha14)

if __name__=='__main__':
    main()
