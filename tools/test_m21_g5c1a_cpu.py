#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute the candidate's actual gated AP20 group in two placement models."""
from itertools import product
from struct import pack,unpack_from
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE
from unicorn.m68k_const import *
from test_m19_s1p1c_amos_bank_commit import Machine as BankModel,fixture,CODE,EXEC,AMOS,HEAD,CUR_BANKS,ALT_HEAD,STACK,MAX_ALLOC,STOP,REGS
from m19_s1_agsp_bank import empty_bank,parse_payload
from m19_s2i_agsp_edit import insert_blank,delete_range,palette_rgb
from compiler_relocation import unpack_ap20
from audit_ap20 import walk_tokens

STATE=0x100000
OWNER=0x120000
SCREEN=0x130000
ARGS=0x140000
TASK=0x160000
ROOT=0x170000
SELECT=CODE+6390
CELL=STATE+62884
NAMES=('aga sprite bank','aga sprite bank free','aga sprite hotspot',
       'aga del sprite','aga ins sprite','aga sprite palette')
D=[UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7]
A=[UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6,UC_M68K_REG_A7]

class Machine(BankModel):
    def __init__(self,image,layout):
        self.uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0,0x400000)
        t,p,_=unpack_ap20(image)
        self.code=p[203];self.uc.mem_write(CODE,self.code)
        self.uc.mem_write(CODE+0x10000,b'\x4e\x75')
        self.layout=layout
        self.entries={}
        for row in walk_tokens(t):
            if row['name'] not in NAMES or not row['signature']:continue
            i=row['instruction'] if row['signature'][0]=='I' else row['function']
            group,off=unpack_from('>HH',p[i],2);assert group==203
            self.entries[row['name']]=(row['signature'],off)
        assert len(self.entries)==len(NAMES)
        self.put32(4,EXEC);self.put16(EXEC+16,690);self.put16(EXEC+20,40)
        self.put32(CUR_BANKS,HEAD);self.put32(HEAD,0)
        self.put32(AMOS+456,STATE);self.put32(STATE+64926,OWNER)
        self.uc.mem_write(CELL,bytes.fromhex('00000000414753490001001000000000'))
        for offset,value in ((0,3),(4,SCREEN),(36,320),(40,256),(96,1),(100,7),
                             (104,1),(536,3),(552,AMOS)):
            self.put32(OWNER+offset,value)
        self.allocations={};self.freed=[];self.created=[];self.notes=[]
        self.calls=[];self.newptr=0x210000;self.alloc_fail=False
        self.race=False;self.race_done=False;self.old_node=None;self.last_lookup=None
        self.stage_fail=False;self.on_stage=None;self.on_node=None
        self.named=0;self.forbidden=0;self.sem_owner=False
        for off in (534,294,132,138,594,576,570,684,690):
            self.uc.mem_write(EXEC-off,b'\x4e\x75')
        self.code_hook=self.uc.hook_add(UC_HOOK_CODE,self.on_code)
    def on_code(self,uc,address,size,user):
        op=EXEC-address
        if op==294:uc.reg_write(D[0],TASK);return
        if op==132:self.forbidden+=1;return
        if op==138:self.forbidden-=1;assert self.forbidden>=0;return
        if op==594:
            assert self.forbidden;uc.reg_write(D[0],self.named);return
        if op==576:
            assert self.forbidden and self.named and not self.sem_owner
            self.sem_owner=True;self.put32(self.named+40,TASK);self.put16(self.named+14,1)
            uc.reg_write(D[0],1);return
        if op==570:
            assert self.forbidden and self.sem_owner
            self.sem_owner=False;self.put32(self.named+40,0);self.put16(self.named+14,0);return
        if op==684:
            if self.on_stage:
                callback=self.on_stage;self.on_stage=None;callback(self)
            uc.reg_write(D[0],0 if self.stage_fail else self.allocate(uc.reg_read(D[0])));return
        if op==690:
            ptr=uc.reg_read(A[1]);assert ptr in self.allocations
            del self.allocations[ptr];self.freed.append(ptr);return
        if CODE<=address<CODE+len(self.code) and self.read(address,6)==bytes.fromhex('fe11f700005b') and self.on_node:
            callback=self.on_node;self.on_node=None;callback(self)
        return super().on_code(uc,address,size,user)
    def call(self,name,*args,want=None,mono=False):
        sig,off=self.entries[name]
        stub=CODE-0x100
        blob=pack('>HhHH',0x6100,CODE-stub-2,off,0x4e75) if self.layout=='runtime' else pack('>HIHH',0x4eb9,CODE,off,0x4e75)
        self.uc.mem_write(stub,blob)
        stop=stub+len(blob)-2
        for i,r in enumerate(D+A):self.uc.reg_write(r,0x12340000+i)
        self.uc.reg_write(UC_M68K_REG_SR,0)
        for r,v in ((A[3],ARGS),(A[5],AMOS),(A[7],STACK),(D[3],args[-1]&0xffffffff)):
            self.uc.reg_write(r,v)
        for i,value in enumerate(reversed(args[:-1])):self.put32(ARGS+4*i,value&0xffffffff)
        saved={r:self.uc.reg_read(r) for r in D+A[:7]}
        end=CODE+34+off if mono else stop
        self.uc.emu_start(stub,end,count=5000000)
        assert self.uc.reg_read(UC_M68K_REG_PC)==end,(name,self.layout)
        assert self.uc.reg_read(A[7])==STACK-(4 if mono else 0)
        for r,v in saved.items():
            if not mono and r==A[3]:v+=4*(len(args)-1)
            if not mono and sig[0]!='I' and r in (D[2],D[3]):v=0 if r==D[2] else want&0xffffffff
            assert self.uc.reg_read(r)==v,(name,r,hex(self.uc.reg_read(r)),hex(v))
        assert not self.forbidden and not self.sem_owner
    def select(self,n):self.call(NAMES[0],n)
    def palette(self,i,p,want):self.call(NAMES[5],i,p,want=want)
    def insert(self,i,w,h,d,want=1):self.call(NAMES[4],i,w,h,d,want=want)
    def delete(self,i,j,want=1):self.call(NAMES[3],i,j,want=want)
    def hotspot(self,i,x,y,want=1):self.call(NAMES[2],i,x,y,want=want)
    def free(self,n,want=1):self.call(NAMES[1],n,want=want)
    def snapshot(self):
        return (self.bank(29),self.bank(30),self.bynum(29),self.bynum(30),
                set(self.allocations),list(self.notes),self.read(OWNER,8332))
    def reject(self,fn,*args):
        before=self.snapshot();fn(*args,want=0);assert self.snapshot()==before
    def global_root(self):
        node=ROOT-56;self.named=node
        self.uc.mem_write(node,bytes(1712))
        self.uc.mem_write(node+8,b'\x0f');self.put32(node+10,node+76)
        self.put32(node+48,0x41475350);self.put32(node+52,0x000c06b0)
        self.uc.mem_write(node+76,b'AMOSPro.AGA.AGSP.S1.root.v1\0')
        self.put32(ROOT+4,AMOS);self.put32(ROOT+8,STATE);self.put32(ROOT+12,SCREEN)
        self.put32(ROOT+48,TASK)
        self.put32(ROOT+1648,0x80000010);self.put32(ROOT+1652,0x00000010)
        self.put32(CELL,ROOT)
    def clear_root(self):self.named=0;self.put32(CELL,0)

def run(image):
    cases=0
    for layout,pf in product(('runtime','direct'),(1,2)):
        m=Machine(image,layout);m.put32(OWNER+104,pf)
        m.select(29);assert m.bank(29)==empty_bank()
        m.palette(1,0,-1)
        for i,(w,h,d) in enumerate(((16,1,2),(32,13,4),(64,256,2)),1):
            want=insert_blank(m.bank(29),i,w,h,d,registry_present=False)
            m.insert(i,w,h,d);assert m.bank(29)==want
        for args in ((1,16,1,2),(0,16,1,2),(4,8,1,2),(4,64,257,4),(4,64,1,3)):
            m.reject(m.insert,*args)
        m.palette(2,15,0);m.palette(1,16,-1);m.palette(0,0,-1)
        want=delete_range(m.bank(29),1,3,registry_present=False)
        m.delete(1,3);assert m.bank(29)==want and len(want)==32
        m.reject(m.delete,1,3)
        m.make_bank(30,b'AGASPRT ',fixture());m.select(30)
        raw=m.bank(30);m.palette(1,1,palette_rgb(raw,1,1))
        m.hotspot(1,-32768,32767);hot=m.bank(30)
        assert hot!=raw and int.from_bytes(hot[24:28],'big')==int.from_bytes(raw[24:28],'big')+1
        m.hotspot(1,-32768,32767);assert m.bank(30)==hot
        m.reject(m.hotspot,1,-32769,0)
        m.free(29);m.palette(1,1,palette_rgb(hot,1,1))
        m.free(30);m.palette(1,1,-1);assert m.bank(30)==hot
        m.free(30);m.select(29)
        m.stage_fail=True;m.reject(m.insert,8,16,1,2);m.stage_fail=False
        m.alloc_fail=True;m.reject(m.insert,8,16,1,2);m.alloc_fail=False
        m.put32(CELL,0x180000);m.reject(m.insert,8,16,1,2);m.free(29,0);m.put32(CELL,0)
        # Registry appearance after both kinds of allocation.
        for field in ('on_stage','on_node'):
            before=m.bank(29);nodes=set(m.allocations)
            setattr(m,field,lambda q:q.put32(CELL,0x180000))
            m.insert(8,16,1,2,0)
            assert m.bank(29)==before and set(m.allocations)==nodes
            m.put32(CELL,0)
        # A foreign named node cannot be accepted as absence.
        m.named=ROOT-56;m.reject(m.insert,8,16,1,2);m.named=0
        # A valid global-only root is borrowed and released, no DMA.
        m.global_root();want=insert_blank(m.bank(29),8,16,1,2,registry_present=False)
        m.insert(8,16,1,2);assert m.bank(29)==want
        m.clear_root()
        m.global_root()
        for off in (4,8,12,48,1648,1652):m.put32(ROOT+off,0)
        m.put32(CELL,0)
        foreign=m.read(ROOT-56,1712)
        m.reject(m.insert,9,16,1,2)
        assert m.named==ROOT-56 and m.read(ROOT-56,1712)==foreign
        m.clear_root()
        m.put32(OWNER+552,0);m.palette(8,0,-1);m.free(29,0);m.put32(OWNER+552,AMOS)
        m.select(4);m.palette(8,0,-1)
        m.select(29);node=m.bynum(29);m.put32(node+48,0xffffffff)
        m.reject(m.insert,9,16,1,2);m.reject(m.delete,8,8)
        m.palette(8,0,0)
        m.put32(STATE+64926,0)
        for name,args in zip(NAMES,((29,),(29,),(8,0,0),(8,8),(9,16,1,2),(8,0))):
            m.call(name,*args,mono=True)
        cases+=1
    print('M21_G5C1A_CPU_PASS',cases,'layout/PF pairs, AGSP payload, rollback, no DMA, mono route')
