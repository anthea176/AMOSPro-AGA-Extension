#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual candidate AP20 group dispatch and public owner through modeled V39 OS.
Two runtime/compiler relocation layouts; not AMOS/Compiler/WinUAE proof."""
import argparse
from pathlib import Path
from struct import pack,unpack_from
from hashlib import sha256
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
import test_m21_alpha36_owner_cpu as owner
import test_m21_p1c_native_cpu as c
import test_m21_p1b_native_cpu as b
from build_m21_alpha36_public_in_memory import build, make_routes, ANCHOR_DELTA, ROUTED
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import walk_tokens

AMOS=0x80000
ARGS=0x82000
ENTRY=0x90000
EXEC=c.EXEC
# Actual allocation/pinning hooks, in addition to original OS mocks.
b.OS_VECTORS.update({EXEC-198:'ctxalloc',EXEC-210:'ctxfree',
                     EXEC-552:'openlib',EXEC-414:'closelib'})

class Machine(owner.Machine):
    context_size=576
    def __init__(self,image,compiled):
        super().__init__(b'\x4e\x75',320,256,4,4,0)
        self.config=b.Config(mode=0,w1=320,h1=256,d1=4,w2=320,h2=256,d2=4)
        self.uc.mem_write(b.CTX,bytes(self.context_size))
        self.uc.mem_write(EXEC+297,b'\x02')
        self.uc.mem_write(b.INTUI+16,pack('>H',780))
        self.alloc=False
        self.libs=[]
        self.fail_lib=''
        self.compiled=compiled
        tokens,parts,_=unpack_ap20(image)
        self.parts=parts
        self.rows=list(walk_tokens(tokens))
        self.rows_by_name={r['name']:r for r in self.rows if r['signature']}
        groups={i for i,p in enumerate(parts) if p.startswith(DISPATCH_V2[:18])}
        assert 146 in groups and len(groups)>10
        offsets=[]; off=0
        for p in parts: offsets.append(off); off+=len(p)
        if compiled:
            self.bases={g:0x200000+n*0x20000 for n,g in enumerate(sorted(groups))}
            for g,base in self.bases.items():self.uc.mem_write(base,parts[g])
            self.entries={}
            for i,p in enumerate(parts):
                if p.startswith(RBSR):
                    g,o=unpack_from('>HH',p,2)
                    addr=ENTRY+i*16
                    self.uc.mem_write(addr,b'\x4e\xb9'+pack('>I',self.bases[g])+pack('>H',o)+b'\x4e\x75')
                    self.entries[i]=addr
        else:
            base=0x200000
            self.bases={g:base+offsets[g] for g in groups}
            self.entries={i:base+offsets[i] for i,p in enumerate(parts) if p.startswith(RBSR)}
            raw=bytearray(b''.join(parts))
            shape=parts.copy()
            for g in groups:shape[g]=DISPATCH_V2+parts[g][len(DISPATCH_V2):]
            for i,disp in pc16_displacements(shape).items():
                raw[offsets[i]:offsets[i]+4]=pack('>Hh',0x6100,disp)
            self.uc.mem_write(base,bytes(raw))
        self.state=self.bases[146]+34+0x1a0
        self.anchor=self.state+ANCHOR_DELTA
        self.oldend=self.bases[146]+34+0x38
        assert bytes(self.uc.mem_read(self.anchor,4))==bytes(4)
        # Reproduce actual initializer (not an invented State address).
        self.memput(AMOS+456,0); self.memput(AMOS+460,0); self.memput(AMOS+464,0)
        self.invoke_entry(0,(),init=True)
        assert self.read(AMOS+456)==self.state
        assert self.read(AMOS+460)==self.read(AMOS+464)==self.oldend
    def os_call(self,uc,address,size,user):
        op=b.OS_VECTORS.get(address)
        if op in ('ctxalloc','ctxfree','openlib','closelib'):
            assert self.reg(b.A[6])==EXEC
            out=0
            if op=='ctxalloc':
                assert not self.alloc and self.reg(b.D[0])==self.context_size and self.reg(b.D[1])==0x10001
                self.uc.mem_write(b.CTX,bytes(self.context_size)); self.alloc=True; out=b.CTX
            elif op=='ctxfree':
                assert not self.libs and self.alloc and self.reg(b.A[1])==b.CTX and self.reg(b.D[0])==self.context_size
                assert not self.screen_alive and not self.bitmap_alive and self.read(self.anchor)==0
                self.alloc=False
            elif op=='openlib':
                x=self.reg(b.A[1]); s=bytes(uc.mem_read(x,32)).split(b'\0')[0].decode('ascii')
                assert self.reg(b.D[0])==39
                if s!=self.fail_lib:
                    out={'intuition.library':b.INTUI,'graphics.library':b.GFX}[s]
                    self.libs.append(out)
            else:
                x=self.reg(b.A[1]); assert x in self.libs
                self.libs.remove(x)
            self.set(b.D[0],out); self.set(b.D[1],0xdeadbeef)
            self.set(b.A[0],0xbad000); self.set(b.A[1],0xbad100)
            self.events.append(op)
            return
        return super().os_call(uc,address,size,user)
    def invoke_entry(self,i,args,expected=None,instr=False,init=False,target=None):
        for j,r in enumerate(b.D+b.A[:7]):self.set(r,0x12340000+j)
        if init:self.set(b.D[1],0x41506578)
        if args:self.set(b.D[3],args[-1]&0xffffffff)
        if len(args)>1:self.uc.mem_write(ARGS,pack('>'+str(len(args)-1)+'I',*(x&0xffffffff for x in args[-2::-1])))
        self.set(b.A[3],ARGS); self.set(b.A[5],AMOS)
        self.set(UC_M68K_REG_SR,0x2000); self.set(b.A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        keep={r:self.reg(r) for r in (b.D+b.A[:7]) if r not in (b.D[2],b.D[3],b.A[3])}
        if instr:keep.update({r:self.reg(r) for r in b.D[2:4]})
        stop=target if target is not None else b.STOP
        self.uc.emu_start(self.entries[i],stop,count=2000000)
        assert self.reg(UC_M68K_REG_PC)==stop,(i,hex(self.reg(UC_M68K_REG_PC)),self.events[-20:])
        if not init:
            assert all(self.reg(r)==v for r,v in keep.items()), (i,[(r,hex(v),hex(self.reg(r))) for r,v in keep.items() if self.reg(r)!=v])
            assert self.reg(b.A[3])==ARGS+(0 if target is not None else 4*max(0,len(args)-1))
            assert self.reg(b.A[7])==b.STACK+(4 if target is None else -4)
            if expected is not None:assert self.reg(b.D[2])==0 and self.reg(b.D[3])==expected&0xffffffff,(i,args,expected,hex(self.reg(b.D[3])),self.events[-20:])
    def invoke(self,name,args=(),expected=None):
        r=self.rows_by_name[name]
        instr=r['signature'][0]=='I'
        self.invoke_entry(r['instruction'] if instr else r['function'],args,expected,instr)
    def end(self,uncertain=False):
        # Enter actual callback with full original AMOS register set;
        # stop before legacy End body, which is independently qualified.
        ptr=self.read(AMOS+460)
        self.entries[-1]=ptr
        self.invoke_entry(-1,(),instr=True,target=None if uncertain else self.oldend)
    def legacy_trace(self):
        for r in self.rows:
            if not r['signature'] or r['name'] in ('aga dual playfield open','aga playfield select'):continue
            i=r['instruction'] if r['signature'][0]=='I' else r['function']
            g,o=unpack_from('>HH',self.parts[i],2)
            self.invoke_entry(i,(),instr=True,target=self.bases[g]+34+o)
    def check_closed(self):
        assert not self.alloc and not self.libs and self.read(self.anchor)==0
        assert self.read(AMOS+460)==self.read(AMOS+464)==self.oldend
        assert not self.screen_alive and not self.bitmap_alive

def main(vasm):
    image=build(vasm)
    calls=0
    for compiled in (False,True):
        m=Machine(image,compiled)
        m.legacy_trace()
        m.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
        assert m.read(m.anchor)==b.CTX and m.read(b.CTX)==3 and m.alloc
        assert m.read(m.state)==0 and len(m.libs)==2
        m.invoke('aga dual playfield open',(320,256,16,16,0x440),0)
        m.invoke('aga screen open',(320,256,16,0),0)
        m.invoke('aga playfield select',(2,),1)
        m.invoke('aga palette set',(3,12,34,56),1)
        m.invoke('aga palette get',(3,),0x0c2238)
        m.invoke('aga playfield select',(3,),0)
        assert m.read(b.CTX+104)==2
        m.invoke('aga blit fill',(0,0,320,256,3),0) # no DB, no grant
        m.invoke('aga wait vbl')
        # All non-supported legacy tokens fail before OS or foreign-state calls.
        for r in m.rows:
            if not r['signature'] or r['name'] in ROUTED or r['name'] in ('aga dual playfield open','aga playfield select'):continue
            sig=r['signature']
            nargs=len(sig[1:].split(',')) if sig[1:] else 0
            i=r['instruction'] if sig[0]=='I' else r['function']
            old_events=len(m.events)
            m.invoke_entry(i,tuple([0]*nargs),None if sig[0]=='I' else 0,sig[0]=='I')
            assert len(m.events)==old_events
            calls+=1
        m.invoke('aga screen close')
        m.check_closed()
        m.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
        # End hook cleans and tail-jumps legacy End. At direct callback entry
        # there is no AP20 stub frame, so independently use explicit close.
        ptr=m.read(AMOS+460); assert ptr!=m.oldend
        m.set(b.A[5],AMOS);m.set(UC_M68K_REG_SR,0x2000);m.set(b.A[7],b.STACK);m.memput(b.STACK,b.STOP)
        m.uc.emu_start(ptr,m.oldend,count=2000000)
        assert m.reg(UC_M68K_REG_PC)==m.oldend and m.reg(b.A[7])==b.STACK
        m.check_closed()
        m.fail_lib='graphics.library'
        m.invoke('aga dual playfield open',(320,256,16,16,0x440),0);m.check_closed()
        m.fail_lib=''
        m.invoke('aga dual playfield open',(320,256,3,16,0x440),0);m.check_closed()
        m.invoke('aga dual playfield open',(320,256,16,16,0x21440),0);m.check_closed()
        m.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
        m.fail_close_once=True
        m.invoke('aga screen close')
        assert m.alloc and m.read(b.CTX)==2 and m.read(m.anchor)==b.CTX
        m.invoke('aga screen close');m.check_closed()
    print('M21_ALPHA36_PUBLIC_CPU_PASS',calls,'unsupported calls plus every original route; Open/Palette/Select/Close/End/retry, both relocation layouts',sha256(image).hexdigest())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
