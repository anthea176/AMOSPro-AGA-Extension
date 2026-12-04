#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3c.1: link real I2g/I2h kernels to I3b.2, three widths at runtime.

Source-only namespacing of the seven authenticated include files.
The sole semantic change to the kernel is the structural pair validator:
an odd ATTACH header must match the even header exactly except ATTACH;
two independent simple headers remain legal. This allows preparing a
different pair kind in the detached bank. The future logical registry
adapter MUST independently prove the expected kind for each bank.
No public token, no newly owned channels, no automatic Copper activation.
"""
import re
from hashlib import sha1
from struct import pack
from m19_s2f_clip_source import once
from compiler_relocation import RBSR
import m19_s3a3_cursor_source as cursor

PRIOR = cursor
PARENT_SHA = 'dd9a013710d3923181201a03958132684a86c6cce11415bb7f99f8237d3cf96e'
STAGE = 'I3c.1'
TITLE = b'I3c1test'
DISPATCH = 'M19_S3A3_EXCLUSIVE_BACKEND_DISPATCH_MC68020.s'
MARKER = bytes.fromhex('a55a53b300044e75')
CORE_LABELS = cursor.CORE_LABELS + ('s3x_backend_entry',)
WIDTHS = (16,32,64)
STARTS = tuple('s3x_backend'+str(w) for w in WIDTHS)
LIFE_LABELS = cursor.LIFE_LABELS + ('s3x_backend_dispatch',) + STARTS + ('s3x_backend_end',)
SOURCES = {
    'FULLPAIR':'9e5899a99ef09de10129a1eb1f09aa19e3c4b2ad',
    'FUSION':'d0a20057f0d3ed80f25cfe9bcd68f68fb0405563',
    'WITNESS':'67bbc5e6395e02abf6e0cddef77ce3a38112f43e',
    'RETIRE':'0071a3c65f1cd80f05a064a56e4351794cb3498c',
    'RASTER':'d6cc8f46abf0853689464e25cba05a4e22b53aed',
    'STREAM':'51b84e44c3be2381c15fa682b335b5216b12e442',
    'SWAP':'1bee2dee9ce845167f14382049653874490cd0b4',
}
INCLUDES = {('M19_S3A3_EXCLUSIVE_'+k+'_MC68020.s'):v for k,v in SOURCES.items()}
MASTER = 'M19_S3A3_EXCLUSIVE_FULLPAIR_MC68020.s'
OLD_PAIR = """    ifd ATTACH
    move.l d7,d0
    beq.s i2g_compare
    ori.l #$80,d0
i2g_compare:
    cmp.l (a1),d0
    bne.w i2g_pair_no
    else
    btst #7,3(a1)
    bne.w i2g_pair_no
    endc
"""
NEW_PAIR = """    ; Runtime pair shape. A visible odd ATTACH always requires a
    ; matching visible even header. Both hidden headers are zero.
    btst #7,3(a1)
    beq.s i2g_simple_pair
    move.l d7,d0
    beq.w i2g_pair_no
    ori.l #$80,d0
    cmp.l (a1),d0
    bne.w i2g_pair_no
i2g_simple_pair:
"""


def prepare(work, source, glue):
    cursor.prepare(work, source, glue)
    p = work / glue
    p.write_text(p.read_text(encoding='ascii')+
                 '\ns3x_backend_entry:\n    dc.w $a55a,$53b3,$0004\n    rts\n',encoding='ascii')


normalize = cursor.normalize


def flatten(source):
    seen=set()
    def read(name):
        assert name in INCLUDES and name not in seen, name
        raw=(source/name).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==INCLUDES[name], name
        seen.add(name)
        s=raw.decode('ascii')
        return re.sub(r'(?m)^\s*include "([^"]+)"\s*$',lambda m:'\n'+read(m.group(1)),s)
    s=read(MASTER)
    assert seen==set(INCLUDES)
    assert not re.search(r'(?m)^\s*include\b',s)
    return once(s,OLD_PAIR,NEW_PAIR)


def variant(flat,width):
    # Rename only symbols actually declared in the authenticated source
    # or used in its conditional directives. Never rewrite registers,
    # addressing modes, numbers, opcodes, or machine-code operands.
    names=set(re.findall(r'(?m)^([A-Za-z_]\w*)(?::|\s+equ\s+)',flat))
    names.update(re.findall(r'(?m)^\s*ifn?d\s+([A-Za-z_]\w*)\s*$',flat))
    assert 'i2g_pair' in names and 'i2g_simple_pair' in names
    assert 'ATTACH' not in names and 'I2H_PROBE_REPLAY' in names
    prefix='i3c'+str(width)+'_'
    pattern=re.compile(r'\b(?:'+'|'.join(sorted(names,key=len,reverse=True))+r')\b')
    s=pattern.sub(lambda m:prefix+m.group(),flat)
    defs=prefix+'I2G_NATURAL equ 1\n'+prefix+'I2H_SWAP equ 1\n'
    if width!=16:
        defs+=prefix+'FULL'+str(width)+' equ 1\n'
    assert not re.search(r'(?m)^\s*'+prefix+r'I2H_PROBE_REPLAY\s+equ\b',s+defs)
    return '\n'+defs+'s3x_backend'+str(width)+':\n'+s+'\n'


def life_source(source):
    flat=flatten(source)
    return (cursor.life_source(source)+'\n'+(source/DISPATCH).read_text(encoding='ascii')+
            ''.join(variant(flat,width) for width in WIDTHS)+'\ns3x_backend_end:\n')


def relocate(core, child, labels, life_index, dispatcher_size):
    core,meta=cursor.relocate(core,child,labels,life_index,dispatcher_size)
    site=labels['s3x_backend_entry']
    entry=labels['s3x_backend_dispatch']
    assert core.count(MARKER)==1 and core[site:site+8]==MARKER
    assert 0<=entry<len(child)-dispatcher_size and not entry&1
    core=core.replace(MARKER,RBSR+pack('>HH',life_index,entry)+b'\x4e\x75')
    disp=len(core)-site-2
    assert disp%2==0 and 0<disp<32766
    starts=[labels[k] for k in STARTS]+[labels['s3x_backend_end']]
    assert entry<starts[0] and starts[-1]+dispatcher_size==len(child)
    assert all(0<a<b and not(a&1 or b&1) for a,b in zip(starts,starts[1:]))
    for off in starts[:-1]:
        assert all(child[dispatcher_size+off+4*i:dispatcher_size+off+4*i+2]==b'\x60\x00' for i in range(8))
    meta.update(backend_site=site,backend_offset=entry,backend_pc16=disp,
                backend_variants=dict(zip(WIDTHS,starts[:-1])),
                backend_sizes=dict(zip(WIDTHS,(b-a for a,b in zip(starts,starts[1:])))),
                backend_structural_modes=True,backend_logical_owner_integrated=False)
    return core,meta


def compare(old_core,old_child,core,child,old_labels,labels):
    # Exact I3b.2 prefix, only one new relocation stub and appended LIFE.
    assert core[:len(old_core)]==old_core and len(core)==len(old_core)+8
    assert child[:len(old_child)]==old_child
    assert labels['s3x_backend_entry']==len(old_core)
    for k,v in old_labels.items():
        assert labels[k]==v,(k,v,labels[k])
    assert labels['s3x_backend_dispatch']==len(old_child)-34
