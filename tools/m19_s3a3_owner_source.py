#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One additional private AP20 entry for the owned pair transaction.

Reuse the exact v14 source observer and the qualified bank allocator.
Do not modify public commands or the active Lib before integration gates.
"""
from hashlib import sha1
from struct import pack
from compiler_relocation import unpack_ap20,RBSR
from m19_s3a3_v14_checkpoint import V14_SHA
import m19_s3a3_slot0_source as v14

PARENT_SHA=V14_SHA
STAGE='I3c-owner'
TITLE=b'I3owtest'
CORE_LABELS=v14.CORE_LABELS+('s3x_owner_entry',)
LIFE_LABELS=v14.LIFE_LABELS+('AGSP_S3A3_DETACHED_BANKS','AGSP_S3A3_OWNER')
MARKER=bytes.fromhex('a55a53b300074e75')
BANKS='M19_S3A3_DETACHED_BANKS_MC68020.s'
OWNER='M19_S3A3_EXCLUSIVE_OWNER_MC68020.s'


def prepare(work,source,glue):
    v14.prepare(work,source,glue)
    p=work/glue
    p.write_text(p.read_text(encoding='ascii')+
                 '\ns3x_owner_entry:\n    dc.w $a55a,$53b3,$0007\n    rts\n',encoding='ascii')


normalize=v14.normalize


def life_source(source):
    raw=(source/BANKS).read_bytes()
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='ee732527409b1e926a610503d8344163ce278c19'
    return v14.life_source(source)+'\n'+raw.decode('ascii')+'\n'+(source/OWNER).read_text(encoding='ascii')


def relocate(core,child,labels,life_index,dispatcher_size):
    core,meta=v14.relocate(core,child,labels,life_index,dispatcher_size)
    site=labels['s3x_owner_entry']
    off=labels['AGSP_S3A3_OWNER']
    assert core.count(MARKER)==1 and core[site:site+8]==MARKER
    assert 0<off<len(child)-dispatcher_size and not off&1
    disp=len(core)-site-2
    assert 0<disp<32766 and not disp&1
    core=core.replace(MARKER,RBSR+pack('>HH',life_index,off)+b'\x4e\x75')
    meta.update(owner_site=site,owner_offset=off,owner_pc16=disp,
                owner_transaction_private=True,owner_public_hooks=False,
                owner_lease_integrated=False)
    return core,meta


def compare_linked(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image)
    nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+8 and new[142][:-8]==old[142]
    assert new[143][:len(old[143])]==old[143]
    labels=info['session_labels']
    assert all(labels[k]==v for k,v in old_info['session_labels'].items())
    assert labels['AGSP_S3A3_DETACHED_BANKS']==len(old[143])-34
    assert labels['s3x_owner_entry']==len(old[142])
    print('M19_OWNER_EXACT_LINK_DELTA_PASS',flush=True)
