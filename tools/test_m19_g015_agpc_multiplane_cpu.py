#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""AGPC source-linked exact AP20 candidate: independent-alpha pixel oracles.
Both public call layouts, original ABI, real 68k instructions, modeled OS/DMA.
No WinUAE, AMOS Compiler or hardware claims.
"""
from struct import pack,unpack_from
from unittest.mock import patch
from itertools import product
from test_m19_g015_alpha26_g12_cpu import install,call,route,generic
from test_m16_capture import CaptureMachine
from test_m16_image_draw_r45 import BANK
from test_m5_generic import GFX,EXEC,SCREEN,DB,STATE,BITMAP
from test_m19_p28_r88_gate_a import WIDTH,HEIGHT,MODE_ID,PIXELS,ALPHA,PAL,CACHES
from m16_agapic import pack_image
from m16_agapic_v2 import pack_image_v2
from m19_p28_agapic_planar_cache import cache_from_agapic
from test_m19_g2_ficon_chip_ap20 import build as fixture_build
from unicorn.m68k_const import UC_CPU_M68K_M68020
from compiler_relocation import unpack_ap20
from audit_ap20 import walk_tokens
from build_m19_g015_agpc_in_memory import active,build,ENTRY,GROUP
from m19_g015_agpc_multiplane_emit import emit_agpc_multiplane_ap20

class AgpcMachine(CaptureMachine):
    def __init__(self,binary,*,cache=CACHES[0],front=0,pending=0,
                 safe_ready=True,chip=True,screen_mode_id=MODE_ID,
                 width=WIDTH,height=HEIGHT,depth=8):
        with patch('test_m5_generic.UC_CPU_M68K_M68000',UC_CPU_M68K_M68020):
            super().__init__(binary=binary,width=width,height=height,depth=depth,
                             front=front,pending=pending,safe_ready=safe_ready)
        self.width,self.height,self.depth=width,height,depth
        self.payload=cache
        self.uc.mem_write(BANK,cache)
        self.put(BANK-20,len(cache)+16)
        self.put(BANK-16,11)
        self.uc.mem_write(BANK-12,b'\x00\x03')
        self.uc.mem_write(BANK-8,b'AGPCACHE')
        self.banks={11:BANK}
        self.is_chip=chip
        self.screen_mode_id=screen_mode_id
        self.gfx_calls=[]
        for disp in (-198,-606,-636,-228,-792):
            self.uc.mem_write(GFX+disp,b'\x4e\x75')

    def os_call(self,uc,address,size,user):
        if address==EXEC-534:
            loc=self.a(1)
            inside=BANK-24<=loc<BANK+len(self.payload)
            kind=(3 if self.is_chip else 1) if inside else 0
            self.type_calls+=1
            self.os_calls.append(('TypeOfMem',loc,kind))
            self._ret(kind)
            return
        if address==GFX-792:
            assert self.a(0)==SCREEN+44
            self.gfx_calls.append(('GetVPModeID',self.screen_mode_id))
            self._ret(self.screen_mode_id)
            return
        if address==GFX-198:
            rp=self.a(1)
            uc.mem_write(rp,bytes(128))
            self.gfx_calls.append(('InitRastPort',rp))
            self._ret(0)
            return
        if address in (GFX-606,GFX-636):
            masked=address==GFX-636
            bmp=self.a(0);rp=self.a(1)
            assert self.get(rp+4)==self.expected_bitmap,'front accidentally selected'
            assert unpack_from('>HH',bytes(uc.mem_read(bmp,4)))==(2,16)
            assert bytes(uc.mem_read(bmp+5,1))==bytes([self.depth])
            srcplanes=[self.get(bmp+8+4*i) for i in range(self.depth)]
            slot=srcplanes[0]-32
            assert slot==BANK+72,(hex(slot),'wrong cache alpha pointer')
            assert srcplanes==[slot+32+32*i for i in range(self.depth)]
            sx,sy,dx,dy,w,h,minterm=(self.d(i) for i in range(7))
            assert 0<=sx<16 and 0<=sy<16 and sx+w<=16 and sy+h<=16
            assert 0<=dx<self.width and 0<=dy<self.height and 1<=w<=16 and 1<=h<=16
            assert dx+w<=self.width and dy+h<=self.height
            assert minterm==(0xe0 if masked else 0xc0)
            if masked: assert self.a(2)==slot
            self.gfx_calls.append(('masked' if masked else 'opaque',sx,sy,dx,dy,w,h))
            for row in range(h):
                for col in range(w):
                    px=sx+col;py=sy+row
                    bit=0x80>>(px&7)
                    if masked:
                        vis=unpack_from('>H',bytes(uc.mem_read(slot+2*py,2)))[0]
                        if not(vis&(0x8000>>px)):continue
                    for plane in range(self.depth):
                        v=bytes(uc.mem_read(srcplanes[plane]+2*py+(px>>3),1))[0]
                        target=self.planes[plane]+(dy+row)*self.stride+((dx+col)>>3)
                        dbit=0x80>>((dx+col)&7)
                        current=bytes(uc.mem_read(target,1))[0]
                        uc.mem_write(target,bytes(((current|dbit) if v&bit else (current&(~dbit&255)),)))
            self._ret(0)
            return
        if address==GFX-228:
            assert self.gfx_calls and self.gfx_calls[-1][0] in ('masked','opaque')
            self.gfx_calls.append(('WaitBlit',))
            self._ret(0)
            return
        super().os_call(uc,address,size,user)


GUARD=b"G015_AGPC_GUARD"
def oracle(before,x,y,mode,stride,width,height,pixels):
    out=[bytearray(p) for p in before]
    for sy in range(16):
        for sx in range(16):
            tx,ty=x+sx,y+sy
            i=sy*16+sx
            if not (0<=tx<width and 0<=ty<height):continue
            if mode and not ALPHA[i]:continue
            bit=0x80>>(tx&7)
            pos=ty*stride+(tx>>3)
            for p in range(len(out)):
                if pixels[i]&(1<<p):out[p][pos]|=bit
                else:out[p][pos]&=~bit&255
    return out

def run(image):
    tok,parts,_=unpack_ap20(image)
    rows={r["name"]:r for r in walk_tokens(tok) if r["signature"]}
    assert route(parts,rows,"aga cache blit")== (ENTRY,GROUP,0)
    body,_=emit_agpc_multiplane_ap20()
    historical,_=fixture_build()
    assert len(unpack_ap20(historical)[1])==63
    def case(layout,depth=8,*,pixels=None,cache=None,front=0,pending=0,
             ready=True,chip=True,screen_mode=MODE_ID,bank=11,
             width=WIDTH,height=HEIGHT,x=1,y=2,mode=1,v2=False,
             ok=True,mutation=None):
        if pixels is None:pixels=bytes(v&((1<<depth)-1) for v in PIXELS)
        if cache is None:
            payload=(pack_image_v2(16,16,8,pixels,PAL,MODE_ID,ALPHA) if v2
                     else pack_image(16,16,8,pixels,ALPHA))
            cache=cache_from_agapic(payload)
        m=AgpcMachine(historical,cache=cache,front=front,pending=pending,
            safe_ready=ready,chip=chip,screen_mode_id=screen_mode,
            width=width,height=height,depth=depth)
        if mutation:mutation(m)
        m.uc.mem_write(BANK+len(cache),GUARD)
        for p in m.planes+m.frontplanes:m.uc.mem_write(p+m.plane_size,GUARD)
        bank_before=bytes(m.uc.mem_read(BANK-24,24+len(cache)))
        before=m.snapshot()
        pc=install(m,parts,rows,"aga cache blit",layout,source_body=body)
        result=call(m,pc,(bank,x,y,mode))
        assert result==int(ok),(layout,depth,width,height,x,y,mode,result,m.gfx_calls,m.os_calls)
        assert [bytes(m.uc.mem_read(p,m.plane_size)) for p in m.frontplanes]==m.front_before
        assert m.alloc_count==m.free_count==m.reserve_count==m.erase_count==0
        assert bytes(m.uc.mem_read(BANK-24,24+len(cache)))==bank_before
        assert bytes(m.uc.mem_read(BANK+len(cache),len(GUARD)))==GUARD
        for p in m.planes+m.frontplanes:
            assert bytes(m.uc.mem_read(p+m.plane_size,len(GUARD)))==GUARD
        visible=-16<x<width and -16<y<height
        if ok:
            assert [bytearray(v) for v in m.snapshot()]==oracle(
                before,x,y,mode,m.stride,width,height,pixels)
            assert sum(v[0]=="WaitBlit" for v in m.gfx_calls)==int(visible)
            assert sum(v[0]=="InitRastPort" for v in m.gfx_calls)==int(visible)
            assert m.getmsg_calls==int(bool(pending&1) and visible)
            assert m.get(DB+20)==(pending&~1 if visible else pending)
        else:
            assert m.snapshot()==before
            assert not any(v[0] in ("masked","opaque","WaitBlit","InitRastPort") for v in m.gfx_calls)
            assert m.get(DB+20)==pending
        assert m.get(DB+8)==front
        return 1
    counts=dict(draw=0,guards=0,wide=0)
    for layout,depth in product(("runtime","direct"),range(1,9)):
        for mode,v2 in product((0,1),(False,True)):
            for x,y in ((0,0),(1,7),(15,0),(-15,-1),(-1,2),(49,7),(64,42),(65,1),(-16,5),(17,42)):
                counts["draw"]+=case(layout,depth,x=x,y=y,front=x&1,mode=mode,v2=v2,pending=3)
            if depth<8:
                counts["guards"]+=case(layout,depth,pixels=PIXELS,mode=mode,v2=v2,pending=3,ok=False)
        counts["guards"]+=case(layout,depth,chip=False,pending=3,ok=False)
        counts["guards"]+=case(layout,depth,pending=3,ready=False,ok=False)
        counts["guards"]+=case(layout,depth,v2=True,screen_mode=MODE_ID+1,pending=3,ok=False)
        counts["guards"]+=case(layout,depth,bank=4,ok=False)
        counts["guards"]+=case(layout,depth,bank=10,ok=False)
        counts["guards"]+=case(layout,depth,mode=2,ok=False)
        counts["guards"]+=case(layout,depth,mutation=lambda m:m.uc.mem_write(m.expected_bitmap+5,bytes([0])),ok=False,pending=3)
        counts["guards"]+=case(layout,depth,mutation=lambda m:m.put(m.expected_bitmap+8,0),ok=False,pending=3)
        for width,height,x,y in ((4113,17,4097,1),(49,4113,1,4097)):
            counts["wide"]+=case(layout,depth,width=width,height=height,x=x,y=y,mode=1)
    print("G015_AGPC_MULTIPLANE_CPU_PASS",counts,sum(counts.values()),flush=True)

if __name__=="__main__":
    parent=active()
    image,receipt=build(parent)
    assert build(parent)==(image,receipt)
    with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
        run(image)
    assert active()==parent
