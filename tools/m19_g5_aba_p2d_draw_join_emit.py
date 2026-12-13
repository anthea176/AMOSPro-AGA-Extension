#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2d: source-only, SINGLE existing P0j draw traversal + epoch guard.

This is a deterministic fork of FOUR SHA-PINNED historical Python EMITTER
sources, compiled in PRIVATE namespaces. Historical sources, old builders,
G6, installed .Lib, and AP20 layout are never rewritten.

- P2b event + Chip guard is inserted at the P0j-b2 source boundary.
- P0j-b3 reads Chip only with p2b_lookup_entry, not stale P0j lookup.
- P0j-b4 arms Bnk.Change AFTER full 64-object/image preflight, then uses
  p2b_resolve_entry in its EXISTING draw loop (no extra 64-slot pass).
- B5 Close and B7 End disarm the event callback only after Screen is gone.
- All existing P0j B7 DIRTY/READY, image preflight, SafePort and Blitter
  code is re-emitted by its original source generator with new labels.
- This emulates a source join, NOT the active alpha.25 P2d/G6 assembly.
  Real P2d/B8 and all AP20 stubs still require exact layout integration.

IMPORTANT: The original P0j b3 SHA is intentionally bypassed ONLY for its
NEW variant in this module. The ORIGINAL source is re-emitted/validated
before modification. Every textual edit requires an exact once-only anchor
and the authoritative source blob SHA1 in this manifest.
"""
from __future__ import annotations

from functools import lru_cache
from hashlib import sha1,sha256
from pathlib import Path

from m19_g5_aba_p2b_chip_bridge_emit import emit_aba_chip_bridge

ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/'tools'
SOURCES={
    'm19_p0j_explicit_image_resolve_emit.py':'805868000c6ddeca632f9317c49c76dd0b288694',
    'm19_p0j_explicit_safe_draw_emit.py':'3dcbc6b115d3143f9b4fda4af99dc2f25efa2a7b',
    'm19_p0j_swap_barrier_emit.py':'ffeed5fc27a33e9fa4153e95c4ea1ba5691833fe',
    'm19_p0j_end_lifecycle_emit.py':'361d1029850c20b461c89f3bcc82a54b49f74da7',
}
B3_SHA='ac4252e15ec04467d6789869f0f247c49249c5799276bfc07099811529d51437'
_PRIVATE_SOURCE_LAYERS={}


def source(path:str)->str:
    p=TOOLS/path
    raw=p.read_bytes()
    blob=sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if blob!=SOURCES[path]:
        raise ValueError(f'G5 P2d historical SOURCE DRIFT: {path}, {blob}')
    return raw.decode('utf-8')


def once(src:str,old:str,new:str,which:str)->str:
    if src.count(old)!=1:
        raise ValueError(f'G5 P2d missing or duplicate source anchor {which}')
    return src.replace(old,new,1)


def compile_variant(path,src,**override):
    ns={'__file__':str(TOOLS/path),'__name__':'_g5_private_'+path[:-3].replace('-','_')}
    exec(compile(src,str(TOOLS/path),'exec'),ns)
    ns.update(override)
    return ns


@lru_cache(maxsize=1)
def emit_g5_single_pass_b7() -> tuple[bytes,dict[str,int]]:
    # Validate that *original* emitter is still byte-exact first.
    from m19_p0j_explicit_image_resolve_emit import emit_explicit_bank_image_resolve
    from m19_p0j_explicit_safe_draw_emit import emit_explicit_bob_draw
    from m19_p0j_swap_barrier_emit import emit_swap_barrier
    from m19_p0j_end_lifecycle_emit import emit_end_lifecycle,emit_end_lifecycle_multiframe
    from m19_g5_agbo_registry_full_source import extended_p0j_pair
    baseline,b3labels=emit_explicit_bank_image_resolve()
    assert len(baseline)==19338 and sha256(baseline).hexdigest()==B3_SHA
    historical_b4,l4=emit_explicit_bob_draw()
    historical_b5,l5=emit_swap_barrier()
    historical_b7,l7=emit_end_lifecycle()
    historical_m1,lm1=emit_end_lifecycle_multiframe()
    assert historical_m1.startswith(historical_b7)
    assert historical_b4.startswith(baseline)
    assert historical_b5.startswith(historical_b4)
    assert historical_b7.startswith(historical_b5)
    _,fixed_b2,lab_b2=extended_p0j_pair()
    assert baseline[:len(fixed_b2)]!=fixed_b2
    stage,labels_stage=emit_aba_chip_bridge()
    assert stage.startswith(fixed_b2) and len(stage)==21128
    assert stage[len(fixed_b2):].startswith(bytes.fromhex('48e7efee')) # P2a arm
    assert labels_stage['p2b_resolve_entry']<len(stage)

    # Original P0j-b3 SHA is specific to its ORIGINAL predecessor.
    b3=source('m19_p0j_explicit_image_resolve_emit.py')
    b3=once(b3,"    B(1,'explicit_bank_lookup_entry')",
            "    B(1,'p2b_lookup_entry')",'b3 guarded image lookup')
    b3=once(b3,
        "    if len(native)!=P0JB3_NATIVE_BYTES or sha256(native).hexdigest()!=P0JB3_NATIVE_SHA256:\n"
        "        raise ValueError('P0j-b3 emitted MC68020 source SHA/size drift')\n",
        "    # New-source identity checked by the G5 P2d join test.\n",
        'b3 source hash guard only in this private fork')
    n3=compile_variant('m19_p0j_explicit_image_resolve_emit.py',b3,
                       emit_explicit_bank_stage=emit_aba_chip_bridge)
    nb3,lb3=n3['emit_explicit_bank_image_resolve']()
    assert nb3.startswith(stage) and lb3['explicit_image_resolve_entry']==len(stage)
    assert nb3!=baseline and nb3[-4:]!=baseline[-4:] # changed lookup target
    assert len(nb3)==len(baseline)+len(stage)-len(fixed_b2)

    # Original P0j-b4: same image/frame preflight, SAME 64-slot draw loop.
    b4=source('m19_p0j_explicit_safe_draw_emit.py')
    b4=once(b4,
        "    B(1,'image_frame_preflight_entry')\n"
        "    c.tst(D(3));B(7,'explicit_frame_return')",
        "    B(1,'image_frame_preflight_entry')\n"
        "    c.tst(D(3));B(7,'explicit_frame_return')\n"
        "    B(1,'arm_entry')\n"
        "    c.tst(D(3));B(7,'explicit_frame_return')",
        'b4 arm epoch AFTER source image preflight')
    b4=once(b4,
        "    FG('bank',D(3));FG('gfx',A(4))\n"
        "    B(1,'explicit_registry_prepare_entry')",
        "    output_record()  # 28 writable bytes at A2+96, old Bob record no longer needed\n"
        "    FG('bank',D(3));FG('gfx',A(4))\n"
        "    B(1,'p2b_resolve_entry')",
        'b4 use epoch stage within EXISTING draw loop')
    n4=compile_variant('m19_p0j_explicit_safe_draw_emit.py',b4,
                      emit_explicit_bank_image_resolve=n3['emit_explicit_bank_image_resolve'])
    nb4,lb4=n4['emit_explicit_bob_draw']()
    assert nb4.startswith(nb3)
    assert lb4['explicit_frame_draw_entry']>lb4['p2b_resolve_entry']

    # Close may be called without End. Detach epoch only when Screen gone
    # AND B7's owner frame-guard was actually cleared.
    b5=source('m19_p0j_swap_barrier_emit.py')
    b5=once(b5,
        "    for off in range(0, GUARD_BYTES, 4):\n"
        "        c.move(I(0), M(0, off))\n"
        "    L('guard_close_return')",
        "    for off in range(0, GUARD_BYTES, 4):\n"
        "        c.move(I(0), M(0, off))\n"
        "    B(1,'disarm_entry')  # owner-protected, no callback hijack\n"
        "    L('guard_close_return')",
        'b5 disarm when successful Screen Close')
    n5=compile_variant('m19_p0j_swap_barrier_emit.py',b5,
                      emit_explicit_bob_draw=n4['emit_explicit_bob_draw'])
    nb5,lb5=n5['emit_swap_barrier']()
    assert nb5.startswith(nb4)

    # End (including B8 trampoline) must tear down event ONLY after the
    # original P0c End bridge confirmed the original AGA Screen is gone.
    b7=source('m19_p0j_end_lifecycle_emit.py')
    b7=once(b7,
        "    for offset in range(0,GUARD_BYTES,4):\n"
        "        c.move(I(0),M(0,offset))\n"
        "    B(0,'b7_end_return')",
        "    for offset in range(0,GUARD_BYTES,4):\n"
        "        c.move(I(0),M(0,offset))\n"
        "    B(1,'disarm_entry')  # End success only\n"
        "    B(0,'b7_end_return')",
        'b7 disarm after successful native End')
    n7=compile_variant('m19_p0j_end_lifecycle_emit.py',b7,
                      emit_swap_barrier=n5['emit_swap_barrier'])
    candidate,labels=n7['emit_end_lifecycle_multiframe']()
    assert candidate.startswith(nb5)
    assert labels['explicit_frame_draw_entry']<labels['b7_guarded_draw_entry']
    assert labels['b7_end_entry']<labels['b7_multiframe_draw_entry']<len(candidate)
    assert len(candidate)<32766 and not len(candidate)&1
    _PRIVATE_SOURCE_LAYERS.update({
        'emit_explicit_bank_image_resolve':n3['emit_explicit_bank_image_resolve'],
        'emit_explicit_bob_draw':n4['emit_explicit_bob_draw'],
        'emit_frame_draw':n4['emit_frame_draw'],
        'emit_swap_barrier':n5['emit_swap_barrier'],
        'emit_end_lifecycle':n7['emit_end_lifecycle'],
        'emit_end_lifecycle_multiframe':n7['emit_end_lifecycle_multiframe'],
    })
    return candidate,labels


def private_source_layers():
    """Return verified source re-emitter functions for a read-only P2d probe."""
    emit_g5_single_pass_b7()
    assert len(_PRIVATE_SOURCE_LAYERS)==6
    return dict(_PRIVATE_SOURCE_LAYERS)


if __name__=='__main__':
    data,labels=emit_g5_single_pass_b7()
    print('G5_P2D_PRIVATE_SINGLE_PASS_B7_SOURCE_ONLY',len(data),
          sha256(data).hexdigest(),
          {k:labels[k] for k in ('arm_entry','p2b_resolve_entry',
               'explicit_frame_draw_entry','guarded_close_entry',
               'b7_guarded_draw_entry','b7_multiframe_draw_entry','b7_end_entry')})
