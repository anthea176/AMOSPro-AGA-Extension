#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2d: in-memory source-chain rebuild and AP20 budget probe.

Propagate the SHA-pinned P0j/B7-m1 single-pass epoch Draw branch through
the REAL P1b hotspot, P1c priority, P1e edit, P2a collision, P2b flip,
P2c planes, P2d Auto Update generator and P1a fifth-unit service.

No historic .py files are edited. unittest.mock.patch.object is scoped
to this one call; every source module is restored even on failure.
This is a SOURCE-ONLY viability probe. It does NOT repack the active
G6 alpha.25 AP20 group: 19 stubs and G6's 2414-byte BOBS suffix may
contain branch relocations/absolute PC32 manifests still unqualified.
NEVER install the output or call it Runtime/Compiler validated.
"""
from __future__ import annotations

from contextlib import ExitStack
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

from m19_g5_aba_p2d_draw_join_emit import (
    emit_g5_single_pass_b7, private_source_layers,
)
from m19_g5_agbo_registry_full_source import (
    ROOT,ALPHA25_SHA,LAST_GOOD_SHA,P2D_SHA,P2D_CONTEXT_DELTA,
    P2D_BASE,BOB_GROUP,extended_p0j_pair,
)
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES

# A dependency graph consisting exclusively of imports/labels observed
# in source. No import hooks, no shell execution, no release side effects.
EDGES=(
    ('m19_b7m2_close_reset_emit','emit_end_lifecycle_multiframe',
     ('private','emit_end_lifecycle_multiframe')),
    ('m19_b8_b7_hook_emit','emit_close_reset',
     ('m19_b7m2_close_reset_emit','emit_close_reset')),
    ('m19_b8_first_update_emit','emit_b8_b7_hooks',
     ('m19_b8_b7_hook_emit','emit_b8_b7_hooks')),
    ('m19_b8_s1_bank_prestage_emit','emit_b8_b7_first_update',
     ('m19_b8_first_update_emit','emit_b8_b7_first_update')),
    ('m19_b8_s1_bank_free_emit','emit_b8_s1_bank_prestage',
     ('m19_b8_s1_bank_prestage_emit','emit_b8_s1_bank_prestage')),
    ('m19_b8_s1_bank_free_bridge_emit','emit_b8_s1_bank_free',
     ('m19_b8_s1_bank_free_emit','emit_b8_s1_bank_free')),
    ('m19_p1a_bob_getters_emit','emit_b8_s1_bank_free_bridge',
     ('m19_b8_s1_bank_free_bridge_emit','emit_b8_s1_bank_free_bridge')),
    ('m19_p1a_bob_getters_emit','emit_b8_s1_bank_free',
     ('m19_b8_s1_bank_free_emit','emit_b8_s1_bank_free')),
    ('m19_p1b_hotspot_draw_emit','emit_b8_s1_bank_free',
     ('m19_b8_s1_bank_free_emit','emit_b8_s1_bank_free')),
    ('m19_p1b_hotspot_draw_emit','emit_explicit_bob_draw',
     ('private','emit_explicit_bob_draw')),
    ('m19_p1c_bob_priority_emit','emit_p1b_hotspot_draw',
     ('m19_p1b_hotspot_draw_emit','emit_p1b_hotspot_draw')),
    ('m19_p1c_bob_priority_emit','emit_frame_draw',
     ('private','emit_frame_draw')),
    ('m19_p1d_limit_bob_emit','emit_priority_bobs',
     ('m19_p1c_bob_priority_emit','emit_priority_bobs')),
    ('m19_p1e_bank_edit_emit','emit_limit_bobs',
     ('m19_p1d_limit_bob_emit','emit_limit_bobs')),
    ('m19_p2a_public_bob_col_emit','emit_bank_edit',
     ('m19_p1e_bank_edit_emit','emit_bank_edit')),
    ('m19_p2b_bob_flip_emit','emit_p2a_public_col',
     ('m19_p2a_public_bob_col_emit','emit_p2a_public_col')),
    ('m19_p2c_bob_planes_emit','emit_bob_flip',
     ('m19_p2b_bob_flip_emit','emit_bob_flip')),
    ('m19_p2d_bob_auto_update_emit','emit_bob_planes',
     ('m19_p2c_bob_planes_emit','emit_bob_planes')),
)


def source_native_probe()->tuple[bytes,dict[str,int],int,int]:
    pristine,pristine_labels,pristine_service=emit_bob_auto_update(P2D_CONTEXT_DELTA)
    assert len(pristine)==53890 and sha256(pristine).hexdigest()==P2D_SHA
    layer=private_source_layers()
    assert len(layer)==6 and emit_g5_single_pass_b7()[0]
    with ExitStack() as stack:
        for module,attr,(from_mod,from_attr) in EDGES:
            target=import_module(module)
            original=getattr(target,attr) # fail closed on import drift
            replacement=(layer[from_attr] if from_mod=='private'
                         else getattr(import_module(from_mod),from_attr))
            assert callable(original) and callable(replacement)
            stack.enter_context(patch.object(target,attr,replacement))
        candidate,labels,service_offset=emit_bob_auto_update(P2D_CONTEXT_DELTA)
    # All source-module globals are now restored. Test exact baseline again
    # to detect accidental lingering edits after any temporary substitution.
    afterwards,afterlabs,afterservice=emit_bob_auto_update(P2D_CONTEXT_DELTA)
    assert afterwards==pristine and afterlabs==pristine_labels
    assert afterservice==pristine_service
    keys=('registry_find_next','registry_find_broken','p2b_resolve_entry',
          'p2b_lookup_entry','b7_multiframe_draw_entry','p2d_public_auto_update',
          'p2d_public_swap','p1b_image_hotspot_join','p1c_public_priority')
    assert all(x in labels for x in keys),('missing reachable private labels',
                                           [x for x in keys if x not in labels])
    _,fixed,lb=extended_p0j_pair()
    start,end=lb['registry_find_next'],lb['registry_find_broken']
    assert candidate[start:end]==fixed[start:end],'G5 full-bank registry lost'
    assert len(candidate)>len(pristine)
    return candidate,labels,service_offset,len(pristine)


def layout_check(source,labels,oldlen):
    active=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    protected=(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    assert sha256(active).hexdigest()==ALPHA25_SHA and len(active)==199216
    assert sha256(protected).hexdigest()==LAST_GOOD_SHA and len(protected)==136708
    tokens,groups,title=unpack_ap20(active)
    assert len(groups)==260 and len(groups[BOB_GROUP])==63342
    group=groups[BOB_GROUP]
    assert group.startswith(DISPATCH_V2)
    assert group[P2D_BASE:P2D_BASE+oldlen][:4] # exact source prefix established
    delta=len(source)-oldlen
    size=len(group)+delta
    remaining=MAX_UNIT_BYTES-size
    print('G5_P2D_FULL_SOURCE_LAYOUT',{'source_bytes':len(source),
         'old_p2d_bytes':oldlen,'source_delta':delta,
         'hypothetical_ap20_group':size,'remaining_budget':remaining,
         'max_group':MAX_UNIT_BYTES,
         'candidate_sha256':sha256(source).hexdigest(),
         'priority_draw':labels['p1c_public_priority'],
         'draw_b7m1':labels['b7_multiframe_draw_entry'],
         'p2d_update':labels['p2d_public_auto_update'],
         'service_offset':labels['p2d_service_root'] if 'p2d_service_root' in labels else 'not labelled'},flush=True)
    if size>MAX_UNIT_BYTES:
        raise ValueError(f'P2d P2b single-pass source exceeds AP20 maximum by {-remaining} bytes')
    # Even if the source fits, this does not certify G6 AP20 relocation:
    # parts[248] contains a G6 suffix beyond the original P2d emitter,
    # and 19 AP20 stubs need target offset remapping before any candidate.
    print('G5_P2D_FULL_SOURCE_NOT_INSTALLABLE',
          'No AP20 stubs/G6 suffix re-emitted or PC16/PC32 relocation qualified.')


if __name__=='__main__':
    source,labels,service,oldlen=source_native_probe()
    layout_check(source,labels,oldlen)
