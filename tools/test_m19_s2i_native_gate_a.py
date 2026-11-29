#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute S2i bank edits in both native AP20 placement models.

The existing independent AMOS Main/Exec/Gfx model supplies bank
publication, memory accounting, registry lifecycle and Sprite display.
The host AGSP codec is the byte-exact expected-payload oracle.
"""
import argparse,json,os
from pathlib import Path
from struct import pack,unpack_from
from itertools import product
from compiler_relocation import unpack_ap20,GETP,RBSR
from build_m19_s2i_in_memory import build_s2i,APIS,protected
from test_m19_s2h_gate_a import Ergonomic
from test_m19_s1p1c_amos_bank_commit import CODE,EXEC,HEAD,CUR_BANKS
from test_m19_s1p1i_contract_gate_a import switch_owner,bump_generation
from m19_s1_agsp_bank import parse_payload
from m19_s2i_agsp_edit import insert_blank,delete_range,palette_rgb


class Editor(Ergonomic):
    def __init__(self,image,info,layout,width,version=40):
        super().__init__(image,info,layout,width,version)
        _,parts,_=unpack_ap20(image)
        self.edits={}
        self.edit_alloc_hook=None
        for j,(name,sig) in enumerate(APIS):
            i=info['bank_edit_entries'][name]
            g,off=unpack_from('>HH',parts[i],2)
            assert parts[i-1]==GETP and parts[i][:2]==RBSR
            assert g==info['sprite_group'] and off==info['bank_edit_at']+4*j
            if layout=='runtime':
                pc=CODE-sum(map(len,parts[i:g]))
                raw=pack('>Hh',0x6100,CODE-(pc+2))+parts[i][4:]
            else:
                pc=CODE-0x400+(9+j)*0x20
                raw=pack('>HIH',0x4eb9,CODE,off)+b'\x4e\x75'
            self.uc.mem_write(pc,raw)
            self.edits[name]=pc

    def on_code(self,uc,address,size,user):
        if address==EXEC-684 and getattr(self,'edit_alloc_hook',None):
            change=self.edit_alloc_hook
            self.edit_alloc_hook=None
            change(self)
        return super().on_code(uc,address,size,user)

    def edit(self,name,*args):
        result=self.invoke_any(self.edits[name],args[-1],tuple(reversed(args[:-1])))
        return result-(1<<32) if result&0x80000000 else result

    def bank_bytes(self):
        return self.bank(29)

    def palette(self,i,pen):
        return self.edit('aga sprite palette',i,pen)

    def insert(self,i,w,h,d):
        return self.edit('aga ins sprite',i,w,h,d)

    def delete(self,first,last):
        return self.edit('aga del sprite',first,last)

    def published(self,action,args,want):
        old=self.bynum(29)
        nodes=set(self.allocations)
        notes=len(self.notes)
        frees=len(self.freed)
        temps=self.temp_tries
        flags=len(self.list_alloc_flags)
        old_events=list(self.ext_events)
        assert action(*args)==1
        new=self.bynum(29)
        assert new and new!=old
        assert self.bank_bytes()==want and self.notes[notes:]==[new]
        assert self.freed[frees:]==[old]
        assert set(self.allocations)==(nodes-{old})|{new}
        assert self.temp_tries==temps+1 and len(self.list_alloc_flags)==flags+1
        assert self.ext_events==old_events
        self.no_temps()
        self.node=new
        self.payload=want
        self.empty_wide()

    def refuse(self,action,args,*,no_alloc=True):
        old=self.bynum(29);payload=self.bank_bytes()
        nodes=set(self.allocations)
        notes=list(self.notes);events=list(self.ext_events)
        flags=len(self.list_alloc_flags);temps=self.temp_tries
        assert action(*args)==0
        assert self.bynum(29)==old and self.bank_bytes()==payload
        assert set(self.allocations)==nodes and self.notes==notes
        assert self.ext_events==events and not self.temp_live
        if no_alloc:
            assert self.temp_tries==temps and len(self.list_alloc_flags)==flags


def cases(image,info,layout):
    count=0
    for w,version in product((16,32,64),(39,40)):
        m=Editor(image,info,layout,w,version)
        raw=m.bank_bytes()
        assert raw==m.payload
        # Full local RGB24, including zero/unused slots and attached sprites.
        for im in parse_payload(raw).images:
            pens=range(16) if (w,version)==(16,40) else (0,1,7,15)
            for pen in pens:
                assert m.palette(im.image_id,pen)==palette_rgb(raw,im.image_id,pen)
                count+=1
        for ident,pen in ((0,0),(4097,1),(4096,1),(1,-1),(1,16),(1,0x10000)):
            assert m.palette(ident,pen)==-1
            count+=1
        for args in ((0,w,1,2),(4097,w,1,2),(1,w,1,2),
                     (4096,8,1,2),(4096,w,0,2),(4096,w,257,2),
                     (4096,w,1,3),(4096,w,1,0x10002)):
            m.refuse(m.insert,args);count+=1
        for args in ((0,1),(2,1),(1,4097),(4096,4096),(11,4095)):
            m.refuse(m.delete,args);count+=1
        m.empty_wide()

        # Preserve an unrelated bank, Chip preference, IDs, hotspots and
        # every pixel/palette byte while rebuilding the selected bank.
        other=m.make_bank(30,b'DATA    ',bytes(range(32)))
        m.put16(m.node+12,3)
        m.published(m.delete,(2,4),delete_range(raw,2,4,registry_present=False))
        assert m.bynum(30)==other and m.bank(30)==bytes(range(32))
        assert m.word(m.node+12)==3 and m.list_alloc_flags[-1]==0x10003
        for ident,width,h,d in ((2,w,1,2),(3,16,1,4),(4096,w,256,4)):
            before=m.bank_bytes()
            m.published(m.insert,(ident,width,h,d),
                insert_blank(before,ident,width,h,d,registry_present=False))
            for pen in (0,1,15):
                assert m.palette(ident,pen)==0
            count+=1
        m.published(m.delete,(3,4096),
            delete_range(m.bank_bytes(),3,4096,registry_present=False))
        assert [i.image_id for i in parse_payload(m.payload).images]==[1,2]
        m.published(m.delete,(1,4096),
            delete_range(m.bank_bytes(),1,4096,registry_present=False))
        assert len(m.bank_bytes())==32 and m.palette(1,0)==-1
        m.refuse(m.delete,(1,4096))
        m.published(m.insert,(4096,w,1,4),
            insert_blank(m.bank_bytes(),4096,w,1,4,registry_present=False))
        assert m.palette(4096,15)==0
        count+=4

        # Live registry blocks all edits, even unrelated IDs. Palette
        # reads stay side-effect free and the same Sprite still renders.
        m=Editor(image,info,layout,w,version)
        raw=m.bank_bytes()
        assert m.sprite5(n=17,image=1,layer=1,x=50,y=60)==1
        peer=m.peer(2);events=list(m.ext_events)
        temp=m.temp_tries
        notes=list(m.notes)
        assert m.insert(4096,w,1,2)==0 and m.delete(7,8)==0
        assert m.palette(1,1)==palette_rgb(raw,1,1)
        assert m.bank_bytes()==raw and m.peer(2)==peer
        assert m.ext_events==events and m.temp_tries==temp and m.notes==notes
        assert m.coords(17)==(50,60,1,1)
        assert m.off(17)==1
        m.empty_wide()
        want=delete_range(raw,7,8,registry_present=False)
        m.published(m.delete,(7,8),want)
        assert m.sprite5(n=17,image=1,layer=1,x=50,y=60)==1
        assert m.coords(17)==(50,60,1,1)
        m.layer_frame(1,17,1,50,60)
        assert m.off(17)==1
        m.empty_wide()
        count+=5

        # Stage allocation and detached AMOS-node allocation failure.
        m=Editor(image,info,layout,w,version)
        m.fail_temp_at=m.temp_tries+1
        m.refuse(m.insert,(4096,w,1,2),no_alloc=False)
        m.fail_temp_at=0
        m.alloc_fail=True
        m.refuse(m.delete,(1,1),no_alloc=False)
        m.alloc_fail=False
        m.empty_wide()
        count+=2

        # Late registry link or changed owner/generation: reject without
        # publishing the detached node or freeing the original bank.
        for hook,where in ((lambda a:a.put32(a.cell,0x1000),'stage'),
                           (lambda a:a.put32(a.cell,0x1000),'node'),
                           (switch_owner,'node'),
                           (bump_generation,'node')):
            m=Editor(image,info,layout,w,version)
            old=m.bynum(29);nodes=set(m.allocations)
            raw=m.bank_bytes();notes=list(m.notes);frees=len(m.freed)
            if where=='stage':
                m.edit_alloc_hook=hook
            else:
                m.mutate_on_publish=hook
            assert m.insert(4096,w,1,2)==0
            assert m.bynum(29)==old and set(m.allocations)==nodes and m.notes==notes
            assert old not in m.freed[frees:] and not m.temp_live
            if hook is bump_generation:
                raw=raw[:24]+pack('>I',int.from_bytes(raw[24:28],'big')+1)+raw[28:]
            assert m.bank_bytes()==raw
            m.put32(CUR_BANKS,HEAD);m.put32(m.cell,0)
            m.empty_wide()
            count+=1

        # Saturated generation does not affect a read; malformed data
        # or missing bank must not be converted to a new bank implicitly.
        m=Editor(image,info,layout,w,version)
        m.put32(m.node+48,0xffffffff)
        m.refuse(m.insert,(4096,w,1,2))
        m.refuse(m.delete,(1,1))
        assert m.palette(1,1)==palette_rgb(m.bank_bytes(),1,1)
        m.put32(m.node+24,0x42414421)
        m.refuse(m.insert,(4096,w,1,2))
        m.refuse(m.delete,(1,1))
        assert m.palette(1,1)==-1
        m.erase()
        m.refuse(m.insert,(4096,w,1,2))
        assert m.palette(1,0)==-1
        m.empty_wide()
        count+=8
    print('S2I_BANK_EDIT_NATIVE_GATE_A_PASS',layout,count,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--suite',choices=('link','runtime','compiled'),required=True)
    a=p.parse_args()
    for key in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[key]=str(a.historical)
    before=protected()
    image,info=build_s2i(a.vasm)
    print('S2I_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    if a.suite=='link':
        second,meta=build_s2i(a.vasm)
        assert image==second and info==meta
    else:
        cases(image,info,a.suite)
    assert protected()==before
    print('S2I_SUITE_PASS',a.suite,info['sha256'],flush=True)


if __name__=='__main__':
    main()
