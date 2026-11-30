#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-built split AP20 CPU/OS placement models, not real AMOS.
Inherited wide Sprite lifecycle regression, plus Close/End when the
Sprite island is unavailable. Actual relocated native retirement code.
"""
import argparse,json,os
from pathlib import Path
from itertools import product
from struct import pack
from unittest.mock import patch
from build_m19_s3a1_close_split_in_memory import build_split,CORE,LIFE,protected
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import unpack_ap20,RBSR
from m19_s2k_gate_identity import protected_identity
from test_m19_s1p2i_gate_a import GROUP,STATE
from test_m19_s1p1c_amos_bank_commit import CODE
import test_m19_s2d_public_display_gate_a as display
from test_m19_s2f_public_gate_a import ClipBase

FAR=0x42000000

class Split(ClipBase):
    placement='runtime'
    total_calls=0
    def __init__(self,image,info,layout,width,version=40,db=False):
        super().__init__(image,info,layout,width,version,db)
        _,parts,_=unpack_ap20(image)
        assert info['lifecycle_group']==LIFE and len(parts[CORE])==self.unit142
        core=parts[CORE]
        # Preserve the live State and all data initialized by the parent.
        assert self.get(STATE)==display.SCREEN
        expected_core=bytearray(self.read(GROUP,len(core)))
        child=parts[LIFE]
        self.life_start=GROUP+len(core) if self.placement!='relay' else FAR
        self.relay_start=0
        if self.placement=='relay':
            assert layout=='compiled'
            self.uc.mem_map(FAR,0x10000)
            self.relay_start=GROUP+len(core)
            self.uc.mem_write(self.relay_start,pack('>HI',0x4ef9,FAR))
        self.life_end=self.life_start+len(child)
        self.life_visits=[]
        self.life_entries={self.life_start+len(DISPATCH_V2)+i:i
                           for i in info['lifecycle_offsets']}
        self.uc.mem_write(self.life_start,child)
        for site,offset in zip(info['lifecycle_sites'],info['lifecycle_offsets']):
            assert core[site:site+8]==RBSR+pack('>HH',LIFE,offset)+b'\x4e\x75'
            target=self.relay_start or self.life_start
            if self.relay_start:
                assert abs(self.life_start-(GROUP+site+2))>32767
            disp=target-(GROUP+site+2)
            assert -32760<disp<32760 and not disp&1
            if self.placement=='runtime':
                assert disp==info['lifecycle_pc16'][offset//4]
            assert self.read(GROUP+site,8)==core[site:site+8]
            relocated=pack('>Hh',0x6100,disp)
            self.uc.mem_write(GROUP+site,relocated)
            expected_core[site:site+4]=relocated
        assert self.read(GROUP,len(core))==bytes(expected_core)
        assert self.get(STATE)==display.SCREEN
        self.uc.ctl_remove_cache(GROUP,GROUP+len(core))
        self.life_bytes=child

    def on_code(self,uc,address,size,user):
        if hasattr(self,'life_start'):
            if self.life_start<=address<self.life_end:
                if address in self.life_entries:
                    self.life_visits.append(self.life_entries[address])
                    Split.total_calls+=1
                return  # execute native instruction, not a mock call
            if self.relay_start and self.relay_start<=address<self.relay_start+6:
                return
        return super().on_code(uc,address,size,user)

    def close(self,end=False):
        result=super().close(end)
        assert self.read(self.life_start,len(self.life_bytes))==self.life_bytes
        return result

def independent_close(image,info,layout):
    n=0
    for end,width,version,populated in product((False,True),(16,32,64),(39,40),(False,True)):
        m=Split(image,info,layout,width,version)
        if populated:
            assert m.sprite(n=17,image=1,x=40,y=60)==1
            assert m.sprite(n=18,image=3,x=80,y=80)==1
            assert m.sprite(n=19,image=7,x=100,y=100)==1
            assert m.get(m.root())==3
        # Core entry model; not a claim that the real Compiler loads
        # the child on demand. Make the Sprite code illegal to execute.
        m.uc.mem_write(CODE,b'\x4a\xfc'*(len(m.code)//2))
        m.uc.ctl_remove_cache(CODE,CODE+len(m.code))
        m.life_visits.clear()
        m.close(end)
        assert m.get(STATE)==0
        m.empty_wide()
        assert m.life_visits==([0,4]*3 if populated else []),m.life_visits
        m.close(end)
        m.empty_wide()
        assert m.life_visits==([0,4]*3 if populated else [])
        n+=1
    print('S3A1_INDEPENDENT_CLOSE_END_CPU_PASS',layout,Split.placement,n,flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',type=Path,required=True)
    p.add_argument('--historical',type=Path,required=True)
    p.add_argument('--suite',choices=('link','runtime','direct','relay'),required=True)
    a=p.parse_args()
    for key in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[key]=str(a.historical)
    before=protected()
    witnesses=protected_identity()
    image,info=build_split(a.vasm)
    print('S3A1_CLOSE_SPLIT_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    if a.suite=='link':
        again,other=build_split(a.vasm)
        assert image==again and info==other
    else:
        layout='runtime' if a.suite=='runtime' else 'compiled'
        Split.placement=a.suite
        with patch.object(display,'WidePublic',Split):
            display.cases(image,info,layout,clipping=True)
        independent_close(image,info,layout)
        assert Split.total_calls>0
        print('S3A1_NATIVE_LIFECYCLE_CALLS',a.suite,Split.total_calls,flush=True)
    assert protected()==before and protected_identity()==witnesses
    print('S3A1_CLOSE_SPLIT_TARGETED_PASS',a.suite,info['sha256'],flush=True)

if __name__=='__main__':main()
