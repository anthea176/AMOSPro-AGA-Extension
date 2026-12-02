#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute P4a dual-stream attached 16px motion probe against a strict OS-call model.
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
STREAM,STREAM_BYTES=0x6a000,4096
ODD=STREAM+STREAM_BYTES
STREAM_TOTAL=2*STREAM_BYTES
SPRITE_BYTES,HEAD,BODY,TAIL,DATA_STRIDE=72,4,64,68,128
HANDOFF_Y,HANDOFF_H,SPRITE_Y=32,0x40,112
MOVE_FRAMES,MAX_RETRIES=256,32
STOP,STACK=0x40000,0x8f000
MASK=0xffffffff


def trajectory(t):
    assert 0<=t<MOVE_FRAMES
    side,i=divmod(t,64)
    return ((20+i,112),(83,112+i),(83-i,175),(20,175-i))[side]


class Model:
    def __init__(self,code,base,version,fault=None,top=44):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x90000)
        self.u.mem_write(base,code)
        self.base,self.size,self.fault,self.top=base,len(code),fault,top
        self.fmode=0
        self.version=version
        self.source_pixels={}
        self.placements={}
        self.attach_repairs=set()
        self.normal_cursor=False
        self.mouse_moves=0
        self.mouse_recursive_moves=0
        self.stream_snapshot=None
        self.irq=False;self.beam=None;self.publish_writes=[]
        self.motion_requested=[];self.motion_positions=[]
        self.beam_reads=0;self.motion_late=0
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
        self.w8(GFX+237,3)
        self.w16(GFX+444,1);self.w16(GFX+446,0);self.w8(GFX+448,1)
        self.w32(TAB,0x12345678)  # foreign OS pointer identity, never dereference
        self.w32(VIEW,VP);self.w32(VIEW+4,CPR)
        self.w32(CPR+4,LOF);self.w16(CPR+8,1);self.w32(LOF,0xfffffffe)
        self.w32(VP+4,CM);self.w16(VP+24,320);self.w16(VP+26,256)
        self.w16(VP+32,0x5000)
        self.vectors={}
        for lib,offsets in ((EX,(552,414,198,210,534,132,138,120,126)),
             (GFX,(792,708,192,270,384,390,1020,930,426,594,378,372,366,414,546,1032)),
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
        if self.version==39 and n==1 and p in [DATA+i*DATA_STRIDE+3 for i in (3,5,7)]:
            i=(p-DATA)//DATA_STRIDE
            assert not self.own and DESCS+16*i in self.data
            assert v==0x80 and i not in self.attach_repairs
            self.attach_repairs.add(i)
            return
        if self.seen_overlay and STREAM<=p<STREAM+STREAM_TOTAL:
            assert self.irq and self.beam is not None
            assert 0<=self.beam<=self.top+HANDOFF_Y-16
            assert n==4 and p==(STREAM,ODD)[len(self.publish_writes)]
            assert self.motion_requested[-1]==trajectory(len(self.motion_positions))
            expected=int.from_bytes(self.calibration,'big')|(0x80 if p==ODD else 0)
            assert v==expected,(hex(v),hex(expected))
            self.publish_writes.append(p)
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
            if self.stream_snapshot is None:assert stream[:HEAD]==self.calibration
            else:assert stream+odd==self.stream_snapshot
            assert stream[HEAD:TAIL]==self.source_pixels[0]
            assert stream[HEAD:TAIL]==bytes(self.u.mem_read(DATA+HEAD,BODY))
            assert stream[TAIL:]==bytes(STREAM_BYTES-TAIL)
            assert odd[:3]==stream[:3] and odd[3]==(stream[3]|0x80)
            assert odd[HEAD:TAIL]==self.source_pixels[1] and odd[TAIL:]==bytes(STREAM_BYTES-TAIL)
            assert self.r16(GFX+444)==1 and self.r16(GFX+446)==0
            assert {ch:self.placements[ch] for ch in range(2,8)}=={ch:(20+64*(ch//2),96) for ch in range(2,8)}
            if not self.seen_overlay:assert self.placements[1]==(20,SPRITE_Y)
            assert self.r32(TAB+4)==DESCS+16
            neutral=bytes(self.u.mem_read(DATA+DATA_STRIDE,SPRITE_BYTES))
            assert neutral[3]&0x80==0 and neutral[HEAD:]==bytes(SPRITE_BYTES-HEAD)
            for pair in range(4):
                even=stream[:SPRITE_BYTES] if pair==0 else bytes(self.u.mem_read(DATA+2*pair*DATA_STRIDE,SPRITE_BYTES))
                other=odd[:SPRITE_BYTES] if pair==0 else bytes(self.u.mem_read(DATA+(2*pair+1)*DATA_STRIDE,SPRITE_BYTES))
                assert even[:3]==other[:3] and other[3]==(even[3]|0x80)
                assert decode_pair(even,other)==[(y//4)*4+x//4 for y in range(16) for x in range(16)]
            if not self.seen_overlay:self.abstract_cases+=abstract_handoff(line,reset,stream)+abstract_handoff(line,reset,odd,True)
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
            words.append(0x01fc0000|(4 if self.fault=='mergefmode' else 0))
            words+=[0xfffffffe]
            self.seen_overlay=True
        else:words=[0xfffffffe]
        self.u.mem_write(LOF,pack('>'+str(len(words))+'I',*words))
        self.w16(CPR+8,len(words));self.w32(GFX+50,LOF)
    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc];self.calls.append((lib,off))
        if self.depth:assert lib==EX and off in (132,138,534)
        if self.irq:assert (lib,off) in ((GFX,384),(EX,126)),(lib,off)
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
                if n==STREAM_TOTAL and self.fault=='streamalign':p+=1
                assert self.d(1)==(0x10001 if n==12 else 0x10002)
                assert p not in self.alloc
                self.alloc.add(p);self.u.mem_write(p,bytes(n));self.ret(p)
            elif off==210:
                p=self.a(1)
                assert p in self.alloc
                if p==BLANK:assert not self.window and self.d(0)==72
                elif p in (STREAM,STREAM+1):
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
            elif off==120:
                assert not self.irq and self.depth==0 and self.seen_overlay
                self.irq=True;self.beam=None;self.publish_writes=[]
            elif off==126:
                assert self.irq and self.depth==0
                if self.publish_writes:
                    assert self.publish_writes==[STREAM,ODD]
                    assert self.beam is not None and self.beam<=self.top+HANDOFF_Y-16
                    stream=bytes(self.u.mem_read(STREAM,STREAM_BYTES))
                    odd=bytes(self.u.mem_read(ODD,STREAM_BYTES))
                    assert stream[:HEAD]==self.calibration and odd[:3]==stream[:3] and odd[3]==(stream[3]|0x80)
                    assert stream[HEAD:]==self.stream_snapshot[HEAD:STREAM_BYTES]
                    assert odd[HEAD:]==self.stream_snapshot[STREAM_BYTES+HEAD:]
                    x,y=self.motion_requested[-1]
                    assert stream[0]==y+self.top and stream[2]==y+self.top+16
                    assert (stream[1]*2+(stream[3]&1))==x+64
                    self.motion_positions.append((x,y))
                    self.stream_snapshot=stream+odd
                self.irq=False;self.beam=None;self.publish_writes=[]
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
                    assert self.own==set(range(1,8)) and self.r16(GFX+444)==1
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
            # of our Copper streams. Mouse motion must not change private headers.
            if self.hidden and self.r32(TAB+4):
                self.mouse_moves+=1
                q=self.r32(self.r32(TAB+4))
                if self.fault=='neutraldrift' and self.seen_overlay and self.frames==90:
                    self.w8(q+3,self.r8(q+3)|0x80)
                if self.r8(q+3)&0x80:
                    self.mouse_recursive_moves+=1
                    self.w16(q,((self.frames%200)<<8)|((self.frames*3)&127))
            if self.r32(VP+20) and self.stream_snapshot is not None:
                assert bytes(self.u.mem_read(STREAM,STREAM_TOTAL))==self.stream_snapshot
            if self.fault=='focus' and self.frames==8:self.w32(VIEW,0)
            if self.fault=='focusoverlay' and self.seen_overlay and self.frames==90:self.w32(VIEW,0)
            if self.fault=='widthdrift' and self.seen_overlay and self.frames==90:
                self.w16(GFX+444,2);self.w16(GFX+446,4)
            if self.fault=='lofduring' and self.seen_overlay and self.frames==90:
                self.w32(GFX+50,LOF+4)
        elif off==384:
            assert self.irq and self.beam is None and self.motion_requested
            self.beam_reads+=1
            limit=self.top+HANDOFF_Y-16
            late=self.fault=='beamlate' or (self.fault=='beamlateonce' and self.beam_reads==1)
            self.beam=511 if self.fault=='beamoutside' else (limit+1 if late else (limit if self.fault=='beamlimit' else 4))
            if self.beam>limit:self.motion_late+=1
            self.ret(self.beam)
        elif off==390:
            assert (self.d(0),self.d(1),self.d(2))==(4,16,16)
            self.w16(self.a(0),2);self.w16(self.a(0)+2,16);self.w8(self.a(0)+5,4)
        elif off==1020:
            i=self.ac;self.ac+=1
            tags=self.tags(self.a(1))
            attached=i in (3,5,7)
            assert tags==({0x81000000:16,0x81000008:1} if attached else {0x81000000:16})
            if self.fault=='data'+str(i):self.ret(0);return
            bm=self.a(2)
            assert self.r16(bm)==2 and self.r16(bm+2)==16 and self.r8(bm+5)==4
            planes=[bytes(self.u.mem_read(self.r32(bm+8+4*k),32)) for k in range(4)]
            low,high=planes[2:4] if attached else planes[:2]
            pixels=b''.join(low[j:j+2]+high[j:j+2] for j in range(0,32,2))
            assert len(pixels)==BODY
            if i==1:
                assert pixels==bytes(BODY)
                if self.fault=='neutralpixels':pixels=b'\xff'+pixels[1:]
            else:
                assert any(pixels) and self.source_pixels.setdefault(int(attached),pixels)==pixels
            p=DESCS+16*i;q=DATA+DATA_STRIDE*i
            if self.fault=='dataalign' and i==0:q+=1
            self.w32(p,q);self.w16(p+4,16);self.w16(p+10,65535)
            self.w16(p+12,2 if self.fault=='datawidth' and i==0 else 1)
            self.u.mem_write(q,bytes(SPRITE_BYTES))
            self.u.mem_write(q+HEAD,pixels)
            if (attached and self.version!=39 and self.fault!='oddmissing') or (i==0 and self.fault=='evenattach') or (i==1 and self.fault=='neutralattach'):
                self.w8(q+3,0x80)
            if self.fault=='dataterm' and i==0:self.w32(q+TAIL,1)
            self.data.add(p);self.ret(p)
        elif off==930:
            ch=self.tags(self.a(1))[0x82000020];p=self.a(2);self.gets+=1
            assert 1<=ch<=7 and p==DESCS+ch*16 and ch not in self.own
            if self.fault=='get'+str(ch):self.ret(-1);return
            if not self.own:
                assert self.r8(GFX+166)==self.r8(GFX+448)==1
                self.w16(GFX+444,2 if self.fault=='widthget' else 1)
                self.w16(GFX+446,4 if self.fault=='fmodeget' else 0)
            self.own.add(ch);self.w8(GFX+166,self.r8(GFX+166)|(1<<ch))
            self.w16(p+10,ch);self.ret(ch)
        elif off==426:
            p=self.a(1);ch=self.r16(p+10)
            assert ch in self.own and self.a(0)==VP
            x,y=self.d(0),self.d(1)
            if ch==1:
                if self.seen_overlay:
                    assert (x,y)==trajectory(len(self.motion_requested))
                    self.motion_requested.append((x,y))
                else:assert (x,y)==(20,SPRITE_Y)
            else:assert (x,y)==(20+64*(ch//2),96)
            assert self.r16(GFX+444)==1 and self.r16(GFX+446)==0
            q=self.r32(p)
            assert bool(self.r8(q+3)&0x80)==(ch in (3,5,7))
            if self.version==39:assert self.attach_repairs=={3,5,7}
            else:assert not self.attach_repairs
            self.placements[ch]=(x,y)
            if ch==1:assert self.frames>=79 and set(self.placements)==set(range(1,8))
            start=y+self.top
            stop=start+16+(1 if self.fault=='calibration' and ch==1 else 0)
            ctl=(stop<<8)|(0x80 if ch in (3,5,7) else 0)|((x+64)&1)
            if self.fault=='calibrationctl' and ch==1:ctl|=0x80
            if self.fault=='pairctl' and ch==3:ctl&=~0x80
            if self.fault=='pairpos' and ch==5:x+=2
            pos=(start<<8)|((x+64)//2)
            if ch==1 and self.seen_overlay:
                if self.fault=='motionx':pos+=1
                if self.fault=='motiony':pos+=0x100
                if self.fault=='motionstop':ctl+=0x100
                if self.fault=='motionattach':ctl|=0x80
                if self.fault=='motionfine':ctl^=8
                if self.fault=='motionscan':pos|=0x80
            self.w16(q,pos);self.w16(q+2,ctl)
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
            if not self.own:self.w16(GFX+444,1);self.w16(GFX+446,0)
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
        assert self.depth==0 and not self.irq and not self.publish_writes and not self.open and not self.window
        assert self.r8(GFX+448)==1 and self.r32(TAB)==0x12345678
        if self.fault=='closefallback':
            assert not self.closed and self.own==set(range(1,8)) and self.r8(GFX+166)==255
            assert self.r16(GFX+444)==1 and STREAM in self.alloc and self.r32(VP+20)==UCL
        else:
            assert not self.own and self.r8(GFX+166)==1
            assert self.r16(GFX+444)==1 and self.r16(GFX+446)==0
            if self.fault!='close':
                assert self.closed and not self.alloc and not self.data and not self.cl
        if self.fault=='detachpersist':assert self.closed_before_release
        return self.d(0)


def decode_pair(even,odd):
    """Independent 4-bit pixel reconstruction; not a chipset renderer."""
    out=[]
    for y in range(16):
        lo=unpack('>HH',even[HEAD+4*y:HEAD+4*y+4])
        hi=unpack('>HH',odd[HEAD+4*y:HEAD+4*y+4])
        for x in range(16):
            out.append(sum(((w>>(15-x))&1)<<k for k,w in enumerate(lo+hi)))
    return out


def abstract_handoff(line,reset,stream,attached=False):
    """Abstract transition check, NOT cycle-exact DMA or ROM simulation.
    Assumption: all eight moves execute after the sprite slots on line
    and before sprite 0 slot on the next line. Stop wins when equal.
    Exercise old active and idle cursor states at every PAL raster position.
    """
    new_start=stream[0];new_stop=stream[2]
    assert line-HANDOFF_Y+SPRITE_Y<=new_start<=line-HANDOFF_Y+SPRITE_Y+63 and new_stop==new_start+16<=255
    assert stream[3]&0x66==0 and bool(stream[3]&0x80)==attached and reset>>8==line+1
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
                start,stop=stream[pointer],stream[pointer+2]
                pointer+=HEAD
            elif active:
                assert pointer+4<=len(stream)
                visible.append((beam,pointer))
                pointer+=4
        assert headers==[0,TAIL] and pointer==SPRITE_BYTES and not active
        assert visible==[(new_start+i,HEAD+4*i) for i in range(16)]
        assert start==stop==0
        count+=1
    return count


def all_motion_handoffs():
    # Abstract only: all permitted vertical positions at three representative
    # tops plus the two bounds, all old cursor positions, both ATTACH states.
    count=0
    for top in (0,32,44,60,64):
        line=top+HANDOFF_Y;reset=(line+1)<<8
        for y in range(SPRITE_Y,SPRITE_Y+64):
            start=top+y;stop=start+16
            even=bytes([start,42,stop,0])+bytes(STREAM_BYTES-4)
            odd=bytes([start,42,stop,0x80])+bytes(STREAM_BYTES-4)
            count+=abstract_handoff(line,reset,even)+abstract_handoff(line,reset,odd,True)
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
            'beamlate':22,'beamoutside':22,'lofduring':24,'motionx':23,'motiony':23,
            'motionstop':23,'motionattach':23,'motionfine':23,'motionscan':23}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    cases=0;abstract_cases=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (0,32,44,60,64):
                m=Model(code,base,version,top=top)
                assert m.run()==0 and m.seen_overlay and m.copper_freed and m.stream_freed and m.normal_cursor
                assert m.abstract_cases==656 and m.mouse_moves>0 and m.mouse_recursive_moves==0
                assert m.motion_positions==m.motion_requested==[trajectory(i) for i in range(MOVE_FRAMES)]
                assert m.beam_reads==MOVE_FRAMES and m.motion_late==0
                abstract_cases+=m.abstract_cases
                cases+=1
            for fault,rc in dict(faults,**({'oddmissing':15} if version!=39 else {})).items():
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                if fault in ('beamlate','beamoutside'):
                    assert m.motion_late==MAX_RETRIES and not m.motion_positions
                if rc==23:assert not m.motion_positions
                if fault=='lofduring':assert 0<len(m.motion_positions)<MOVE_FRAMES
                cases+=1
            for fault,late in (('beamlateonce',1),('beamlimit',0)):
                m=Model(code,base,version,fault)
                assert m.run()==0 and m.motion_positions==[trajectory(i) for i in range(MOVE_FRAMES)]
                assert m.motion_late==late and m.beam_reads==MOVE_FRAMES+late
                cases+=1
            m=Model(code,base,version,top=65)
            assert m.run()==17 and not m.motion_positions
            cases+=1
    motion_handoffs=all_motion_handoffs()
    assert motion_handoffs==5*64*656
    print('S3A3_P4A_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P4A_ABSTRACT_HANDOFF_CASES',abstract_cases+motion_handoffs)
    print('S3A3_P4A_MOTION_MODEL_PASS',MOVE_FRAMES,'positions; late retries and atomic pair guards')
    print('REAL_DMA_AND_OS_RENDER_NOT_TESTED')

if __name__=='__main__':main()
