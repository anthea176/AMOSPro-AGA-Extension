# AGA_NATIVE_MIN_CPU: MC68020
"""Relink the verified alpha.23 CORE tail with rejection-only diagnostics."""
from hashlib import sha256
from struct import pack, unpack_from
import re
import alpha23 as a

SHA23 = '755e4bd57488c0b60c8557743b38245941d120e9475da80460f45c82ef06843e'
once = a.parent._replace_once


def marked(text, target, first):
    # Each moveq goes BEFORE the flag-producing instruction. D2 belongs
    # to this local diagnostic. Branch conditions and operands stay intact.
    lines = text.splitlines()
    out = []
    for line in lines:
        if re.fullmatch(r'    b\w+\.[sw] '+target, line):
            op = out.pop()
            assert op.strip().startswith(('cmp','tst','sub.l','move.','btst','andi','bsr.')), op
            if op.strip() == 'tst.l d0' and out[-1].strip() == 'bsr.w rgb_prefix':
                out.extend([op,line])
                continue
            out.extend([f'    moveq #{first},d2',op])
            first += 1
        out.append(line)
    return '\n'.join(out)+'\n'


def diagnostic(s):
    s = once(s,'g6_on:\n','    dc.l 0,0,0  ; snapshot, exact allocation, reason/offset\ng6_on:\n')
    # Release both blocks on next Clear/On, Close, End or Init. The
    # rollback Off releases only the original mirror, leaving the report.
    i,j = s.index('g6_off:\n'),s.index('g6_busy:\n')
    s = s[:i]+once(s[i:j],'bsr.w g6_mirror_release','bsr.w d24_only_mirror')+s[j:]
    i,j = s.index('g6_mirror_release:\n'),s.index('rgb_verify:\n')
    pair = s[s.index('    movea.l (a0),a1',i):s.index('g6_mirror_release_done:',i)]
    s = s[:i]+'''g6_mirror_release:
    movem.l d0-d1/a0-a1/a6,-(sp)
    clr.l 52(a2)
    lea 44(a2),a0
    bsr.s d24_free
    bra.s d24_both
d24_only_mirror:
    movem.l d0-d1/a0-a1/a6,-(sp)
d24_both:
    clr.l 40(a2)
    lea 32(a2),a0
    bsr.s d24_free
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts
d24_free:
'''+pair+'''g6_mirror_release_done:
    rts
'''+s[j:]
    # Share three identical lifecycle prologues. Keep entry symbols.
    block = '''    move.l a2,-(sp)
    lea g6_pin(pc),a2
    clr.l (a2)
    bsr.w g6_mirror_release
    movea.l (sp)+,a2
'''
    assert s.count(block)==3
    s=s.replace(block,'    bsr.w d24_reset\n')
    s=once(s,'g6_mirror_release:\n','d24_reset:\n'+block+'    rts\ng6_mirror_release:\n')
    # Distinguish an original On refusal from a post-merge refusal.
    i,j = s.index('g6_on:\n'),s.index('g6_no_pin:\n')
    section = once(s[i:j], '    bsr.w g6_mirror_release\n',
                   '    bsr.w g6_mirror_release\n    move.w #6,52(a2)\n')
    section = once(section, '    bsr.w g6_mirror_capture\n',
                   '    clr.l 52(a2)\n    bsr.w g6_mirror_capture\n')
    s = s[:i]+section+s[j:]
    # Pre-verify failures have no safe snapshot. Keep the same rollback.
    i,j=s.index('rgb_active:'),s.index('    movea.l a3,a0\n    movea.l a4,a2')
    early=marked(s[i:j],'rgb_rollback',1)
    assert 'moveq #5,d2' in early and 'moveq #6,d2' not in early
    early=early.replace('.w rgb_rollback','.s d24_early')
    s=s[:i]+early+s[j:]
    s=once(s,'rgb_rollback:\n','d24_early:\n    move.w d2,52(a2)\nrgb_rollback:\n')
    s=s.replace('.w rgb_legacy','.s rgb_legacy')
    i,j=s.index('rgb_verify:'),s.index('rgb_prefix:')
    v=s[i:j]
    # Store previous absolute line in A6, leaving D2 for the reason.
    v=once(v,'    moveq #-1,d2','    moveq #-1,d2\n    movea.l d2,a6')
    v=once(v,'cmp.l d2,d0\n    ble.w','cmpa.l d0,a6\n    bge.w')
    v=once(v,'cmpi.l #256,d2','cmpa.l #256,a6')
    v=once(v,'move.l d0,d2','movea.l d0,a6')
    v=v.replace('d1-d7/a0-a5','d1-d7/a0-a6')
    v=once(v,'    moveq #0,d7\n    move.w 8(a1),d7','    move.l d1,d7\n    addq.l #1,d7\n    lsr.l #2,d7')
    v=marked(v,'rgb_invalid',30)
    # Two local relays keep the instrumented CORE under AP20's WORD limit.
    pivot=v.index('rgb_line:')
    v=v[:pivot].replace('.w rgb_invalid','.s d24_bad1')+v[pivot:]
    v=once(v,'rgb_group:', '''    bra.s rgb_group
d24_bad1:
    bra.w rgb_invalid
rgb_group:''')
    i2,j2=v.index('rgb_line:'),v.index('rgb_colour:')
    v=v[:i2]+v[i2:j2].replace('.w rgb_invalid','.s d24_bad2')+v[j2:].replace('.w rgb_invalid','.s rgb_invalid')
    v=once(v,'rgb_low:', 'd24_bad2:\n    bra.w rgb_invalid\nrgb_low:')
    # Keep the CEND branches in range of a short relay.
    v=once(v,'rgb_invalid:\n','rgb_invalid:\n'+a.source('capture24.s'))
    v=once(v,'    bra.s rgb_leave','    bra.w rgb_leave')
    pre=marked(s[j:],'rgb_prefix_bad',10)
    pre=pre.replace('.s rgb_prefix_bad','.w rgb_prefix_bad',2)
    return s[:i]+v+pre


def build(vasm,ref,twenty,active22,active23,work):
    original,info=a.build(vasm,ref,twenty,active22,work)
    assert original==active23 and sha256(original).hexdigest()==SHA23
    tok,parts,title=a.unpack_ap20(original)
    pin=a.parent.base.PIN_AT
    master=work/'rgb_core.s'
    def assemble(path,name):
        b=a.parent.base.g.assemble_bin(vasm,work,path,name)
        return b[:-24],[pin+x for x in unpack_from('>6I',b,len(b)-24)]
    before,old=assemble(master,'d24_before.bin')
    assert before==parts[a.CORE][pin:]
    path=work/'d24.s'
    path.write_text(diagnostic(master.read_text()),encoding='ascii')
    after,pos=assemble(path,'d24_after.bin')
    core=bytearray(parts[a.CORE][:pin]+after)
    print('G6_ALPHA24_CORE',len(core),core[pin+56:pin+68].hex(),flush=True)
    assert len(core)<=a.MAX_UNIT_BYTES and after[:56]==bytes(56)
    for (site,_),k in zip([*a.parent.PATCHES,(a.parent.base.INIT_TAIL,None)],(3,4,5)):
        assert core[site:site+6]==a.parent.base.bra_long(site,old[k])
        core[site:site+6]=a.parent.base.bra_long(site,pos[k])
    links=a.pc16_displacements(parts)
    parts[a.CORE]=bytes(core)
    for k,name in enumerate(('clear','on','off')):
        row,=[r for r in a.walk_tokens(tok) if r['name']=='aga copper '+name]
        n=row['function']
        assert unpack_from('>HH',parts[n],2)==(a.CORE,old[k]-len(a.DISPATCH_V2))
        parts[n]=a.RBSR+pack('>HH',a.CORE,pos[k]-len(a.DISPATCH_V2))+parts[n][6:]
    assert a.pc16_displacements(parts)==links
    info=dict(info,unit142=len(core),lifecycle_pc16=[len(core)-x-2 for x in info['lifecycle_sites']])
    assert all(0<x<32766 and not x%2 for x in info['lifecycle_pc16'])
    assert title.count(b'alpha.23')==2
    title=title.replace(b'alpha.23',b'alpha.24')
    image=a.repack_ap20(original,tok,parts,title)
    assert a.unpack_ap20(image)==(tok,parts,title)
    audit=a.inspect(a.parse(image))
    assert not audit['issues'] and not a.token_role_issues(audit['tokens'])
    print('G6_ALPHA24_IMAGE',len(image),sha256(image).hexdigest(),flush=True)
    return image,info
