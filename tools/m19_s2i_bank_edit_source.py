#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Generate the S2i-only guarded P1i transaction from authoritative source.

The historical publisher is not changed. Rename only its own definitions;
external validated owner/span/payload routines stay the same. The trusted
request extends P1i's 32 bytes with the private S2i frame address at +32.
"""
import re


def once(source, old, new):
    assert source.count(old)==1, old
    return source.replace(old,new)


def guarded_commit(source):
    assert '; AGA_NATIVE_MIN_CPU: MC68020' in source
    source=once(source,'    moveq #32,d0\n    bsr.w AGSP_I_SPAN',
                '    moveq #36,d0\n    bsr.w AGSP_I_SPAN')
    source=once(source,'agsp_c_recheck:\n', '''agsp_c_recheck:
    ; Lst.Cree may have yielded. Recheck original context, selection
    ; and absent registry before the inherited final snapshot/head guard.
    move.l a2,-(sp)
    movea.l AGSP_F_REQUEST(a2),a0
    movea.l 32(a0),a2
    bsr.w s2i_guard
    movea.l (sp)+,a2
    tst.l d0
    beq.w agsp_c_reject
''')
    symbols=re.findall(r'^([A-Za-z_][A-Za-z_0-9]*)(?::|[ \t]+equ\b)',source,re.M|re.I)
    assert len(symbols)==len(set(symbols))
    assert 'AGSP_P1C_BANK_COMMIT' in symbols
    assert 'AGSP_I_EXPECT' not in symbols
    names={name:'S2I_C_'+name for name in symbols}
    return re.sub(r'\b(?:'+'|'.join(map(re.escape,names))+r')\b',
                  lambda m:names[m[0]],source)
