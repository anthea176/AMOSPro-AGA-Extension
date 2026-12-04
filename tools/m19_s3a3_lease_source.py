#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Append private P11/P12 lease service to the qualified owner stage."""
from struct import pack
from compiler_relocation import unpack_ap20,RBSR
from m19_s3a3_v14_checkpoint import V14_SHA
import m19_s3a3_owner_source as owner

PARENT_SHA=V14_SHA
OWNER_SHA='6e6870d886b75654c16fce2f796497b4622057526613a7e55db842ee47c9714b'
STAGE='I3c-lease'
TITLE=b'I3letest'
CORE_LABELS=owner.CORE_LABELS+('s3x_lease_entry',)
LIFE_LABELS=owner.LIFE_LABELS+('AGSP_S3A3_LEASE',)
MARKER=bytes.fromhex('a55a53b300084e75')
LEASE='M19_S3A3_EXCLUSIVE_LEASE_MC68020.s'

def prepare(work,source,glue):
    owner.prepare(work,source,glue)
    p=work/glue
    p.write_text(p.read_text(encoding='ascii')+
                 '\ns3x_lease_entry:\n    dc.w $a55a,$53b3,$0008\n    rts\n',encoding='ascii')

normalize=owner.normalize

def life_source(source):
    return owner.life_source(source)+'\n'+(source/LEASE).read_text(encoding='ascii')

def relocate(core,child,labels,life_index,dispatcher_size):
    core,meta=owner.relocate(core,child,labels,life_index,dispatcher_size)
    site=labels['s3x_lease_entry']
    off=labels['AGSP_S3A3_LEASE']
    assert core.count(MARKER)==1 and core[site:site+8]==MARKER
    assert 0<off<len(child)-dispatcher_size and not off&1
    disp=len(core)-site-2
    assert 0<disp<32766 and not disp&1
    core=core.replace(MARKER,RBSR+pack('>HH',life_index,off)+b'\x4e\x75')
    meta.update(lease_site=site,lease_offset=off,lease_pc16=disp,
                owner_lease_integrated=True,lease_private=True,
                lease_pack_integrated=False,lease_public_hooks=False)
    return core,meta

def compare_linked(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image)
    nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+16 and new[142][:-16]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())
    assert info['lease_site']==len(old[142])+8

def compare_owner(old_image,old_info,image,info):
    from hashlib import sha256
    assert sha256(old_image).hexdigest()==OWNER_SHA and old_info['sha256']==OWNER_SHA
    ot,old,_=unpack_ap20(old_image)
    nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+8 and new[142][:-8]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())
    assert info['lease_offset']==len(old[143])-34
    print('M19_LEASE_EXACT_OWNER_DELTA_PASS',flush=True)
