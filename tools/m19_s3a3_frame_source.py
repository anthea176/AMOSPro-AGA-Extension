#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Append private detached frame adapter to the exact qualified lease."""
from struct import pack
from hashlib import sha256
from compiler_relocation import unpack_ap20,RBSR
from m19_s3a3_v14_checkpoint import V14_SHA
import m19_s3a3_lease_source as lease

PARENT_SHA=V14_SHA
LEASE_SHA='0e84684bdfe4cdfd04d8448a654b96537cbbbbf11d8967b8a1937cd6c4fc97a5'
STAGE='I3c-frame'
TITLE=b'I3frtest'
CORE_LABELS=lease.CORE_LABELS+('s3x_frame_entry',)
LIFE_LABELS=lease.LIFE_LABELS+('AGSP_S3A3_FRAME',)
MARKER=bytes.fromhex('a55a53b300094e75')
FRAME='M19_S3A3_EXCLUSIVE_FRAME_MC68020.s'

def prepare(work,source,glue):
    lease.prepare(work,source,glue)
    p=work/glue
    p.write_text(p.read_text(encoding='ascii')+
                 '\ns3x_frame_entry:\n    dc.w $a55a,$53b3,$0009\n    rts\n',encoding='ascii')

normalize=lease.normalize

def life_source(source):
    return lease.life_source(source)+'\n'+(source/FRAME).read_text(encoding='ascii')

def relocate(core,child,labels,life_index,dispatcher_size):
    core,meta=lease.relocate(core,child,labels,life_index,dispatcher_size)
    site=labels['s3x_frame_entry']
    off=labels['AGSP_S3A3_FRAME']
    assert core.count(MARKER)==1 and core[site:site+8]==MARKER
    assert 0<off<len(child)-dispatcher_size and not off&1
    disp=len(core)-site-2
    assert 0<disp<32766 and not disp&1
    core=core.replace(MARKER,RBSR+pack('>HH',life_index,off)+b'\x4e\x75')
    meta.update(frame_site=site,frame_offset=off,frame_pc16=disp,
                lease_pack_integrated=True,frame_private=True,
                frame_logical_records=False,frame_public_hooks=False)
    return core,meta

def compare_linked(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image)
    nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+24 and new[142][:-24]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())
    assert info['frame_site']==len(old[142])+16

def compare_lease(old_image,old_info,image,info):
    assert sha256(old_image).hexdigest()==LEASE_SHA and old_info['sha256']==LEASE_SHA
    ot,old,_=unpack_ap20(old_image)
    nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+8 and new[142][:-8]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())
    assert info['frame_offset']==len(old[143])-34
    print('M19_FRAME_EXACT_LEASE_DELTA_PASS',flush=True)
