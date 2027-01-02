#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private source capsule; no AP20 routes and no writes to dist/tests/archive."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
from m19_s3a1_lifecycle_source import blank_source
from m19_s3a2_lifecycle_source import show,frame,sprite_retire
from m19_s2f_clip_source import once
from build_m19_s2r_in_memory import assemble_bin
from build_m21_g5c2p_in_memory import build as parent_build
from compiler_relocation import unpack_ap20,repack_ap20
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
ROOT=Path(__file__).resolve().parents[1]
S2=ROOT/'src/native/m19_s2'
PARENT_SHA='26d13e7acb567bb6dbb4319f47d569df08aaa190ec2c9e05beeb8f3857b292fb'
ENTRY=42086

def sources():
    def read(name):return (S2/name).read_text()
    b='M19_S2D_EXT_BLANK_CHANNELS_MC68020.s'
    s='M19_S2D_EXT_HIDDEN_SHOW_MC68020.s'
    f='M19_S2D_EXT_FRAME_MC68020.s'
    r='M19_S2D_EXT_RETIRE_MC68020.s'
    # S3a1 blank is the exact independent-channel overlay; V39/V40 only,
    # no channel 1, no width negotiation in the wrapper.
    prep='M19_S2D_EXT_PREPARE_MC68020.s'
    return {prep:once(read(prep),'    include "M19_S2D_EXT_ATTACH_V39_MC68020.s"\n',''),b:blank_source(read(b)),
        s:once(show(read(s)), 'cmpi.w #$5000,32(a0)', 'cmpi.w #$4440,32(a0)'),
        f:frame(read(f)),r:sprite_retire(read(r))}

def capsule(vasm):
    with TemporaryDirectory() as work:
        d=Path(work)
        for name,src in sources().items():(d/name).write_text(src)
        copyfile(S2/'M19_S2D_EXT_ATTACH_V39_MC68020.s',d/'M19_S2D_EXT_ATTACH_V39_MC68020.s')
        copyfile(ROOT/'src/native/m19_s1/M19_S1P1C_AGSP_VALIDATE_MC68020.s',d/'M19_S1P1C_AGSP_VALIDATE_MC68020.s')
        name='M21_G5C2B1_PRIVATE_MC68020.s'
        copyfile(ROOT/'src/native/m21'/name,d/name)
        master=d/'master.s'
        master.write_text('    include "'+name+'"\n    include "M19_S2D_EXT_BLANK_CHANNELS_MC68020.s"\n    include "M19_S2D_EXT_RETIRE_MC68020.s"\n    include "M19_S2D_EXT_PREPARE_MC68020.s"\n')
        return assemble_bin(vasm,d,master,'private.bin')

def build(vasm,parent=None):
    if parent is None:parent=parent_build(vasm,r2=True)
    assert sha256(parent).hexdigest()==PARENT_SHA
    t,p,n=unpack_ap20(parent)
    assert len(p)==283 and p[-2:]==[b'',b''] and len(p[203])==ENTRY
    code=capsule(vasm)
    q=p.copy();q[203]+=code
    assert len(q[203])<=MAX_UNIT_BYTES
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    # The private image is deliberately not installable. Do not assign a
    # public version until b2 is qualified and explicitly activated.
    title=n.replace(b'alpha.64G5C2PR2',b'G5C2B1-PROBE_')
    assert title!=n
    image=repack_ap20(parent,t,q,title)
    assert unpack_ap20(image)==(t,q,title)
    assert q[203][:ENTRY]==p[203] and all(q[i]==p[i] for i in range(len(p)) if i!=203)
    print('G5C2B1_PRIVATE_CAPSULE',len(code),sha256(code).hexdigest(),len(image),sha256(image).hexdigest(),flush=True)
    return image,code
