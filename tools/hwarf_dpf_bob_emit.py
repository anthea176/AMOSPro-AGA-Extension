# AGA_NATIVE_MIN_CPU: MC68020
"""DPF capture adapter: reuse G4 transactional Get with a real DPF descriptor."""
from pathlib import Path
from hashlib import sha256
from mixed_depth_in_memory import load_emitter
from m19_g5_bob_geometry_source import once
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_g5_agbo_registry_full_source import P2D_BASE
from ap20_v2_island_dispatch import DISPATCH_V2
ROOT=Path(__file__).resolve().parents[1]

def capture():
    name='m19_g4_p0a_get_bob_emit'
    source=(ROOT/'tools'/(name+'.py')).read_bytes()
    assert sha256(source).hexdigest()=='8ea9bbe21b79db1071e41521a8e2b57c3ed22e37b1b0e5c0f842200bf2594e8b'
    s=source.decode()
    raw,labels=emit_g4_p0a_get_bob()
    assert len(raw)==4550 and load_emitter(name,s)['emit_g4_p0a_get_bob']()==(raw,labels)
    s=once(s,"    S(D(3),'y2')", """    S(A(0),'desc')
    S(A(1),'active')
    S(A(6),'gfx')
    S(D(0),'logical')
    S(D(3),'y2')""")
    s=once(s,"c.lea(0,'bank_active_state')","G('active',A(0))",2)
    a=s.index('    # Verify live AGA screen')
    b=s.index("    G('x2',D(0))",a)
    s=s[:a]+"""    # DPF dispatcher already validated grants, generation and non-aliasing.
    G('desc',A(4))
    for pos,key in ((4,'screen_w'),(8,'screen_h')):
        c.move(M(4,pos),D(0));c.imm('cmp',1,D(0));B(5,'fail')
        c.imm('cmp',32767,D(0));B(2,'fail');S(D(0),key)
    G('logical',D(0));c.imm('cmp',1,D(0));B(5,'fail')
    c.imm('cmp',8,D(0));B(2,'fail');S(D(0),'depth')
"""+s[b:]
    a=s.index("    G('state',A(4));c.move(M(4,32)")
    b=s.index("    c.move(I(0),D(0));c.move(M(0),D(0),'w')",a)
    s=s[:a]+"""    G('desc',A(4));c.move(M(4,0),A(0));nz(A(0));S(A(0),'bitmap')
"""+s[b:]
    s=once(s,"G('depth',D(1));c.alu('cmp',D(1),0);B(6,'fail')","G('depth',D(1));c.alu('cmp',D(1),0);B(5,'fail')")
    a=s.index('    # Safe, and wait')
    b=s.index('    # Private scratch',a)
    s=s[:a]+"""    # No AMOS single-PF SafePort exists in this detached-page mode.
    G('gfx',A(6));c.call_os(-228)
"""+s[b:]
    ns=load_emitter(name,s)
    ns['F'].update(desc=280,active=284,gfx=288,logical=292)
    assert max(ns['F'].values())<320
    return ns['emit_g4_p0a_get_bob']()

def symbols(group, *, g5a1=False, g5a2=False,g5b1=False):
    # Existing group is exactly the R4 parent (checked by its builder).
    native,l,*_=source_native_probe()
    lines=[]
    for k in ('bank_active_state','bank_bank_select','arm_entry','p2b_resolve_entry',
              'explicit_image_resolve_entry','private_bob_blit_entry','p2b_close_entry',
              'mask_make_entry'):
        at=P2D_BASE+l[k]
        assert group[at:at+8]==native[l[k]:l[k]+8], k
        lines.append(f'DPF_BOB_{k.upper()} equ {at-len(DISPATCH_V2)}')
    if g5a1:
        from m19_g5_aba_p2d_geometry_overlay import overlay_g5_geometry
        wide,_=overlay_g5_geometry(native,l)
        start,end=11588,14226
        assert P2D_BASE+l['mask_make_entry']==start
        assert group[start:end]==wide[start-P2D_BASE:end-P2D_BASE]
        at=P2D_BASE+l['mask_no_entry']
        assert at==11602
        lines.append(f'DPF_BOB_MASK_NO_ENTRY equ {at-len(DISPATCH_V2)}')
    if g5a2:
        # Exact G5 overlay, including checked release, owner/CPU guards,
        # bounded registry traversal and same-owner orientation purge.
        assert g5a1
        for start,end in ((15774,18132),(43480,44014),(44144,44148)):
            assert group[start:end]==wide[start-P2D_BASE:end-P2D_BASE]
        for k,expected in (('p2b_bank_free',43480),('p2b_owner',44144)):
            at=P2D_BASE+l[k]
            assert at==expected
            lines.append(f'DPF_BOB_{k.upper()} equ {at-len(DISPATCH_V2)}')
    if g5b1:
        assert g5a2
        for k,expected in (('read_entry',26458),):
            at=P2D_BASE+l[k]
            assert at==expected
            assert group[at:at+220]==wide[l[k]:l[k]+220]
            lines.append(f'DPF_BOB_{k.upper()} equ {at-len(DISPATCH_V2)}')
    return '\n'.join(lines)+'\n'
