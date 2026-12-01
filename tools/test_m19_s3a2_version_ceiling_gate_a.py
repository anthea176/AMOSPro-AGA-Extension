#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Targeted removal of upper graphics.library version gates.

The exact previous alpha.13 must be reproduced before these tests.
Only the Sprite unit and its relocation stubs may change.
Later major versions are OS vector models, not real ROM qualification.
"""
import argparse,base64,json,os,gc
from pathlib import Path
from hashlib import sha256
from itertools import product
from build_m19_s3a2_in_memory import build_s3a2,protected,CORE,LIFE
from compiler_relocation import unpack_ap20,RBSR
from m19_s2k_gate_identity import protected_identity
from test_m19_s2g_playfield_gate_a import Playfield
from test_m19_s3a2_public_pointer_gate_a import exercise

PARENT_SHA='776f8419df53e3648f0a69eee0e97ea1c2c176c8d8fffe078a220aa4e586671a'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--active-alpha10',required=True,type=Path)
    p.add_argument('--active-alpha13',required=True,type=Path)
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k]=str(a.historical)
    before=protected();witnesses=protected_identity()
    parent=a.active_alpha13.read_bytes()
    assert len(parent)==180580 and sha256(parent).hexdigest()==PARENT_SHA
    image,info=build_s3a2(a.vasm,a.active_alpha10)
    assert (image,info)==build_s3a2(a.vasm,a.active_alpha10)
    oldtok,oldparts,oldtitle=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(image)
    assert tok==oldtok and title==oldtitle.replace(b'alpha.13',b'alpha.14') and len(parts)==len(oldparts)==249
    scope={info['sprite_group']}
    changed={i for i,(old,new) in enumerate(zip(oldparts,parts)) if old!=new}
    assert scope.issubset(changed)
    assert all(i in scope or oldparts[i].startswith(RBSR) for i in changed),changed
    assert parts[CORE]==oldparts[CORE] and parts[info['bob_group']]==oldparts[info['bob_group']]
    print('S3A2_VERSION_CEILING_REMOVAL_SOURCE_LINK_PASS',json.dumps(info,sort_keys=True),flush=True)
    for version,layout in product((39,40,47),('runtime','compiled')):
        m=Playfield(image,info,layout,version)
        for mode in (0,1,2,3):
            assert m.pf(mode)==1,(version,layout,mode)
            assert m.threshold==mode+1
        del m;gc.collect()
        print('S3A2_PLAYFIELD_VERSION_CPU_PASS',version,layout,flush=True)
    for placement,width in product(('runtime','direct','relay'),(16,32,64)):
        exercise(image,info,placement,width,47)
    for version in (39,40):
        exercise(image,info,'runtime',16,version)
    from test_m19_s1p2i_gate_a import CI
    for width,residual in product((16,32,64),(CI+164,0,0xdead0000)):
        exercise(image,info,'runtime',width,40,progressive_shf=residual)
    # End-to-end regressions with a nonempty tail, including lifecycle,
    # palette, both Copper fields and all three placements.
    for placement,width in product(('runtime','direct','relay'),(16,32,64)):
        exercise(image,info,placement,width,40,progressive_shf=CI+164,chain_len=1)
    exercise(image,info,'runtime',16,40,chain_len=16)
    assert protected()==before and protected_identity()==witnesses
    print('S3A2_VERSION_CEILING_CORRECTION_TARGETED_PASS',info['sha256'],flush=True)
    # Read-only delivery receipt, exact bytes of the double rebuild.
    # Never activate these bytes unless the full matrix passes too.
    print('ALPHA14_DELIVERY_ID',json.dumps({k:info[k] for k in ('bytes','sha256','git_blob')},sort_keys=True),flush=True)
    for offset in range(0,len(image),1536):
        print('ALPHA14_PAYLOAD',offset//1536,base64.b64encode(image[offset:offset+1536]).decode('ascii'),flush=True)
    print('ALPHA14_TARGETED_RECEIPT_PASS_NOT_ACTIVATION',flush=True)


if __name__=='__main__':main()
