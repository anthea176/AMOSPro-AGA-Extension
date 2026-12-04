#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One private gateway, exact upper receipt/cache source and frame parent."""
from struct import pack
from hashlib import sha1,sha256
import re
from compiler_relocation import unpack_ap20,RBSR
from m19_s3a3_v14_checkpoint import V14_SHA
import m19_s3a3_frame_source as frame
from m19_s2f_clip_source import once

PARENT_SHA=V14_SHA
FRAME_SHA='172df4de50480c351d4ea6a9f5a001ec8280f0a5b7a95a68b33f1e416cfa245e'
STAGE='I3c-checked'
TITLE=b'I3cktest'
CORE_LABELS=frame.CORE_LABELS+('s3x_checked_entry',)
LIFE_LABELS=frame.LIFE_LABELS+('AGSP_S3A3_CHECKED',)
MARKER=bytes.fromhex('a55a53b3000a4e75')
CHECKED='M19_S3A3_EXCLUSIVE_CHECKED_MC68020.s'
CACHE='M19_S2F_RECEIPT_MC68020.s'
CACHE_BLOB='e17b0ddda4df8bf2678ea45b486bcde7df70dd4a'

def prepare(work,source,glue):
    frame.prepare(work,source,glue)
    p=work/glue
    p.write_text(p.read_text(encoding='ascii')+
                 '\ns3x_checked_entry:\n    dc.w $a55a,$53b3,$000a\n    rts\n',encoding='ascii')

normalize=frame.normalize

def cache_source(source):
    raw=(source.parent/'m19_s2'/CACHE).read_bytes()
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==CACHE_BLOB
    s=raw.decode('ascii')
    s=s[s.index('s2f_reg_validate:\n'):s.index('; A0 receipt or private stack')]
    s=s.replace('s2f_reg_','s3x_up_reg_')
    s=once(s,'bsr.w s2d_c_span','bsr.l s2d_c_span')
    s=once(s,'lea s2d_reg_ptrs(pc),a1','lea s3x_up_offsets(pc),a1')
    fields={'CACHE':172,'IMAGE':104,'HOT':168,'STAGECACHE':180,
            'STAGEKEY':184,'STAGE':112,'GEN':108,'COLORS':116}
    s=re.sub(r'\bW_R_(\w+)\b',lambda m:str(fields[m.group(1)]),s)
    assert 'W_R_' not in s and 's2f_reg_free' not in s
    return s

def life_source(source):
    return frame.life_source(source)+'\n'+(source/CHECKED).read_text(encoding='ascii')+'\n'+cache_source(source)

def relocate(core,child,labels,life_index,dispatcher_size):
    core,meta=frame.relocate(core,child,labels,life_index,dispatcher_size)
    site=labels['s3x_checked_entry'];off=labels['AGSP_S3A3_CHECKED']
    assert core.count(MARKER)==1 and core[site:site+8]==MARKER
    assert 0<off<len(child)-dispatcher_size and not off&1
    disp=len(core)-site-2
    assert 0<disp<32766 and not disp&1
    core=core.replace(MARKER,RBSR+pack('>HH',life_index,off)+b'\x4e\x75')
    meta.update(checked_site=site,checked_offset=off,checked_pc16=disp,
                checked_upper_receipts=True,checked_private=True,
                checked_live_palette=False,checked_logical_low=False)
    return core,meta

def compare_linked(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image);nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+32 and new[142][:-32]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())
    assert info['checked_site']==len(old[142])+24

def compare_frame(old_image,old_info,image,info):
    assert sha256(old_image).hexdigest()==FRAME_SHA and old_info['sha256']==FRAME_SHA
    ot,old,_=unpack_ap20(old_image);nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+8 and new[142][:-8]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())
    assert info['checked_offset']==len(old[143])-34
    print('M19_CHECKED_EXACT_FRAME_DELTA_PASS',flush=True)
