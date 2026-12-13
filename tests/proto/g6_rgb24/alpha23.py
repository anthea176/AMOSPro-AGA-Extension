# AGA_NATIVE_MIN_CPU: MC68020
"""RAM only. Rebuild the qualified alpha.22, relink its retained sources."""
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from unittest.mock import patch

from audit_ap20 import inspect, parse, token_role_issues, token, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import unpack_ap20, repack_ap20, GETP, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
import m19_g6_alpha21_integrated_source as parent
from rgb24_emit import emit

HERE = Path(__file__).resolve().parent
SHA22 = '30a0588a20c3f4c947134e5e4d231fcc6b86bcf22927eacb32acd87f1bc10f9b'
NAME = 'aga copper rgb'
CORE, SPRITE, ENTRY, UNIT = 145, 202, 258, 259


def source(name):
    return (HERE/name).read_text(encoding="ascii")+"\n"


def build(vasm, reference, alpha20, active, work):
    g = parent.base.g
    assembled = g.assemble_bin
    masters = []

    def observe(v, folder, master, name, *args, **kwargs):
        if name == 'g6_cpu.bin':
            masters.append(master)
        return assembled(v, folder, master, name, *args, **kwargs)

    with patch.object(g, "assemble_bin", observe):
        old, info, offsets = parent.build(vasm, reference, alpha20, work)
    assert old == active and sha256(old).hexdigest() == SHA22
    print("G6_ALPHA23_PARENT_EXACT", SHA22, flush=True)
    tok, original, title = unpack_ap20(old)
    parts = list(original)
    assert len(parts) == 257
    common = source("verify.s")+source("prefix.s")
    once = parent._replace_once

    # Reassemble the exact alpha.22 master before changing its guard.
    master = masters[-1]
    folder = master.parent
    def sprite():
        raw = assembled(vasm, folder, master, 'rgb_sprite.bin')
        table = 16+4*len(info['source_symbols'])
        body = raw[:-table]
        assert body.endswith(g.SLOT)
        return DISPATCH_V2+body[:-8]+original[SPRITE][-8:], raw[-table:]

    unit, marks = sprite()
    assert unit == original[SPRITE]
    mix = folder/'M19_S2K_MIXED_PUBLIC_MC68020.s'
    asm = mix.read_text()
    anchor = '    ; The ONLY native instruction-data parser'
    asm = once(asm, anchor, """    cmpi.w #7,d3
    bcs.s rgb_legacy_guard
    move.w 8(a2),d0
    cmpi.w #$106,d0
    beq.s rgb_guard
    cmpi.w #$f106,d0
    bne.s rgb_legacy_guard
rgb_guard:
    movea.l 24(a6),a1
    bsr.w rgb_verify
    tst.l d0
    beq.w g6_revoke
    bra.w rgb_mirror
rgb_legacy_guard:
"""+anchor)
    asm = once(asm, '    bsr.w g6_verify_mirror\n', 'rgb_mirror:\n    bsr.w g6_verify_mirror\n')
    asm = once(asm, 's2k_mixed_bob_call:', common+'s2k_mixed_bob_call:')
    mix.write_text(asm)
    parts[SPRITE], revised = sprite()
    assert revised == marks
    delta = len(parts[SPRITE])-len(original[SPRITE])
    info = dict(info)
    for k in ('mixed_site','sprite_unit_bytes','g6_delta'):
        info[k] += delta

    # Recalculate CORE labels and all existing relative links after assembly.
    f = work/'g6_alpha21_integrated_core.s'
    raw = assembled(vasm,work,f,'rgb_pre.bin')
    pin = parent.base.PIN_AT
    assert raw[:-24] == original[CORE][pin:]
    asm = once(f.read_text(), '    bsr.w g6_mirror_capture\n',
               '    bsr.w g6_mirror_capture\n'+source('on.s'))
    asm = once(asm,'g6_tail_end:\n',common+'g6_tail_end:\n')
    new = work/'rgb_core.s'
    new.write_text(asm)
    raw = assembled(vasm,work,new,'rgb_core.bin')
    pos = dict(zip(('clear','on','off','close','end','init'),
                   (pin+x for x in unpack_from('>6I',raw,len(raw)-24))))
    core = bytearray(original[CORE][:pin]+raw[:-24])
    assert core[pin:pin+44] == bytes(44)
    for (site,_),name in zip([*parent.PATCHES,(parent.base.INIT_TAIL,None)],('close','end','init')):
        assert core[site:site+6] == parent.base.bra_long(site,offsets[name])
        core[site:site+6] = parent.base.bra_long(site,pos[name])
    parts[CORE] = bytes(core)
    for name in ('clear','on','off'):
        row, = [r for r in walk_tokens(tok) if r['name']=='aga copper '+name]
        n = row['function']
        assert unpack_from('>HH',parts[n],2) == (CORE,offsets[name]-len(DISPATCH_V2))
        parts[n] = RBSR+pack('>HH',CORE,pos[name]-len(DISPATCH_V2))+parts[n][6:]
    info['unit142'] = len(core)
    info['lifecycle_pc16'] = [len(core)-site-2 for site in info['lifecycle_sites']]
    assert all(0 < x < 32766 and not x%2 for x in info['lifecycle_pc16'])
    # A separate island keeps every existing AP20 index unchanged.
    path = work/'rgb_api.s'
    span = parent.span.ON_GUARDED
    span = span[span.index('g6_on_span:'):]
    path.write_text(source('append.s')+source('prefix.s')+span+'\nrgb_emit:\n')
    wrapper = assembled(vasm,work,path,'rgb_api.bin')
    kernel = emit()
    assert sha256(kernel).hexdigest() == 'e622fd320228608ba073a916d84fe39f003b40e2c8e6b3670ac85b90b5e3017b'
    parts.extend([GETP,RBSR+pack('>HHH',UNIT,0,0x4e75),DISPATCH_V2+wrapper+kernel])
    tokens = tok[:-6]+token(NAME,1,ENTRY,'00,0')+bytes(6)
    assert list(walk_tokens(tokens))[:-1] == list(walk_tokens(tok))
    assert title.count(b'alpha.22') == 2
    title = title.replace(b'alpha.22',b'alpha.23')
    links = pc16_displacements(parts)
    assert links.pop(ENTRY) == 6 and links == pc16_displacements(original)
    assert max(map(len,parts)) <= MAX_UNIT_BYTES
    result = repack_ap20(old,tokens,parts,title)
    assert unpack_ap20(result) == (tokens,parts,title)
    audit = inspect(parse(result))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows = [r for r in audit['tokens'] if r['signature']]
    print("G6_ALPHA23_IMAGE",len(result),sha256(result).hexdigest(),
          "CORE",len(core),"Sprite",len(parts[SPRITE]),"RGB",len(parts[UNIT]),
          "commands",len(set(r['name'] for r in rows)),"signatures",len(rows),
          "AP20",len(parts),"max PC16",max(map(abs,links.values())),flush=True)
    return result, info
