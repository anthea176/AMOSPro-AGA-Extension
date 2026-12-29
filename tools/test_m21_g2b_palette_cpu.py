#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact G2b relocated AP20: bank transactions, RGB32 cycle, IFF DOS faults.
Real MC68020 instructions, modeled OS, no WinUAE/physical raster claims.
"""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack, unpack
from build_hwarf_scroll50_in_memory import build
from compiler_relocation import unpack_ap20
from test_m21_g2_palette_cpu import Machine as G2A, db, BANK, NODE, START, APPLY, agapal, replica

INIT='aga bank palette init'
INITP='aga palette bank init'
CAP='aga bank palette capture'
CAPP='aga palette bank capture'
CYCLE='aga palette cycle'
LOAD='aga palette load'
SAVE='aga palette save'
DOS=0x2c000
NAME=0x7a000
HEAP=0xb50000

class Machine(G2A):
    extra_entries=G2A.extra_entries+(INIT,INITP,CAP,CAPP,CYCLE,LOAD,SAVE)
    def __init__(self,image,layout,l1,l2,w=64,h=32):
        self.g2b_heap={}; self.next=HEAP; self.alloc_calls=0; self.fail_at=0
        self.dos_open=False; self.handle=0; self.files={}; self.path=None
        self.cursor=0; self.read_calls=0; self.fail_read=0
        self.fail_lib=False;self.fail_open=False;self.fail_close=False
        self.fail_write=False;self.short_write=False;self.deletes=0
        db.V.update({db.EXEC-552:'g2dos',DOS-30:'g2open',DOS-36:'g2close',
                     DOS-42:'g2read',DOS-48:'g2write',DOS-72:'g2delete'})
        super().__init__(image,layout,l1,l2,w,h)
    def cstring(self,p):
        b=bytearray()
        for i in range(65536):
            c=self.m.mem_read(p+i,1)[0]
            if not c:return bytes(b)
            b.append(c)
        raise AssertionError('missing NUL')
    def string(self,s=b'RAM:G2_TEST.IFF'):
        self.m.mem_write(NAME,pack('>H',len(s))+s)
        return NAME
    def in_alloc(self,p,n):
        return any(base<=p and p+n<=base+size for base,size in self.g2b_heap.items())
    def os(self,m,addr,*args):
        op=db.V[addr];a0,a1,a6=[self.rg(db.A[i]) for i in (0,1,6)]
        d0,d1,d2,d3=[self.rg(db.D[i]) for i in range(4)]
        out=0
        if op=='allocvec':
            assert a6==db.EXEC and d1 in (1,0x10001) and 0<d0<=0x100000
            self.alloc_calls+=1
            if self.alloc_calls!=self.fail_at:
                out=self.next+8;self.next+=(d0+31)&~15
                assert self.next<0xc00000
                self.g2b_heap[out]=d0
                m.mem_write(out-8,b'Z'*8+(b'\0' if d1&0x10000 else b'\xa5')*d0+b'Z'*8)
        elif op=='freevec':
            assert a6==db.EXEC and a1 in self.g2b_heap
            n=self.g2b_heap.pop(a1)
            assert bytes(m.mem_read(a1-8,8))==bytes(m.mem_read(a1+n,8))==b'Z'*8
        elif op=='g2load':
            assert a6==db.GFX and a0==db.SCREEN+44 and self.in_alloc(a1,4)
            count,first=unpack('>HH',m.mem_read(a1,4))
            assert 0<count<=16 and 0<=first<32 and first+count<=32
            assert self.in_alloc(a1,8+12*count) and self.get(a1+4+12*count)==0
            vals=[unpack('>III',m.mem_read(a1+4+12*i,12)) for i in range(count)]
            self.colors[first:first+count]=vals
            self.loads.append((first,tuple(vals)))
        elif op=='g2get':
            assert a6==db.GFX and a0==self.c(512)
            first,count=d0,d1
            assert 0<count<=16 and 0<=first<32 and first+count<=32
            assert self.in_alloc(a1,12*count)
            m.mem_write(a1,b''.join(pack('>III',*rgb) for rgb in self.colors[first:first+count]))
            self.reads.append((first,count))
        elif op=='g2dos':
            assert a6==db.EXEC and self.cstring(a1)==b'dos.library' and not self.dos_open
            if not self.fail_lib:self.dos_open=True;out=DOS
        elif op=='closelib' and a1==DOS:
            assert a6==db.EXEC and self.dos_open and not self.handle
            self.dos_open=False
        elif op=='g2open':
            assert a6==DOS and self.dos_open and not self.handle and d2 in (1005,1006)
            name=self.cstring(d1)
            if not self.fail_open and (d2==1006 or name in self.files):
                self.path=name;self.handle=7;self.cursor=0;self.read_calls=0;out=7
                if d2==1006:self.files[name]=b''
        elif op=='g2close':
            assert a6==DOS and self.handle==d1==7
            self.handle=0;out=0 if self.fail_close else 1
        elif op=='g2read':
            assert a6==DOS and self.handle==d1==7
            self.read_calls+=1
            block=self.files[self.path][self.cursor:self.cursor+d3]
            if self.fail_read==self.read_calls:
                block=block[:-1]
            self.cursor+=len(block)
            if block:m.mem_write(d2,block)
            out=len(block)
        elif op=='g2write':
            assert a6==DOS and self.handle==d1==7 and self.in_alloc(d2,d3)
            block=bytes(m.mem_read(d2,d3))
            if self.fail_write:out=-1
            else:
                if self.short_write:block=block[:-1]
                self.files[self.path]=block;out=len(block)
        elif op=='g2delete':
            assert a6==DOS and self.dos_open and not self.handle
            name=self.cstring(d1);self.files.pop(name,None);self.deletes+=1;out=1
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out&0xffffffff),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def call(self,name,args,rc=1):
        assert not self.g2b_heap and not self.dos_open and not self.handle
        before=self.pages();parity=self.c(620);self.alloc_calls=0;self.next=HEAP
        oldcolors=self.colors[:]; loads=len(self.loads);reads=len(self.reads);tofs=self.tofs
        self.invoke(name,args,rc)
        assert not self.g2b_heap and not self.dos_open and not self.handle
        assert self.pages()==before and self.c(620)==parity
        if not rc:
            assert self.colors==oldcolors and len(self.loads)==loads and self.tofs==tofs
        return oldcolors,loads,reads,tofs

def chunk(tag,raw):
    return tag+pack('>I',len(raw))+raw+bytes(len(raw)&1)
def iff(*chunks):
    body=b'ILBM'+b''.join(chunks)
    return b'FORM'+pack('>I',len(body))+body
def rgb8(colors):
    return bytes(c>>24 for rgb in colors for c in rgb)
def empty_agapal(slots):
    head=pack('>6sHHHI',b'AGAPAL',1,slots,0,0)
    return head+b''.join(pack('>IHH',16+slots*8+768*i,0,0) for i in range(slots))+bytes(768*slots)
def snapshot(q,slots=2):
    return bytes(q.m.mem_read(NODE,24+16+776*slots))
def assert_capture(q,before,slot,colors):
    cap=len(colors);start=24+16+16+768*slot
    want=bytearray(before)
    want[24+16+slot*8+4:24+16+slot*8+6]=pack('>H',cap)
    want[start:start+768]=rgb8(colors)+bytes(768-3*cap)
    assert snapshot(q)==want
def assert_no_palette(q,old):
    colors,loads,reads,tofs=old
    assert q.colors==colors and len(q.loads)==loads and q.tofs==tofs

def main(vasm,image_path=None):
    image=image_path.read_bytes() if image_path else build(vasm,palette_g2=True,palette_g2b=True)
    old=build(vasm,palette_g2=True)
    assert sha256(old).hexdigest()=="17957d40e697f0d8ddab40baeec3cc3771dfc7d4ef4a7de6a0ad751415d9281a"
    t,p,n=unpack_ap20(image); ot,op,on=unpack_ap20(old)
    assert t==ot and p[:-3]==op[:-3] and p[-2:]==op[-2:]==[b'',b'']
    assert n==on.replace(b'alpha.39G2A',b'alpha.40G2B')
    run(image)

def run(image):
    # Also callable after a later source-only builder has proved its own exact lineage.
    cases=0;faults=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            q=Machine(image,layout,l1,l2)
            payload=bytes([0xa5])*(16+776*2)
            q.fixture(payload,b'WORK    ')
            q.m.mem_write(START+len(payload),b'GUARD')
            # Init is an exact DATA transaction and not screen dependent.
            q.ctx(96,2)
            oldstate=q.call(INIT,(BANK,2))
            assert_no_palette(q,oldstate)
            assert bytes(q.m.mem_read(START-8,8))==b'AGAPAL  '
            assert bytes(q.m.mem_read(START,len(payload)))==empty_agapal(2)
            assert bytes(q.m.mem_read(START+len(payload),5))==b'GUARD'
            q.ctx(96,1)
            for args in ((BANK,1),(BANK,0),(BANK,257),(11,2)):
                before=snapshot(q);q.call(INIT,args,0);assert snapshot(q)==before;faults+=1
            before=snapshot(q);q.call(INITP,(START+2,2),0);assert snapshot(q)==before;faults+=1
            q.call(INITP,(START,2))
            for pf,logical in ((1,l1),(2,l2)):
                q.invoke('aga playfield select',(pf,))
                first=(pf-1)*16;cap=1<<logical
                before=snapshot(q);oldstate=q.call(CAP,(BANK,pf-1))
                assert_capture(q,before,pf-1,oldstate[0][first:first+cap])
                assert_no_palette(q,oldstate)
                assert q.reads[oldstate[2]:]==[(first,cap)]
                before=snapshot(q);oldstate=q.call(CAPP,(START,pf-1))
                assert_capture(q,before,pf-1,oldstate[0][first:first+cap])
                assert_no_palette(q,oldstate)
                for name,args in ((CAP,(BANK,2)),(CAPP,(START+2,0)),(CAP,(11,0))):
                    before=snapshot(q);q.call(name,args,0);assert snapshot(q)==before;faults+=1
                before=snapshot(q);q.fail_at=1;q.call(CAP,(BANK,0),0);q.fail_at=0
                assert snapshot(q)==before;faults+=1
                # Rotate exact RGB32 (not just high-byte RGB24) in both directions.
                for lo,hi in ((0,1),(0,cap-1),(1,cap-1)) if cap>2 else ((0,1),):
                    for direction in (1,-1):
                        old,loads,reads,tofs=q.call(CYCLE,(lo,hi,direction))
                        left=first+lo;right=first+hi+1;part=old[left:right]
                        expect=part[-1:]+part[:-1] if direction==1 else part[1:]+part[:1]
                        assert q.colors==old[:left]+expect+old[right:]
                        assert q.loads[loads:]==[(left,tuple(expect))] and q.reads[reads:]==[(left,right-left)]
                        assert q.tofs==tofs
                for args in ((0,cap,1),(1,0,-1),(-1,1,1),(0,0,1),(0,1,0)):
                    q.call(CYCLE,args,0);faults+=1
                q.fail_at=1;q.call(CYCLE,(0,1,1),0);q.fail_at=0;faults+=1
                # IFF import: CMAP can be partial, odd, and behind unrelated chunks.
                path=b'RAM:G2_TEST.IFF';ptr=q.string(path)
                target=[((i*37+3)&255,(i*71+17)&255,(255-i*19)&255) for i in range(cap)]
                data=bytes(c for rgb in target for c in rgb)
                q.files[path]=iff(chunk(b'JUNK',b'x'),chunk(b'CMAP',data),chunk(b'BODY',b'junk'))
                old,loads,reads,tofs=q.call(LOAD,(ptr,))
                expected=[replica(rgb) for rgb in target]
                assert q.colors==old[:first]+expected+old[first+cap:]
                assert q.loads[loads:]==[(first,tuple(expected))] and q.tofs==tofs+1
                assert q.reads[reads:]==[]
                q.files[path]=iff(chunk(b'CMAP',data[:3]))
                old,loads,reads,tofs=q.call(LOAD,(ptr,))
                assert q.colors==old[:first]+expected[:1]+old[first+1:] and q.tofs==tofs+1
                valid=iff(chunk(b'CMAP',data))
                bads=(valid[:-1],b'BAD!'+valid[4:],valid[:8]+b'ANIM'+valid[12:],
                      iff(chunk(b'JUNK',b'x')),iff(chunk(b'CMAP',b'')),
                      iff(chunk(b'CMAP',data+b'\0')),iff(chunk(b'CMAP',data+b'\0\0\0')),
                      iff(chunk(b'CMAP',data),chunk(b'CMAP',data)),
                      b'FORM'+pack('>I',0x80000000)+b'ILBM')
                for bad in bads:
                    q.files[path]=bad; q.call(LOAD,(ptr,),0);faults+=1
                q.files[path]=valid
                for prop,values in (('fail_at',(1,2,3)),('fail_read',(1,2)),('fail_lib',(True,)),
                                    ('fail_open',(True,)),('fail_close',(True,))):
                    for v in values:
                        setattr(q,prop,v);q.call(LOAD,(ptr,),0);setattr(q,prop,0);faults+=1
                # Save only selected palette with logical BMHD depth and no BODY.
                oldstate=q.call(SAVE,(ptr,))
                assert_no_palette(q,oldstate)
                assert q.reads[oldstate[2]:]==[(first,cap)]
                w=q.c(36 if pf==1 else 48);h=q.c(40 if pf==1 else 52)
                bmhd=pack('>HHhhBBBBHBBhh',w,h,0,0,logical,0,0,0,0,1,1,w,h)
                expected_file=iff(chunk(b'BMHD',bmhd),chunk(b'CMAP',rgb8(oldstate[0][first:first+cap])))
                assert q.files[path]==expected_file
                for prop,values in (('fail_at',(1,2,3)),('fail_lib',(True,)),('fail_open',(True,)),
                                    ('fail_write',(True,)),('short_write',(True,)),('fail_close',(True,))):
                    for v in values:
                        q.files[path]=b'ORIGINAL';deletes=q.deletes
                        setattr(q,prop,v);q.call(SAVE,(ptr,),0);setattr(q,prop,0);faults+=1
                        if prop in ('fail_write','short_write','fail_close'):
                            assert path not in q.files and q.deletes==deletes+1
                        else:assert q.files[path]==b'ORIGINAL' and q.deletes==deletes
                for name in (b'',b'A\0B'):
                    ptr2=q.string(name)
                    q.call(LOAD,(ptr2,),0);q.call(SAVE,(ptr2,),0);faults+=2
                q.call(SAVE,(q.string(b'x'*256),),0);faults+=1
                # capture refuses uncertain owner and leaves AGAPAL data intact.
                q.raw_bases=(8,0);before=snapshot(q)
                q.call(CAP,(BANK,0),0);q.call(CYCLE,(0,1,1),0)
                q.call(LOAD,(q.string(path),),0);q.call(SAVE,(q.string(path),),0)
                assert snapshot(q)==before;q.raw_bases=(16,0);faults+=4
                cases+=1
        # Max slots, exact bank payload, canary and re-init with pointer.
        q=Machine(image,layout,1,4)
        sz=16+776*256
        q.fixture(bytes([0xa5])*sz,b'WORK    ');q.m.mem_write(START+sz,b'GUARD')
        q.call(INIT,(BANK,256));assert bytes(q.m.mem_read(START,sz))==empty_agapal(256)
        assert bytes(q.m.mem_read(START+sz,5))==b'GUARD'
        q.call(INITP,(START,256));assert bytes(q.m.mem_read(START,sz))==empty_agapal(256)
    print('M21_G2B_CPU_PASS',len(image),sha256(image).hexdigest(),cases,'PF profiles;',faults,'injected refusals; exact AGAPAL, full RGB32 cycles, IFF DOS transactions/canaries and ABI')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--vasm',required=True,type=Path);p.add_argument('--image',type=Path)
    a=p.parse_args();main(a.vasm.resolve(),a.image)
