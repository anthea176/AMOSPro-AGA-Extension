# AGA_NATIVE_MIN_CPU: MC68020
"""Reuse only exact native P1e validation and repack, not the mono-PF entry."""
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_g5_aba_p2d_geometry_overlay import overlay_g5_geometry
from m19_g5_agbo_registry_full_source import P2D_BASE
from m19_p1e_bank_repack_emit import emit_bank_repack
from ap20_v2_island_dispatch import DISPATCH_V2

def symbols(group):
    native, labels, *_=source_native_probe()
    wide,_=overlay_g5_geometry(native,labels)
    # P1e validator permits empty AGBO and redirects copy to the pure
    # zero-context return. Check code and all its local branch targets.
    for start,end in ((10984,11056),(14424,15500),(36322,37406)):
        assert group[start:end]==wide[start-P2D_BASE:end-P2D_BASE],(start,end)
    assert P2D_BASE+labels['edit_validate_bank']==36322
    assert P2D_BASE+labels['edit_repack']==36380
    raw=bytearray(emit_bank_repack()[0])
    # G5 geometry overlay widened two axes; the DPF wrapper deliberately
    # retains the validated G5B4 contract of <=4096 on each inserted axis.
    for off in (200,224):
        assert raw[off:off+2]==bytes.fromhex('1000')
        raw[off:off+2]=bytes.fromhex('7fff')
    assert group[36380:37406]==raw
    return '\n'.join(f'{name} equ {at-len(DISPATCH_V2)}' for name,at in
                     [('G5B4_VALIDATE',36322),('G5B4_REPACK',36380)])+'\n'
