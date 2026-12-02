#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute P3c dual-stream attached 64px probe against a strict OS-call model.
Only MC68020 code, ownership, arguments, state transitions and cleanup are
tested. The synthesized merged Copper words are not a model of real DMA.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6,UC_M68K_REG_A7)
EX,GFX,INTUI=0x50000,0x52000,0x54000
SCREEN,VIEW,CPR,LOF,TAB,CM,WIN=0x60000,0x61000,0x62000,0x63000,0x64000,0x65000,0x66000
VP=SCREEN+44
DESCS,DATA,BLANK,UCL,CL=0x67000,0x68000,0x69000,0x69100,0x69200
STREAM,STREAM_BYTES=0x6a000,8192
ODD=STREAM+STREAM_BYTES
STREAM_TOTAL=2*STREAM_BYTES
SPRITE_BYTES,HEAD,BODY,TAIL,DATA_STRIDE=288,16,256,272,512
RESTORE_FMODE={1:0,2:4,4:12}
HANDOFF_Y,HANDOFF_H,SPRITE_Y=32,0x40,96
STOP,STACK=0x40000,0x8f000
MASK=0xffffffff


class Model:
    def __init__(self,code,base,version,fault=None,top=44,initial_width=1):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x90000)
        self.u.mem_write(base,code)
        self.base,self.size,self.fault,self.top=base,len(code),fault,top
        self.fmode=12
        self.initial_width=initial_width
        self.version=version
        self.source_pixels={}
        self.placements={}
        self.attach_repairs=set()
        self.normal_cursor=False
        self.mouse_moves=0
        self.mouse_recursive_moves=0
        self.stream_snapshot=None
        self.closed_before_release=False
        self.open=set();self.alloc=set();self.data=set();self.own=set()
        self.closed=True;self.window=False;self.hidden=False
        self.rebuild=0;self.rethink=0;self.frames=0;self.depth=0
        self.calls=[];self.ops=[];self.pending=None;self.cl=False
        self.ac=0;self.gets=0;self.seen_overlay=False;self.copper_freed=False
        self.stream_freed=False;self.calibration=None;self.abstract_cases=0
        self.w32(4,EX)
        self.w16(GFX+16,1100);self.w16(GFX+18,544);self.w16(GFX+20,version)
        self.w16(INTUI+16,900);self.w16(INTUI+20,version)
        self.w32(GFX+34,VIEW);self.w32(GFX+50,LOF);self.w32(GFX+54,0)
        self.w8(GFX+166,1);self.w32(GFX+208,TAB)
        self.w8(GFX+237,{'memtype':0,'memtype1':1,'memtype2':2}.get(fault,3))
        self.w16(GFX+444,initial_width);self.w16(GFX+446,RESTORE_FMODE[initial_width]);self.w8(GFX+448,1)
        self.w32(TAB,0x12345678)  # foreign OS pointer identity, never dereference
        self.w32(VIEW,VP);self.w32(VIEW+4,CPR)
        self.w32(CPR+4,LOF);self.w16(CPR+8,1);self.w32(LOF,0xfffffffe)
        self.w32(VP+4,CM);self.w16(VP+24,320);self.w16(VP+26,256)
        self.w16(VP+32,0x5000)
        self.vectors={}
        for lib,offsets in ((EX,(552,414,198,210,534,132,138)),
             (GFX,(792,708,192,270,390,1020,930,426,594,378,372,366,414,546,1032)),
             (INTUI,(612,606,270,378,390,60,72,66))):
            for off in offsets:
                self.vectors[lib-off]=(lib,off)
                self.u.mem_write(lib-off,b'\x4e\x75')
        self.u.hook_add(UC_HOOK_CODE,self.os)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.on_write)

    def w8(self,p,n):self.u.mem_write(p,bytes([n]))
    def w16(self,p,n):self.u.mem_write(p,pack('>H',n&65535))
    def w32(self,p,n):self.u.mem_write(p,pack('>I',n&MASK))
    def r16(self,p):return unpack('>H',self.u.mem_read(p,2))[0]
    def r32(self,p):return unpack('>I',self.u.mem_read(p,4))[0]
    def r8(self,p):return self.u.mem_read(p,1)[0]
    def d(self,n):return self.u.reg_read(D[n])
    def a(self,n):return self.u.reg_read(A[n])
    def ret(self,n):self.u.reg_write(D[0],n&MASK)
    def tags(self,p):
        out={}
        for i in range(32):
            tag=self.r32(p+i*8)
            if tag==0:return out
            assert tag not in out
            out[tag]=self.r32(p+i*8+4)
        raise AssertionError('unterminated tags')
    def on_write(self,u,access,p,n,v,user):
        # The real native code may change only its own code/data and stack,
        # or its owned Screen.ViewPort.UCopIns. OS writes are in the mock.
        # V39 repair is the only native write to detached OS sprite data.
        if self.version==39 and n==1 and p in [DATA+i*DATA_STRIDE+off for i in (3,5,7) for off in (3,9)]:
            i,off=divmod(p-DATA,DATA_STRIDE)
            assert not self.own and DESCS+16*i in self.data
            assert v==0x80 and (i,off) not in self.attach_repairs
            self.attach_repairs.add((i,off))
            return
        assert (self.base<=p and p+n<=self.base+self.size or
                STACK-8192<=p and p+n<=STACK+4 or p==VP+20 and n==4 or
                STREAM in self.alloc and (STREAM<=p and p+n<=STREAM+TAIL or
                                            ODD<=p and p+n<=ODD+TAIL)),hex(p)
    def merge(self):
        if self.r32(VP+20):
            assert self.r32(VP+20)==UCL
            assert self.ops[0]==('wait',HANDOFF_Y,HANDOFF_H) and self.ops[-1]==('wait',10000,255)
            assert len(self.ops)==10 and STREAM in self.alloc
            assert [x[1] for x in self.ops[1:9]]==[0x120,0x122,0x124,0x126,0x140,0x142,0x148,0x14a]
            assert ((self.ops[1][2]<<16)|self.ops[2][2])==STREAM
            assert ((self.ops[3][2]<<16)|self.ops[4][2])==ODD
            line=self.top+HANDOFF_Y
            reset=(line+1)<<8
            assert all(op[2]==reset for op in self.ops[5:9])
            stream=bytes(self.u.mem_read(STREAM,STREAM_BYTES))
            odd=bytes(self.u.mem_read(ODD,STREAM_BYTES))
            assert stream[:HEAD]==self.calibration
            assert stream[HEAD:TAIL]==self.source_pixels[0]
            assert stream[HEAD:TAIL]==bytes(self.u.mem_read(DATA+HEAD,BODY))
            assert stream[TAIL:]==bytes(STREAM_BYTES-TAIL)
            assert odd[:HEAD]==attached_header(stream[:HEAD])
            assert odd[HEAD:TAIL]==self.source_pixels[1] and odd[TAIL:]==bytes(STREAM_BYTES-TAIL)
            assert self.r16(GFX+444)==4 and self.r16(GFX+446)==self.fmode
            assert self.placements=={ch:(20+72*(ch//2),96) for ch in range(1,8)}
            assert self.r32(TAB+4)==DESCS+16
            neutral=bytes(self.u.mem_read(DATA+DATA_STRIDE,SPRITE_BYTES))
            assert neutral[3]&0x80==neutral[9]&0x80==0 and neutral[2:4]==neutral[8:10]
            assert neutral[HEAD:]==bytes(SPRITE_BYTES-HEAD)
            for pair in range(4):
                even=stream[:SPRITE_BYTES] if pair==0 else bytes(self.u.mem_read(DATA+2*pair*DATA_STRIDE,SPRITE_BYTES))
                other=odd[:SPRITE_BYTES] if pair==0 else bytes(self.u.mem_read(DATA+(2*pair+1)*DATA_STRIDE,SPRITE_BYTES))
                assert even[2:4]==even[8:10] and not even[3]&0x80
                assert other[:4]==attached_header(even[:HEAD])[:4]
                assert other[8:10]==attached_header(even[:HEAD])[8:10]
                pixels=decode_pair(even,other)
                assert pixels==[((y//4)*4+(x%16)//4)^(0,15,5,10)[x//16] for y in range(16) for x in range(64)]
                quarters=[tuple(pixels[64*y+16*k+x] for y in range(16) for x in range(16)) for k in range(4)]
                assert len(set(quarters))==4 and all(set(q)==set(range(16)) for q in quarters)
            self.abstract_cases+=abstract_handoff(line,reset,stream)+abstract_handoff(line,reset,odd,True)
            self.stream_snapshot=stream+odd
            words=[((line<<8|HANDOFF_H|1)<<16)|0xfffe]
            words.extend((r<<16)|v for op,r,v in self.ops[1:9])
            if self.fault=='merge':words[2]^=2
            if self.fault=='mergewait':words[0]^=0x00400000
            if self.fault=='mergeline':words[0]^=0x01000000
            if self.fault=='mergeextra':words.append(0x01440000)
            if self.fault=='mergeodd':words[4]^=2
            if self.fault=='mergeodddata':words.append(0x014c0000)
            if self.fault=='mergeorder':words[1],words[2]=words[2],words[1]
            words.append(0x01fc0000|{'mergefmode':0,'mergefmode4':4,'mergefmode8':8}.get(self.fault,self.fmode))
            words+=[0xfffffffe]
            self.seen_overlay=True
        else:words=[0xfffffffe]
        self.u.mem_write(LOF,pack('>'+str(len(words))+'I',*words))
        self.w16(CPR+8,len(words))
    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc];self.calls.append((lib,off))
        if self.depth:assert lib==EX and off in (132,138,534)
        if lib==EX:
            if off==552:
                name=bytes(self.u.mem_read(self.a(1),20)).split(b'\0')[0]
                which=GFX if name==b'graphics.library' else INTUI
                assert self.d(0)==39
                if self.fault==('gfx' if which==GFX else 'intuition'):self.ret(0);return
                self.open.add(which);self.ret(which)
            elif off==414:
                assert self.a(1) in self.open
                self.open.remove(self.a(1))
            elif off==198:
                n=self.d(0);assert n in (72,12,STREAM_TOTAL)
                kind={72:'blank',12:'ucl',STREAM_TOTAL:'stream'}[n]
                if self.fault==kind:self.ret(0);return
                p={72:BLANK,12:UCL,STREAM_TOTAL:STREAM}[n]
                if n==STREAM_TOTAL and self.fault=='streamalign':p+=4
                assert self.d(1)==(0x10001 if n==12 else 0x10002)
                assert p not in self.alloc
                self.alloc.add(p);self.u.mem_write(p,bytes(n));self.ret(p)
            elif off==210:
                p=self.a(1)
                assert p in self.alloc
                if p==BLANK:assert not self.window and self.d(0)==72
                elif p in (STREAM,STREAM+4):
                    assert self.closed and not self.own and not self.cl and self.r32(VP+20)==0
                    assert self.d(0)==STREAM_TOTAL
                    self.stream_freed=True
                else:assert self.r32(VP+20)==0 and not self.cl and self.d(0)==12
                self.alloc.remove(p)
            elif off==534:
                p=self.a(1)
                chip=DATA<=p<DATA+8*DATA_STRIDE or LOF<=p<LOF+8192 or STREAM<=p<STREAM+STREAM_TOTAL
                if self.fault=='streamtype' and p==STREAM+STREAM_TOTAL-1:chip=False
                if self.fault=='dataend' and p==DATA+SPRITE_BYTES-1:chip=False
                self.ret(2 if chip else 1)
            elif off==132:self.depth+=1
            elif off==138:
                assert self.depth==1
                self.depth-=1
            return
        assert lib in self.open
        if lib==INTUI:
            if off==612:
                t=self.tags(self.a(1))
                assert self.a(0)==0 and t[0x80000023]==320 and t[0x80000024]==256
                assert t[0x80000025]==8 and t[0x80000032]==0x21000 and t[0x8000003f]==1
                if self.fault=='screen':self.ret(0);return
                self.closed=False;self.ret(SCREEN)
            elif off==606:
                assert not self.closed and self.tags(self.a(1))[0x80000070]==SCREEN
                if self.fault=='window':self.ret(0);return
                self.window=True;self.ret(WIN)
            elif off==270:
                assert self.window and self.a(0)==WIN and self.a(1)==BLANK
                assert (self.d(0),self.d(1),self.d(2),self.d(3))==(16,16,0,0)
                self.hidden=True
            elif off==60:
                assert self.window and self.a(0)==WIN
                assert 1 not in self.own and self.r32(VP+20)==0
                if self.seen_overlay and not self.closed:self.normal_cursor=True
                self.hidden=False
            elif off==72:
                assert self.window and self.a(0)==WIN
                assert not self.hidden or self.r32(VP+20)==UCL
                self.hidden=False;self.window=False
            elif off==66:
                assert self.a(0)==SCREEN and not self.window
                if self.fault in ('close','closefallback'):self.ret(0);return
                self.closed=True
                if self.r32(VP+20):
                    assert self.own==set(range(1,8)) and self.r16(GFX+444)==4
                    self.closed_before_release=True
                    assert UCL in self.alloc and self.cl
                    self.alloc.remove(UCL);self.cl=False;self.w32(VP+20,0)
                self.ret(1)
            elif off==378:
                assert self.a(0)==SCREEN
                self.rebuild+=1
                blocked=self.fault in ('detachpersist','closefallback') and self.rebuild>=3
                self.ret(1 if blocked or self.fault=='make'+str(self.rebuild) else 0)
            elif off==390:
                self.rethink+=1
                if self.fault=='rethink'+str(self.rethink):self.ret(1);return
                self.merge();self.ret(0)
            return
        if off==792:self.ret(0x21000)
        elif off==708:
            assert self.a(0)==CM
            t=self.tags(self.a(1));assert t[0x8000002c]==t[0x8000002d]==16 and 0x80000024 in t
            self.ret(1 if self.fault=='video' else 0)
        elif off==192:
            assert self.a(0)==VP and self.d(0)==32
            palette=[self.r16(self.a(1)+2*i) for i in range(16,32)]
            assert palette[0]==0 and len(set(palette[1:]))==15 and all(palette[1:])
        elif off==270:
            self.frames+=1
            # V40 MoveSprite(0) recursively moves OS table[1] if its
            # descriptor is ATTACHed. Simulate mouse motion independently
            # of our Copper streams. The two private headers must not move.
            if self.hidden and self.r32(TAB+4):
                self.mouse_moves+=1
                q=self.r32(self.r32(TAB+4))
                if self.fault=='neutraldrift' and self.seen_overlay and self.frames==90:
                    self.w8(q+3,self.r8(q+3)|0x80)
                if self.fault=='neutraldmadrift' and self.seen_overlay and self.frames==90:
                    self.w8(q+9,self.r8(q+9)|0x80)
                if self.r8(q+3)&0x80:
                    self.mouse_recursive_moves+=1
                    self.w16(q,((self.frames%200)<<8)|((self.frames*3)&127))
            if self.r32(VP+20) and self.stream_snapshot is not None:
                assert bytes(self.u.mem_read(STREAM,STREAM_TOTAL))==self.stream_snapshot
            if self.fault=='focus' and self.frames==8:self.w32(VIEW,0)
            if self.fault=='focusoverlay' and self.seen_overlay and self.frames==90:self.w32(VIEW,0)
            if self.fault=='widthdrift' and self.seen_overlay and self.frames==90:
                self.w16(GFX+444,1);self.w16(GFX+446,0)
        elif off==390:
            assert (self.d(0),self.d(1),self.d(2))==(4,64,16)
            self.w16(self.a(0),8);self.w16(self.a(0)+2,16);self.w8(self.a(0)+5,4)
        elif off==1020:
            i=self.ac;self.ac+=1
            tags=self.tags(self.a(1))
            attached=i in (3,5,7)
            assert tags==({0x81000000:64,0x81000008:1} if attached else {0x81000000:64})
            if self.fault=='data'+str(i):self.ret(0);return
            bm=self.a(2)
            assert self.r16(bm)==8 and self.r16(bm+2)==16 and self.r8(bm+5)==4
            planes=[bytes(self.u.mem_read(self.r32(bm+8+4*k),128)) for k in range(4)]
            low,high=planes[2:4] if attached else planes[:2]
            pixels=b''.join(low[j:j+8]+high[j:j+8] for j in range(0,128,8))
            assert len(pixels)==BODY
            if i==1:
                assert pixels==bytes(BODY)
                if self.fault=='neutralpixels':pixels=pixels[:-1]+b'\xff'
            else:
                assert any(pixels) and self.source_pixels.setdefault(int(attached),pixels)==pixels
            p=DESCS+16*i;q=DATA+DATA_STRIDE*i
            if self.fault=='dataalign' and i==0:q+=4
            self.w32(p,q);self.w16(p+4,16);self.w16(p+10,65535)
            self.w16(p+12,2 if self.fault=='datawidth' and i==0 else 4)
            self.u.mem_write(q,bytes(SPRITE_BYTES))
            self.u.mem_write(q+HEAD,pixels)
            if (attached and self.version!=39 and self.fault!='oddmissing') or (i==0 and self.fault=='evenattach') or (i==1 and self.fault=='neutralattach'):
                self.w8(q+3,0x80)
                self.w8(q+9,0x80)
                if attached and self.version!=39:
                    self.w8(q+5,0x80);self.w8(q+7,0x80)  # V40 initial padding
            if self.fault=='odddmamissing' and attached:self.w8(q+9,0)
            if self.fault=='evendmaattach' and i==0:self.w8(q+9,0x80)
            if self.fault=='neutraldmaattach' and i==1:self.w8(q+9,0x80)
            if self.fault=='dataterm' and i==0:self.w32(q+TAIL+4,1)
            if self.fault=='datatermlast' and i==0:self.w32(q+TAIL+12,1)
            self.data.add(p);self.ret(p)
        elif off==930:
            ch=self.tags(self.a(1))[0x82000020];p=self.a(2);self.gets+=1
            assert 1<=ch<=7 and p==DESCS+ch*16 and ch not in self.own
            if self.fault=='get'+str(ch):self.ret(-1);return
            if not self.own:
                assert self.r8(GFX+166)==self.r8(GFX+448)==1
                self.w16(GFX+444,2 if self.fault=='widthget' else 4)
                self.w16(GFX+446,{'fmodeget':0,'fmodeget4':4,'fmodeget8':8}.get(self.fault,self.fmode))
            self.own.add(ch);self.w8(GFX+166,self.r8(GFX+166)|(1<<ch))
            self.w16(p+10,ch);self.ret(ch)
        elif off==426:
            p=self.a(1);ch=self.r16(p+10)
            assert ch in self.own and self.a(0)==VP
            x,y=self.d(0),self.d(1)
            assert (x,y)==(20+72*(ch//2),96)
            assert self.r16(GFX+444)==4 and self.r16(GFX+446)==self.fmode
            q=self.r32(p)
            assert bool(self.r8(q+3)&0x80)==bool(self.r8(q+9)&0x80)==(ch in (3,5,7))
            if self.version==39:assert self.attach_repairs=={(i,off) for i in (3,5,7) for off in (3,9)}
            else:assert not self.attach_repairs
            self.placements[ch]=(x,y)
            if ch==1:assert self.frames>=79 and set(self.placements)==set(range(1,8))
            start=y+self.top
            stop=start+16+(1 if self.fault=='calibration' and ch==1 else 0)
            ctl=(stop<<8)|(0x80 if ch in (3,5,7) else 0)
            if self.fault=='calibrationctl' and ch==1:ctl|=0x80
            if self.fault=='pairctl' and ch==3:ctl&=~0x80
            if self.fault=='pairpos' and ch==5:x+=2
            self.w16(q,(start<<8)|((x+64)//2));self.w16(q+2,ctl)
            self.w16(q+8,ctl^(0x100 if (self.fault=='calibrationdma' and ch==1 or self.fault=='pairdma' and ch==5) else 0))
            if ch==1:
                self.calibration=bytes(self.u.mem_read(q,HEAD))
            self.w32(TAB+ch*4,p)
        elif off==594:
            assert self.a(0)==UCL and self.d(0)==12
            if self.fault=='cinit':self.ret(0);return
            self.cl=True;self.w32(UCL+4,CL);self.w32(UCL+8,CL);self.ret(CL)
        elif off in (372,378):
            assert self.a(1)==UCL and self.cl and self.pending is None
            self.pending=('move',self.d(0)&0x1fe,self.d(1)&65535) if off==372 else ('wait',self.d(0),self.d(1))
        elif off==366:
            assert self.pending is not None
            self.ops.append(self.pending);self.pending=None;self.w16(CL+28,len(self.ops))
        elif off==414:
            ch=self.d(0);assert 1<=ch<=7 and ch in self.own
            # No width reversion while the private LOF can still reference
            # the wide stream. This specifically guards fallback cleanup.
            assert self.r32(VP+20)==0
            if ch==1 and not self.closed and self.seen_overlay:
                assert self.hidden
            self.own.remove(ch);self.w32(TAB+ch*4,0)
            self.w8(GFX+166,self.r8(GFX+166)&~(1<<ch))
            if not self.own:self.w16(GFX+444,self.initial_width);self.w16(GFX+446,RESTORE_FMODE[self.initial_width])
        elif off==546:
            assert self.a(0)==CL and self.cl and self.r32(VP+20)==0
            self.cl=False;self.copper_freed=True
        elif off==1032:
            p=self.a(2)
            assert self.closed and not self.own and p in self.data
            self.data.remove(p)
    def run(self):
        self.w32(STACK,STOP)
        self.u.reg_write(A[7],STACK)
        self.u.emu_start(self.base,STOP,count=2000000)
        assert self.u.reg_read(UC_M68K_REG_PC)==STOP,'did not return'
        assert self.a(7)==STACK+4
        assert self.depth==0 and not self.open and not self.window
        assert self.r8(GFX+448)==1 and self.r32(TAB)==0x12345678
        if self.fault=='closefallback':
            assert not self.closed and self.own==set(range(1,8)) and self.r8(GFX+166)==255
            assert self.r16(GFX+444)==4 and self.r16(GFX+446)==self.fmode and STREAM in self.alloc and self.r32(VP+20)==UCL
        else:
            assert not self.own and self.r8(GFX+166)==1
            assert self.r16(GFX+444)==self.initial_width and self.r16(GFX+446)==RESTORE_FMODE[self.initial_width]
            if self.fault!='close':
                assert self.closed and not self.alloc and not self.data and not self.cl
        if self.fault=='detachpersist':assert self.closed_before_release
        return self.d(0)


def attached_header(header):
    h=bytearray(header)
    h[3]|=0x80
    h[9]|=0x80
    return bytes(h)


def decode_pair(even,odd):
    """Independent 4-bit pixel reconstruction; not a chipset renderer."""
    out=[]
    for y in range(16):
        lo=unpack('>QQ',even[HEAD+16*y:HEAD+16*y+16])
        hi=unpack('>QQ',odd[HEAD+16*y:HEAD+16*y+16])
        for x in range(64):
            out.append(sum(((w>>(63-x))&1)<<k for k,w in enumerate(lo+hi)))
    return out


def abstract_handoff(line,reset,stream,attached=False):
    """Abstract transition check, NOT cycle-exact DMA or ROM simulation.
    Assumption: all eight moves execute after the sprite slots on line
    and before sprite 0 slot on the next line. Stop wins when equal.
    Exercise old active and idle cursor states at every PAL raster position.
    """
    new_start=stream[0];new_stop=stream[8]
    assert new_start==line-HANDOFF_Y+SPRITE_Y and new_stop==new_start+16
    assert stream[9]&0x66==0 and bool(stream[9]&0x80)==attached and reset>>8==line+1
    assert stream[2:4]==stream[8:10] and stream[4:8]==bytes(4) and stream[10:16]==bytes(6)
    count=0
    for old_y in range(-16,312):
        # The old cursor may be active when the overlay takes over.
        active=old_y<=line<old_y+16
        pointer=0
        start=stop=reset>>8
        visible=[]
        headers=[]
        for beam in range(line+1,new_stop+1):
            if beam==start:active=True
            if beam==stop:
                active=False
                headers.append(pointer)
                assert pointer+HEAD<=len(stream)
                start,stop=stream[pointer],stream[pointer+8]
                pointer+=HEAD
            elif active:
                assert pointer+16<=len(stream)
                visible.append((beam,pointer))
                pointer+=16
        assert headers==[0,TAIL] and pointer==SPRITE_BYTES and not active
        assert visible==[(new_start+i,HEAD+16*i) for i in range(16)]
        assert start==stop==0
        count+=1
    return count


def main():
    p=argparse.ArgumentParser()
    p.add_argument('raw',type=Path);args=p.parse_args()
    code=args.raw.read_bytes()
    faults={'gfx':10,'intuition':11,'screen':12,'window':13,'blank':13,'video':14,
            'ucl':18,'cinit':18,'merge':19,'focus':17,'close':92,
            'make1':14,'make2':19,'make3':21,'rethink1':14,'rethink2':19,'rethink3':21,
            'stream':15,'streamtype':15,'calibration':17,'mergewait':19,
            'mergeline':19,'mergeextra':19,'mergeorder':19,'focusoverlay':20,
            'datawidth':15,'dataalign':15,'dataend':15,'dataterm':15,'evenattach':15,
            'streamalign':15,'widthget':16,'fmodeget':16,'calibrationctl':17,
            'pairctl':17,'pairpos':17,'mergefmode':19,'widthdrift':20,'detachpersist':90,'closefallback':92,
            'neutralpixels':15,'neutralattach':15,'neutraldrift':20,'mergeodd':19,'mergeodddata':19,
            'memtype':14,'evendmaattach':15,'neutraldmaattach':15,'neutraldmadrift':20,
            'calibrationdma':17,'pairdma':17,'memtype1':14,'memtype2':14,
            'datatermlast':15,'fmodeget4':16,'fmodeget8':16,'mergefmode4':19,'mergefmode8':19}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    cases=0;abstract_cases=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (32,44,60):
                for initial_width in (1,2,4):
                    m=Model(code,base,version,top=top,initial_width=initial_width)
                    assert m.run()==0 and m.seen_overlay and m.copper_freed and m.stream_freed and m.normal_cursor
                    assert m.abstract_cases==656 and m.mouse_moves>0 and m.mouse_recursive_moves==0
                    abstract_cases+=m.abstract_cases
                    cases+=1
            for fault,rc in dict(faults,**({'oddmissing':15,'odddmamissing':15} if version!=39 else {})).items():
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                cases+=1
    print('S3A3_P3C_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P3C_ABSTRACT_HANDOFF_CASES',abstract_cases)
    print('REAL_DMA_AND_OS_RENDER_NOT_TESTED')

if __name__=='__main__':main()
