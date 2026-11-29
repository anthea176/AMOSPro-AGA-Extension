#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2a integration on the exact alpha.8 native ancestor + Sprite Col."""
import argparse,json,os
from itertools import product
from pathlib import Path
from struct import pack,unpack_from
from compiler_relocation import GETP,RBSR,unpack_ap20
from build_m19_s2k_sprite_in_memory import build_sprite_collision,protected
from test_m19_s2j_public_gate_a import Geometry
from test_m19_s1p1c_amos_bank_commit import CODE
from m19_s1_agsp_bank import parse_payload
from m19_s2k_collision import Image,view,collision,SCREEN,EMPTY
from m19_s2j_geometry import limit,effective


class Col(Geometry):
    def __init__(self,image,info,layout,w,version):
        super().__init__(image,info,layout,w,version)
        _,parts,_=unpack_ap20(image)
        i=info['sprite_collision_entry']
        g,off=unpack_from('>HH',parts[i],2)
        assert parts[i-1]==GETP and parts[i][:2]==RBSR
        assert g==info['sprite_group'] and off==info['sprite_collision_at']
        if layout=='runtime':
            pc=CODE-sum(map(len,parts[i:g]))
            raw=pack('>Hh',0x6100,CODE-(pc+2))+parts[i][4:]
        else:
            pc=CODE-0x400+14*0x20
            raw=pack('>HIH',0x4eb9,CODE,off)+b'\x4e\x75'
        self.uc.mem_write(pc,raw)
        self.col_entry=pc

    def col(self,a,b,mode):
        rc=self.invoke_any(self.col_entry,mode,(b,a))
        return rc-(1<<32) if rc&0x80000000 else rc

    def witness(self):
        root=self.read(self.named+56,self.registry_bytes-56) if self.named else b''
        blocks=tuple(sorted((p,self.read(p,self.allocations[p]))
                            for p in self.temp_live if p!=self.named))
        return (root,blocks,tuple(self.ext_events),self.ext_allocs,self.temp_tries,
                self.tofs,tuple(sorted(self.ext)),tuple(self.notes),
                tuple(sorted(self.allocations.items())),self.get(self.cell))

    def check(self,a,b,want):
        before=self.witness()
        assert self.col(*a)==want,(a,want)
        assert self.witness()==before
        assert self.col(*b)==want,(b,want)
        assert self.witness()==before

    def check_pair(self,av,bv):
        for mode in (0,1):
            self.check((17,42,mode),(42,17,mode),collision(av,bv,mode))

    def reject(self,*args):
        before=self.witness()
        assert self.col(*args)==-1,args
        assert self.witness()==before


def sprite_view(payload,ident,x,y,mode,clip=SCREEN):
    im=parse_payload(payload).image(ident)
    return view(Image(im.width,im.height,im.depth,im.planes),
                (x,y),(im.hotspot_x,im.hotspot_y),mode,clip)


def cases(image,info,layout):
    count=0
    for w,version in product((16,32,64),(39,40)):
        m=Col(image,info,layout,w,version)
        for args in ((17,42,0),(0,42,1),(17,65,0),(-1,42,0),
                     (17,17,0),(17,42,2),(17,42,-1)):
            m.reject(*args);count+=1
        m.empty_wide()
        payload=m.payload
        assert m.sprite5(n=17,image=1,layer=1,x=80,y=80)==1
        m.reject(17,42,0)
        assert m.sprite5(n=42,image=7,layer=2,x=80,y=80)==1
        av=sprite_view(payload,1,80,80,0)
        bv=sprite_view(payload,7,80,80,0)
        assert collision(av,bv,0)==1
        m.check_pair(av,bv)
        for ma,mb in product(range(4),repeat=2):
            assert m.flip(17,ma)==1 and m.flip(42,mb)==1
            for x,y in ((80,80),(83,82),(80+w,80),(319,255),(-200,80)):
                assert m.sprite5(n=42,image=7,layer=2,x=x,y=y)==1
                av=sprite_view(payload,1,80,80,ma)
                bv=sprite_view(payload,7,x,y,mb)
                m.check_pair(av,bv);count+=4
        assert m.sprite5(n=42,image=7,layer=2,x=80,y=80)==1
        av=sprite_view(payload,1,80,80,3)
        bv=sprite_view(payload,7,80,80,3)
        m.check_pair(av,bv)
        # Desired global/individual bounds cannot retroactively clip.
        assert m.limits(0,75,75,13,9)==1
        assert m.limits(17,78,79,3,2)==1
        m.check_pair(av,bv)
        global_clip=limit(75,75,13,9)
        individual=effective(global_clip,limit(78,79,3,2))
        assert m.flip(17,3)==1
        av=sprite_view(payload,1,80,80,3,individual)
        m.check_pair(av,bv)
        assert m.flip(42,3)==1
        bv=sprite_view(payload,7,80,80,3,global_clip)
        m.check_pair(av,bv)
        # Empty pending limit, then explicitly published empty view.
        assert m.limits(0,500,0,1,1)==1
        m.check_pair(av,bv)
        assert m.flip(17,3)==1
        av=sprite_view(payload,1,80,80,3,EMPTY)
        m.check_pair(av,bv)
        # Must still reject an invalid peer even when first rect empty.
        r=m.record(4)
        for off,wrong in ((24,15),(80,2),(196,4),(176,0x7fff7fff),
                          (200,0x00110000),(204,0x00010000)):
            keep=m.get(r+off);m.put32(r+off,wrong)
            m.reject(17,42,1);m.reject(42,17,0)
            m.put32(r+off,keep);count+=2
        assert m.limits(0,0,0,0,0)==1
        assert m.limits(17,0,0,0,0)==1
        assert m.sprite5(n=17,image=2,layer=1,x=80,y=80)==1
        assert m.flip(42,0)==1
        av=sprite_view(payload,2,80,80,3)
        bv=sprite_view(payload,7,80,80,0)
        m.check_pair(av,bv)
        # Same-frame collision after Erase must use owned original cache.
        m.erase()
        m.check_pair(av,bv)
        assert m.flip(17,1)==1
        av=sprite_view(payload,2,80,80,1)
        m.check_pair(av,bv)
        assert m.off(17)==1
        m.reject(17,42,0)
        assert m.off(42)==1
        m.empty_wide()
        m.close()
        m.reject(17,42,1)
        count+=35
    print('S2K_SPRITE_PUBLIC_MC68020_PASS',layout,count,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--suite',required=True,choices=('runtime','compiled'))
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k]=str(a.historical)
    before=protected()
    image,info=build_sprite_collision(a.vasm)
    print('S2K_SPRITE_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    cases(image,info,a.suite)
    assert protected()==before


if __name__=='__main__':
    main()
