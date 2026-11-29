#!/usr/bin/env python3
"""Static native-campaign preflight and independent expected-value oracle."""
import re
from pathlib import Path
from amos_preflight import analyze_source
from test_current_ram_log import verify
from m19_s1_agsp_bank import parse_abk
from m19_s2k_collision import Image,view,collision
from m19_s2k_gate_identity import protected_identity,identity

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'tests/proto/sprite_s2k_collision'
COUNTS=(64,28,19,6816,23)

def check():
    path=DIR/'SPRITE_PUBLIC.asc'
    assert not analyze_source(path,strict_target=True)
    source=path.read_bytes().decode('ascii')
    verify(source)
    assert 'SOURCE_TAG M19_S2K_COLLISIONS_V1' in source
    assert all('RAM:M19_S2K_'+m+'.TXT' in source for m in ('INTERPRETED','RUNTIME','COMPILED'))
    _,_,bank=parse_abk((ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes())
    protected_identity()
    def sprite(i,x,y,mode):
        s=bank.image(i)
        return view(Image(s.width,s.height,s.depth,s.planes),(x,y),(s.hotspot_x,s.hotspot_y),mode)
    mask=bytes.fromhex('e000'*3+'0000'*13)
    # Independently reconstruct the two images captured by the ASC.
    masked=Image(16,16,1,mask)
    opaque=Image(16,16,0,b'')
    for tag,rows in (('SS',10),('SB',10)):
        matches=re.findall(r"(?m)^' "+tag+r" ([0-9,\-]+)\n_STAGE=(\d+) : (.*)$",source)
        assert len(matches)==rows
        got=[]
        for data,stage,assign in matches:
            values=list(map(int,data.split(',')))
            if tag=='SS':
                ma,mb,x,y,r,p=values
                fields=('_SA','_SB','_SX','_SY','_EXR','_EXP')
                bv=sprite(23,x,y,mb)
            else:
                ma,mb,x,y,im,r,p=values
                fields=('_SA','_BM','_BX','_BY','_BI','_EXR','_EXP')
                bv=view(masked if im==1 else opaque,(x,y),(0,0),mb)
            assert assign==' : '.join(k+'='+str(v) for k,v in zip(fields,values))
            av=sprite(17,96,80,ma)
            assert (r,p)==tuple(collision(av,bv,m) for m in (0,1))
            got.append((r,p))
        assert all(c in got for c in ((0,0),(1,0),(1,1)))
    for token in ('Aga Sprite Col(17,42,0)','Aga Sprite Col(42,17,1)',
                  'Aga Sprite Bob Col(17,17,1)','Aga Limit Sprite(17,500,0,1,1)',
                  'Aga Limit Bob(17,500,0,1,1)','Erase 29',
                  'Make AGA Bob Mask 1,0','Get AGA Bob 2,48,16,63,31',
                  '_SS_OK=64','_SB_OK=28','_REFUSE_OK=19','_BYTE_OK=6816','_VIS_OK=23'):
        assert token in source,token
    print('S2K_STATIC_NATIVE_CAMPAIGN_PASS',identity(path.read_bytes()),COUNTS,flush=True)
    return path.read_bytes()

if __name__=='__main__':check()
