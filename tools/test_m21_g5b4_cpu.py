#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact native AP20 bank edits, byte oracle and independent refusal snapshots."""
from itertools import product
from pathlib import Path
from test_m21_g5b3c2_cpu import Machine as Parent, db
from m19_p0a_multi_bob_abk import parse_payload, delete_images, insert_blank_image
from test_m21_alpha36_public_db_cpu import CTX

DEL,INS='aga del bob','aga ins bob'
class Machine(Parent):
    extra_entries=Parent.extra_entries+(DEL,INS)
    fail_node=False
    def service(self,name):
        if name=='Lst.Cree' and self.fail_node:
            self.m.reg_write(db.D[0],0);self.m.reg_write(db.A[1],0)
            return
        return super().service(name)
    def bank(self,n):
        node=self.find(n)
        return bytes(self.m.mem_read(node+24,self.get(node+4)-16)) if node else None
    def reject(self,cmd,args):
        snapshot=lambda:(self.bank(28),self.bank(29),self.find(28),self.find(29),
                         self.pages(),self.changes,set(self.nodes),dict(self.vec),
                         dict(self.variants),bytes(self.m.mem_read(CTX,8332)))
        before=snapshot()
        self.invoke(cmd,args,0)
        assert before==snapshot(),(cmd,args)
    def edit(self,cmd,args,want):
        pages=self.pages();changes=self.changes;n=self.find(args[0]);nodes=set(self.nodes)
        other=self.bank(29 if args[0]==28 else 28)
        self.invoke(cmd,args)
        assert self.bank(args[0])==want and self.find(args[0])!=n
        assert self.pages()==pages and self.changes==changes+1
        assert self.bank(29 if args[0]==28 else 28)==other
        assert len(self.nodes)==len(nodes) and n not in self.nodes

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(1,2,4),(1,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke('aga bob bank',(28,)) # publish native group base before snapshot
        q.reject(INS,(28,1,16,8,1))
        q.invoke('aga double buffer')
        q.install(28,[(17,7,1,None),(33,7,1,bytes([1]*231))])
        q.install(29,[(8,4,1,None)])
        q.invoke('aga bob bank',(28,))
        q.invoke('aga bob blit',(2,3,4)) # warm cache
        for cmd,args in ((DEL,(28,4,2)),(DEL,(28,4,4)),(DEL,(28,1,0)),
                         (INS,(28,1,16,8,1)),(INS,(28,3,4097,1,1)),
                         (INS,(28,3,4096,4096,8)),(INS,(28,3,0,8,1)),
                         (INS,(28,3,16,8,9)),(INS,(4,3,16,8,1)),
                         (INS,(30,3,16,8,1)),(INS,(28,4097,16,8,1))):
            q.reject(cmd,args)
        q.invoke('aga playfield select',(2,));q.reject(DEL,(28,1,1))
        q.invoke('aga playfield select',(1,))
        q.ctx(3052,1);q.reject(DEL,(28,1,1));q.ctx(3052,0)
        q.invoke('aga bob',(1,2,3,2));q.reject(DEL,(28,1,1))
        q.invoke('aga bob draw');q.invoke('aga bob off',(1,));q.reject(DEL,(28,1,1))
        q.invoke('aga bob clear')
        n=q.find(28)
        for offset,value in ((24,0),(44,0),(48,0xffffffff)): # magic, payload size, generation
            old=q.get(n+offset);q.put(n+offset,value)
            q.reject(DEL,(28,1,1))
            q.put(n+offset,old)
        q.fail_node=True;q.reject(DEL,(28,1,1));q.fail_node=False
        q.edit(DEL,(28,1,1),delete_images(q.bank(28),1,1))
        # Selected shadow updated: lazy restage without another Bob Bank.
        q.invoke('aga bob blit',(2,5,7))
        q.edit(INS,(29,3,17,5,1),insert_blank_image(q.bank(29),3,17,5,1))
        q.edit(DEL,(28,2,2),delete_images(q.bank(28),2,2))
        assert not parse_payload(q.bank(28)).images
        q.edit(INS,(28,4,17,5,1),insert_blank_image(q.bank(28),4,17,5,1))
        img=parse_payload(q.bank(28)).image(4)
        assert not any(img.planes) and not any(img.mask)
        p=q.pages();q.invoke('aga bob blit',(4,1,1));assert q.pages()==p
        q.invoke('aga bob',(1,3,4,4));q.invoke('aga bob off',(1,))
        q.invoke('aga screen close')
        assert q.context_freed and not q.vec and not q.variants and not q.snaps
        cases+=1
    print('M21_G5B4_CPU_PASS',cases,'layout/depth pairs; full payload oracle, rollback, empty/reinsert, selected shadow, lazy cache, close')

if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
