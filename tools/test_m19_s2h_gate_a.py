#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Native ergonomic AP20 commands and v9 ownership in two modeled layouts."""
import argparse,os,json
from pathlib import Path
from struct import pack,unpack_from
from itertools import product
from compiler_relocation import unpack_ap20,RBSR,GETP
from build_m19_s2h_in_memory import build_s2h,APIS,protected
from test_m19_s2g_priority_gate_a import Layered
from test_m19_s1p1c_amos_bank_commit import CODE
from m19_s1_agsp_bank import set_hotspot

ABSENT=-32769
class Ergonomic(Layered):
    def __init__(self,image,info,layout,width,version=40):
        super().__init__(image,info,layout,width,version)
        _,parts,_=unpack_ap20(image)
        self.ergonomics={}
        for j,(name,sig) in enumerate(APIS):
            i=info['ergonomics_entries'][name]
            g,off=unpack_from('>HH',parts[i],2)
            assert parts[i-1]==GETP and parts[i][:2]==RBSR and g==info['sprite_group']
            if layout=='runtime':
                pc=CODE-sum(map(len,parts[i:g]))
                raw=pack('>Hh',0x6100,CODE-(pc+2))+parts[i][4:]
            else:
                pc=CODE-0x400+(4+j)*0x20
                raw=pack('>HIH',0x4eb9,CODE,off)+b'\x4e\x75'
            self.uc.mem_write(pc,raw)
            self.ergonomics[name]=pc
    def call(self,name,last,*rest):
        d=self.invoke_any(self.ergonomics[name],last,rest)
        return d-(1<<32) if d&0x80000000 else d
    def coords(self,n):
        return tuple(self.call(name,n) for name,_ in APIS[:4])
    def hot(self,i,x,y):
        return self.call('aga sprite hotspot',y,x,i)
    def bank_bytes(self):
        return self.read(self.node+24,len(self.payload))

def cases(image,info,layout):
    count=0
    for width,version in product((16,32,64),(39,40)):
        m=Ergonomic(image,info,layout,width,version)
        for n in (0,1,64,65,-1):
            assert m.coords(n)==(ABSENT,)*4;count+=4
        prior=m.bank_bytes()
        for ident,x,y in ((0,0,0),(4097,0,0),(1,-32769,0),(1,0,32768),(4096,0,0)):
            assert m.hot(ident,x,y)==0 and m.bank_bytes()==prior;count+=1
        for hx,hy in ((-3,4),(-3,4),(32767,-32768),(width//2,8)):
            want=set_hotspot(m.payload,1,hx,hy)
            assert m.hot(1,hx,hy)==1 and m.bank_bytes()==want
            m.payload=want;count+=1
        for k,n in ((1,17),(2,42),(3,64)):
            ident=7 if k==2 else 2*k-1
            assert m.sprite5(n=n,x=50,y=60,image=ident,layer=k)==1
            assert m.coords(n)==(50,60,ident,k)
            m.layer_frame(k,n,ident,50,60);count+=1
        before=m.bank_bytes()
        assert m.hot(1,5,6)==0 and m.bank_bytes()==before;count+=1
        # The legacy four-argument entry commits the same logical anchors.
        assert m.sprite(n=17,x=0,y=0,image=1)==1
        assert m.coords(17)==(0,0,1,1)
        m.layer_frame(1,17,1,0,0);count+=1
        for x,y,i in ((-32769,-500,1),(-1,-1,1),(100,80,2),(320,256,2),(2147483647,2147483647,1),(70,90,1)):
            assert m.sprite5(n=17,x=x,y=y,image=i,layer=1)==1
            before=tuple(m.peer(ch) for ch in (2,4,6))
            events=list(m.ext_events);allocs=(m.ext_allocs,m.temp_tries,m.tofs)
            assert m.coords(17)==(x,y,i,1)
            assert m.coords(42)==(50,60,7,2) and m.coords(64)==(50,60,5,3)
            assert before==tuple(m.peer(ch) for ch in (2,4,6))
            assert events==m.ext_events and allocs==(m.ext_allocs,m.temp_tries,m.tofs)
            m.layer_frame(1,17,i,x,y);count+=1
        assert m.sprite5(n=17,x=-2147483648,y=80,image=1,layer=1)==-128
        assert m.coords(17)==(70,90,1,1)
        assert m.sprite5(n=17,x=80,y=80,image=1,layer=3)==-206
        assert m.coords(17)==(70,90,1,1);count+=2
        # Refuse a getter on a pending receipt without modifying the record.
        rec=m.record(2);m.put32(rec+24,15)
        old=m.peer(2);assert m.coords(17)==(ABSENT,)*4 and m.peer(2)==old
        m.put32(rec+24,31);count+=1
        m.erase()
        assert m.coords(17)==(70,90,1,1)
        assert m.sprite5(n=17,x=-800,y=100,image=1,layer=1)==1
        assert m.coords(17)==(-800,100,1,1);count+=1
        assert m.off(17)==1 and m.coords(17)==(ABSENT,)*4
        assert m.off(42)==1 and m.off(64)==1
        m.empty_wide();count+=3
        # Registry mismatch cannot be borrowed or modified.
        m=Ergonomic(image,info,layout,width,version)
        assert m.sprite5(n=1,image=1,layer=1)==1
        actual=(m.registry_version<<16)|m.registry_bytes
        assert m.get(m.named+52)==actual
        # v9 keeps the exact historical v8 refusal; v10 also rejects v9.
        wrong=0x000902b8 if m.registry_version==10 else 0x000802a0
        assert wrong!=actual
        m.put32(m.named+52,wrong)
        assert m.coords(1)==(ABSENT,)*4
        m.put32(m.named+52,actual)
        m.close()
        m.empty_wide();count+=2
        m=Ergonomic(image,info,layout,width,version)
        assert m.sprite5(n=64,image=7,layer=3)==1
        assert m.bankfree(29)==1 and m.coords(64)==(ABSENT,)*4
        m.empty_wide();count+=1
        # Generation exhaustion refuses changed values, accepts a no-op.
        m=Ergonomic(image,info,layout,width,version)
        m.put32(m.node+48,0xffffffff)
        from m19_s1_agsp_bank import parse_payload
        raw=m.bank_bytes();im=parse_payload(raw).image(1)
        assert m.hot(1,im.hotspot_x,im.hotspot_y)==1 and m.bank_bytes()==raw
        assert m.hot(1,im.hotspot_x+1,im.hotspot_y)==0 and m.bank_bytes()==raw
        m.empty_wide();count+=2
    print('S2H_NATIVE_GATE_A_PASS',layout,count,flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--layout',choices=('runtime','compiled'),required=True)
    a=p.parse_args()
    for key in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[key]=str(a.historical)
    before=protected()
    image,info=build_s2h(a.vasm)
    print('S2H_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    cases(image,info,a.layout)
    assert protected()==before
if __name__=='__main__':main()
