#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only first-low rollback delta; no installable image or activation.

Rebuild the exact final alpha.15 parent through its existing builder.
Append one independently assembled LIFE tail and use the existing
source-witnessed AP20 relay. No changes to historical checkpoints.
"""
from pathlib import Path
from hashlib import sha256
from struct import pack
from compiler_relocation import unpack_ap20, repack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect, parse, token_role_issues
from m19_s2k_gate_identity import identity
from m19_s3a3_public_mode_source import tail, RESERVE

PARENT_SHA = '9cd5fc7f9328fbdbb297a5866053be9f9aecbb8062fc630e46d3d26f9e6b583a'
SOURCE = 'M19_S3A3_FIRST_LOW_ROLLBACK_MC68020.s'


def link_first_low_rollback(vasm, source_root, candidate):
    image, meta, view, info = candidate
    assert sha256(image).hexdigest() == PARENT_SHA == meta['sha256']
    assert meta['installable'] is False
    d = len(DISPATCH_V2)
    _, parts, _ = unpack_ap20(view)
    size = len(parts[143])
    labels = info['session_labels']
    eq = {k: d + labels[k] - size for k in ('s3x_up_audit', 'AGSP_S3A3_OWNER')}
    eq['FL_OLD_LOW'] = d + info['public_low_offset'] - size
    source = Path(source_root) / 'src/native/m19_s3' / SOURCE
    names = ('s3x_fl_entry', 's3x_fl_first_return')
    code, offsets = tail(vasm, source, eq, names)
    assert offsets['s3x_fl_entry'] == 0
    assert code[offsets['s3x_fl_first_return']:offsets['s3x_fl_first_return']+2] == bytes.fromhex('4a80')
    assert (code, offsets) == tail(vasm, source, eq, names)
    target = size - d

    def repack(parent, m):
        tok, old, title = unpack_ap20(parent)
        c = m.get('core_group', 142)
        l = m.get('lifecycle_group', 143)
        g = m['sprite_group']
        site = m['public_low_site']
        assert len(old[l]) == size
        marker = RBSR + pack('>HH', l, m['public_low_offset']) + b'\x4e\x75'
        assert old[c][site:site+8] == marker
        out = list(old)
        out[c] = old[c][:site] + RBSR + pack('>HH', l, target) + b'\x4e\x75' + old[c][site+8:]
        out[l] = old[l] + code
        assert len(out[c]) == len(old[c])
        assert [i for i,(a,b) in enumerate(zip(old,out)) if a!=b] == [c,l]
        assert out[l][:size] == old[l]
        assert all(len(p) <= MAX_UNIT_BYTES for p in out)
        links = pc16_displacements(out)
        reserve = min(RESERVE, MAX_UNIT_BYTES-len(out[l]), MAX_UNIT_BYTES-len(out[g])) & ~1
        assert reserve >= 8192
        trial = list(out)
        for k in (l, m['geometry_group'], g):
            trial[k] += bytes(reserve)
            assert len(trial[k]) <= MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out, trial):
            assert all(0 < len(ps[l])-s-2 < 32766 for s in m['geometry_sites'])
            delta = sum(map(len,ps[g:m['bob_group']]))-m['mixed_site']-2
            assert -32766 < delta < 32766 and not delta&1
        result = repack_ap20(parent,tok,out,title)
        audit = inspect(parse(result))
        assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n = dict(m)
        n.update(identity(result), public_low_offset=target, installable=False,
                 lifecycle_bytes=len(out[l]), lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())), rearm_reserve=reserve,
                 first_low_rollback=True,
                 first_low_return_offset=target+offsets['s3x_fl_first_return'])
        return result,n

    newimage,newmeta = repack(image,meta)
    newview,newinfo = repack(view,info)
    print('M19_FIRST_LOW_ROLLBACK_LINK',newmeta['sha256'],len(code),
          newmeta['lifecycle_free'], 'SOURCE_ONLY',flush=True)
    return newimage,newmeta,newview,newinfo
