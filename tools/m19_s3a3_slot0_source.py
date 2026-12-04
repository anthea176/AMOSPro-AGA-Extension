#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3c.2a: extend the one named allocation and link its actual 8-slot planner.

v14 preserves every old record/global/receipt offset. Logical slot7
(physical 0) occupies +1848..2075, after the v13 receipt tail.
Old clients reject v13/v14 schema mismatch before extended-span reads.
Legacy OS scan/drain still refuses ANY nonzero exclusive tail or slot0.
The new private read-only planner requires an already authenticated
borrow. D6/D7 remain caller proofs; it does NOT acquire, publish, or
retire a Copper sprite. A low exclusive record is discriminated by a
CPR0 tag at +32 (required zero by the old OS receipt validator).
"""
from hashlib import sha1
from struct import pack,unpack_from
from compiler_relocation import RBSR,unpack_ap20
from m19_s2f_clip_source import once
import m19_s3a3_registry_source as v13
import m19_s3a3_backend_source as backend

PRIOR=backend
PARENT_SHA='9b919c90228fc86bbc182c1266100c480af7d75632d8fce2229ec362e81d928c'
STAGE='I3c.2a'
TITLE=b'I3c2test'
VERSION,NAMED_BYTES=14,2132
TAG=(VERSION<<16)|NAMED_BYTES
ROOT_BYTES=NAMED_BYTES-56
SLOT0,REC_BYTES=1848,228
TAIL_BYTES=420
assert SLOT0+REC_BYTES==ROOT_BYTES and 1712+TAIL_BYTES==NAMED_BYTES
TYPE_COPPER=0x43505230
GUARD='M19_S3A3_EXCLUSIVE_SLOT0_GUARD_MC68020.s'
PLAN='M19_S3A3_CHANNEL_PLAN_MC68020.s'
CORE_LABELS=backend.CORE_LABELS+('s3x_slot0_check','s3x_plan_entry')
LIFE_LABELS=backend.LIFE_LABELS+('s3x_slot0_empty','s3x_plan_start')
MARKERS=(bytes.fromhex('a55a53b300054e75'),bytes.fromhex('a55a53b300064e75'))

def transform(name,source):
    s=v13.transform(name,source)
    if name==v13.ROOT:
        changes=(
            ('v13 private named transaction; v12 and older must be refused',
             'v14 private named transaction; v13 and older must be refused'),
            ('1904-byte allocation','2132-byte allocation'),
            ('move.l #1904,d0','move.l #2132,d0'),
            ('move.l #$000d0770,52(a3)','move.l #$000e0854,52(a3)'),
            ('cmpi.l #$000d0770,52(a4)','cmpi.l #$000e0854,52(a4)'),
            ('addi.l #1903,d0','addi.l #2131,d0'),
            ('move.w #448,d0 ; 449 longs: seven records, globals and I3a tail',
             'move.w #505,d0 ; 506 longs: seven records, globals, receipts, slot0'),
        )
    else:
        assert name==v13.REG
        changes=(
            ('named v13 registry, seven inline (I3a zero tail guard)',
             'named v14 registry, seven legacy inline; slot0 behind zero tail guard'),
            ('    addi.l #1848,d0','    addi.l #2076,d0'),
        )
    for a,b in changes:s=once(s,a,b)
    return s


def tail_source(s):
    s=once(s,'S3X_ANCHOR_BYTES equ 1904','S3X_ANCHOR_BYTES equ 2132')
    s=once(s,'S3X_TAIL_BYTES equ 192','S3X_TAIL_BYTES equ 420')
    s=once(s,'S3X_RESERVED equ S3X_READY+4\n',
           'S3X_RESERVED equ S3X_READY+4\n'
           'S3X_SLOT0 equ 1848\nS3X_SLOT0_BYTES equ 228\n'
           'S3X_ROOT_BYTES equ 2076\nS3X_CLASSIC_END equ 1648\n'
           'S3X_COPPER_RECORD equ $43505230\n')
    return s


def check_source(source,tail):
    s=v13.check_source(source,tail)
    for a,b in (
        ('cmpi.l #$000d0770,52(a0)','cmpi.l #$000e0854,52(a0)'),
        ('move.l #1903,d0','move.l #2131,d0'),
        ('move.l #1904,d1','move.l #2132,d1'),
    ):s=once(s,a,b)
    return tail_source(s)


def plan_source(raw):
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='1750f5759009bf1fc472ebc96df1aa07c715acde'
    s=raw.decode('ascii')
    s=once(s,'S3A_REC_END equ 1876','S3A_REC_END equ S3X_ROOT_BYTES')
    s=once(s,'; A0 borrowed, caller-validated planning view, count.L +0, 8*228 records +52.\n'
             '; Slots 2,3,4,5,6,7,1,0. This is NOT a persistent registry layout.',
             '; A0 exact borrowed v14 named root; seven legacy records +52, slot0 +1848.\n'
             '; Direct read-only planning, no independent persistent or shadow registry.')
    s=once(s,'    addi.l #S3A_REC_END-1,d0\n    bcs.w s3a_bad\n',
             '    cmpi.l #56,d0\n    bcs.w s3a_bad\n'
             '    addi.l #S3A_REC_END-1,d0\n    bcs.w s3a_bad\n'
             '    cmpi.l #$41475350,-8(a0)\n    bne.w s3a_bad\n'
             '    cmpi.l #$000e0854,-4(a0)\n    bne.w s3a_bad\n'
             '    move.l 16(a0),d0\n    beq.w s3a_bad\n'
             '    cmp.l -16(a0),d0\n    bne.w s3a_bad\n'
             '    cmpi.w #1,-42(a0)\n    bne.w s3a_bad\n')
    s=once(s,'    lea S3A_REC_BASE(a0),a3\ns3a_scan:',
             '    lea S3A_REC_BASE(a0),a3\n    lea S3X_CLASSIC_END(a0),a5\ns3a_scan:')
    s=once(s,'    cmpi.l #31,S3A_R_STATE(a3)\n    bne.w s3a_bad\n',
             '    cmpi.l #31,S3A_R_STATE(a3)\n    bne.w s3a_bad\n'
             '    move.l 32(a3),d1\n'
             '    tst.l S3A_MODE(a2)\n    beq.s s3a_os_record\n'
             '    cmpi.l #2,d5\n    bcc.s s3a_os_record\n'
             '    cmpi.l #S3X_COPPER_RECORD,d1\n    bne.w s3a_bad\n'
             '    bra.s s3a_record_type_ok\n'
             's3a_os_record:\n    tst.l d1\n    bne.w s3a_bad\n'
             's3a_record_type_ok:\n')
    s=once(s,'    lea S3A_REC_BYTES(a4),a4\n    bra.w s3a_peer\n',
             '    lea S3A_REC_BYTES(a4),a4\n'
             '    cmpa.l a5,a4\n    bne.w s3a_peer\n'
             '    lea S3X_SLOT0(a0),a4\n    bra.w s3a_peer\n')
    s=once(s,'s3a_scan_zero:\n    moveq #0,d5\n',
             's3a_scan_zero:\n    lea S3X_SLOT0(a0),a3\n    moveq #0,d5\n')
    return s


def prepare(work,source,glue):
    backend.prepare(work,source,glue)
    p=work/glue
    s=once(p.read_text(encoding='ascii'),
           '    tst.l S3X_GFX+4(a4)\n    bne.w s3x_no\n',
           '    bsr.w s3x_slot0_check\n    beq.w s3x_no\n')
    s+='\ns3x_slot0_check:\n    dc.w $a55a,$53b3,$0005\n    rts\n'
    s+='s3x_plan_entry:\n    dc.w $a55a,$53b3,$0006\n    rts\n'
    p.write_text(s,encoding='ascii')


normalize=backend.normalize


def life_source(source):
    s=tail_source(backend.life_source(source))
    return (s+'\n'+(source/GUARD).read_text(encoding='ascii')+
            '\ns3x_plan_start:\n'+plan_source((source/PLAN).read_bytes()))


def relocate(core,child,labels,life_index,dispatcher_size):
    old_end=dispatcher_size+labels['s3x_backend_end']
    core,meta=backend.relocate(core,child[:old_end],labels,life_index,dispatcher_size)
    sites=[labels[k] for k in ('s3x_slot0_check','s3x_plan_entry')]
    offsets=[labels[k] for k in ('s3x_slot0_empty','s3x_plan_start')]
    assert old_end<=dispatcher_size+offsets[0]<dispatcher_size+offsets[1]<len(child)
    for marker,site,off in zip(MARKERS,sites,offsets):
        assert core.count(marker)==1 and core[site:site+8]==marker
        assert off%2==0 and 0<=off<=65535
        core=core.replace(marker,RBSR+pack('>HH',life_index,off)+b'\x4e\x75')
    disp=[len(core)-s-2 for s in sites]
    assert all(0<d<32766 and not d&1 for d in disp)
    assert child[dispatcher_size+offsets[1]:dispatcher_size+offsets[1]+2]==b'\x60\x00'
    meta.update(registry_version=VERSION,registry_bytes=NAMED_BYTES,
                record_slots=8,slot0_offset=SLOT0,slot0_bytes=REC_BYTES,
                slot0_type=TYPE_COPPER,slot0_sites=sites,slot0_offsets=offsets,
                slot0_pc16=disp,planner_private=True,planner_read_only=True)
    return core,meta


# Audit ONLY: paired, equal-size exact instruction encodings from the
# authored source changes. The assembled candidate is never patched by
# these checks. All other bytes of the earlier image must remain exact.
SCHEMA_OPS=(
    ('203c00000770','203c00000854'),   # AllocVec size
    ('277c000d07700034','277c000e08540034'),
    ('0cac000d07700034','0cac000e08540034'),
    ('06800000076f','068000000853'),   # full anchor endpoint
    ('303c01c0','303c01f9'),           # Leave empty LONG count
    ('068000000738','06800000081c'),   # scan root extent
    ('0ca8000d07700034','0ca8000e08540034'),
    ('203c0000076f','203c00000853'),
    ('223c00000770','223c00000854'),
    ('722f','7268'),                  # full exclusive guard tail
)


def normalize_ops(old,new,ops,label):
    assert len(old)==len(new)
    for a,b in ops:
        a,b=bytes.fromhex(a),bytes.fromhex(b)
        matches=[i for i in range(0,len(old)-len(a)+1,2)
                 if old[i:i+len(a)]==a and new[i:i+len(b)]==b]
        assert len(matches)==1,(label,a.hex(),b.hex(),matches)
        i=matches[0]
        new[i:i+len(a)]=a
    if old!=new:
        delta=[(hex(i),hex(a),hex(b)) for i,(a,b) in enumerate(zip(old,new)) if a!=b]
        raise AssertionError((label,'unexplained delta',len(delta),delta[:32]))


def compare_schema(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image)
    nt,new,_=unpack_ap20(image)
    sg=old_info['sprite_group']
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==sorted((142,143,sg))
    old_core,old_life=old[142],old[143]
    core,life=new[142],new[143]
    assert len(core)==len(old_core)+16 and len(new[sg])==len(old[sg])
    labels=info['session_labels']
    for k,v in old_info['session_labels'].items():
        assert labels[k]==v,(k,v,labels[k])
    assert labels['s3x_slot0_check']==len(old_core)
    assert labels['s3x_plan_entry']==len(old_core)+8
    norm=bytearray(core[:len(old_core)])
    # Same-length BSR.W/BEQ.W replaces TST.L/BNE.W in s3x_empty.
    pattern=bytes.fromhex('4aac07346600')
    sites=[i for i in range(labels['s3x_select'],len(old_core)-8,2)
           if old_core[i:i+6]==pattern]
    assert len(sites)==1,sites
    at=sites[0]
    assert core[at:at+2]==b'\x61\x00' and core[at+4:at+6]==b'\x67\x00'
    assert at+2+unpack_from('>h',core,at+2)[0]==labels['s3x_slot0_check']
    assert core[at+6:at+8]==old_core[at+6:at+8]
    norm[at:at+8]=old_core[at:at+8]
    normalize_ops(old_core,norm,SCHEMA_OPS,'CORE')
    normalize_ops(old[sg],bytearray(new[sg]),SCHEMA_OPS,'SPRITE')
    normalize_ops(old_life,bytearray(life[:len(old_life)]),(('702f','7068'),),'LIFE')
    assert labels['s3x_slot0_empty']==len(old_life)-34
    assert info['backend_variants']==old_info['backend_variants']
    print('I3C2A_V14_SCHEMA_DELTA_PASS',flush=True)
