#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Build alpha.36 candidate in RAM, never write an installable Lib."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from subprocess import run
from tempfile import TemporaryDirectory
from audit_ap20 import inspect, parse, token, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2, MAX_UNIT_BYTES, pc16_displacements
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from build_quad_compiler_alpha35 import build as build35, verify_pair35, compiler_source_index, alpha35_reference
from build_primitives_in_memory import ROOT, active

SRC = ROOT / 'src/native/m21'
ANCHOR_DELTA = 64926
ALPHA36_SHA = "13891ac32b4fdefa01bf7b3ec21ccf73956200448a0511579a411d6970585774"
ALPHA36_R2_SHA = "56d9d0f97cf5de59b5828c1b103e84c175acbe4a8f18d1826563c7ae9d1cc204"
ALPHA36_R3_SHA = "53c0d705abe83661768400ae7d1d2c4c0ddb0f01b5016c6eac42ebec6f0e1181"
ROUTED = {
    'aga screen close': 'm21_public_close',
    'aga double buffer': 'm21_public_db',
    'aga swap': 'm21_public_swap',
    'aga wait vbl': 'WAIT_VBL',
    'aga blit fill': 'FILL', 'aga blit clear': 'CLEAR',
    'aga blit line': 'LINE', 'aga blit quad': 'QUAD',
    'aga palette set': 'PALETTE_SET', 'aga palette get': 'PALETTE_GET',
}
NEW = [('aga dual playfield open', '00,0,0,0,0', 0),
       ('aga playfield select', '00', 4)]

def asm(vasm, source, output, includes=(), defines=()):
    run([str(vasm),'-Fbin','-m68020','-no-opt','-quiet','-DPRIM_P2=1',
         *['-D'+d for d in defines], *['-I'+str(p) for p in includes], '-o',str(output),str(source)],
        cwd=ROOT,check=True)
    return output.read_bytes()

def make_routes(tokens,parts):
    rows = list(walk_tokens(tokens))
    mapping = {}
    handlers = {}
    for r in rows:
        sig = r['signature']
        if not sig:
            continue
        i = r['instruction'] if sig[0]=='I' else r['function']
        assert parts[i].startswith(RBSR)
        g,off = unpack_from('>HH',parts[i],2)
        nargs = len(sig[1:].split(',')) if sig[1:] else 0
        pop = 4*max(nargs-1,0)
        ref = f'm21_refuse_{"i" if sig[0]=="I" else "f"}_{pop}'
        handlers[ref]=(pop,sig[0]=='I',False)
        handler = ROUTED.get(r['name'],ref)
        if handler in ('WAIT_VBL','FILL','CLEAR','LINE','QUAD','PALETTE_SET','PALETTE_GET'):
            handler = 'm21_wrap_'+handler
        key = (g<<16)|off
        assert key not in mapping, (r,key)
        mapping[key]=handler
    lines=[]
    for name in ROUTED.values():
        if name.startswith('m21_'): continue
        label='m21_wrap_'+name
        lines += [label+':','    movem.l a0/a6,-(sp)','    bsr.w m21_public_ctx',
                  '    cmpa.w #0,a0',f'    beq.s {label}_bad','    movea.l M21_GFX(a0),a6',
                  '    bsr.w M21A36_DRAW_'+name,'    movem.l (sp)+,a0/a6','    rts',
                  label+'_bad:','    movem.l (sp)+,a0/a6']
        pop={'WAIT_VBL':0,'FILL':16,'CLEAR':12,'LINE':16,'QUAD':32,'PALETTE_SET':12,'PALETTE_GET':0}[name]
        if pop: lines += [f'    lea {pop}(a3),a3']
        if name!='WAIT_VBL':lines+=['    moveq #0,d2',f'    moveq #{"-1" if name=="PALETTE_GET" else "0"},d3']
        lines+=['    rts']
    for label,(pop,instr,_) in sorted(handlers.items()):
        lines += [label+':']
        if pop:lines+=[f'    lea {pop}(a3),a3']
        if not instr:lines+=['    moveq #0,d2','    moveq #0,d3']
        lines+=['    rts']
    lines+=['m21_routes:']
    # Put hot supported DPF routes first; unsupported commands may scan
    # the complete table but no per-pixel drawing ever enters it.
    hot=('m21_public_swap','m21_wrap_CLEAR','m21_wrap_FILL','m21_wrap_QUAD',
         'm21_wrap_LINE','m21_wrap_WAIT_VBL','m21_public_db','m21_public_close',
         'm21_wrap_PALETTE_SET','m21_wrap_PALETTE_GET')
    for key,label in sorted(mapping.items(),key=lambda item:(hot.index(item[1]) if item[1] in hot else len(hot),item[0])):
        lines+=[f'    dc.l ${key:08x},{label}-m21_routes']
    lines+=['    dc.l 0,0','']
    return '\n'.join(lines), mapping

def gate_group(vasm,tmp,g,part,*,dpf2b=False,g3a_bankonly=False):
    assert part.startswith(DISPATCH_V2)
    raw=tmp/f'old{g}.bin'; raw.write_bytes(part[len(DISPATCH_V2):])
    # Prefix length and original dispatcher fallback exactly preserved.
    # Only the LEA/ADDA pair at +18 becomes Bcc.L gate, before target slot.
    text = f'''M21_GATE_GROUP equ {g}
M21_GATE_ANCHOR equ {ANCHOR_DELTA}
    dc.b {','.join('$%02x'%i for i in DISPATCH_V2[:18])}
    bra.l m21_group_gate
    dc.b {','.join('$%02x'%i for i in DISPATCH_V2[24:])}
native_base:
    incbin "{raw}"
'''
    if g==146:text+='    dc.l 0\n' # anchor is at exact end of old native unit
    text+='    include "M21_ALPHA36_GROUP_GATE_MC68020.s"\n'
    s=tmp/f'gate{g}.s';s.write_text(text)
    result=asm(vasm,s,tmp/f'gate{g}.bin',(SRC,),(('HWARF_DPF2B=1',) if dpf2b else ()) + (('M21_G3A_BANKONLY=1',) if g3a_bankonly else ()))
    assert result[:18]==part[:18] and result[18:20]==b'\x60\xff'
    assert result[24:len(part)]==part[24:]
    assert len(result)<=MAX_UNIT_BYTES
    if g==146:assert result[len(part):len(part)+4]==bytes(4)
    return result

def build(vasm, diagnostic=False, padded=False):
    diagnostic = diagnostic or padded
    parent=build35(vasm)
    verify_pair35(parent,active())
    assert alpha35_reference()==parent
    tokens,parts,title=unpack_ap20(parent)
    assert parts[-2:]==[b'',b'']
    assert len(parts[146])-len(DISPATCH_V2)-0x1a0==ANCHOR_DELTA
    assert parts[146][len(DISPATCH_V2)+0x38:len(DISPATCH_V2)+0x44].hex()=='48e7fffe246d01c860000978'
    routes,mapping=make_routes(tokens,parts)
    with TemporaryDirectory() as work:
        tmp=Path(work)
        (tmp/'m21_public_routes.inc').write_text(routes)
        native=asm(vasm,SRC/'M21_ALPHA36_PUBLIC_MC68020.s',tmp/'public.bin',(tmp,SRC),(('M21_DB_DIAG=1',) if diagnostic else ()) + (('M21_DPF_PAD=1',) if padded else ()))
        assert native[:2]==b'\x60\x00' and native[4:6]==b'\x60\x00'
        new=parts[:-2]
        groups=sorted({key>>16 for key in mapping})
        for g in groups:new[g]=gate_group(vasm,tmp,g,parts[g])
    group=len(new)+4
    table=tokens[:-6]
    for name,sig,offset in NEW:
        new.append(GETP)
        entry=len(new)
        new.append(RBSR+pack('>HH',group,offset)+b'\x4e\x75')
        table+=token(name,1,entry,sig)
    assert len(new)==group
    new += [DISPATCH_V2+native,b'',b'']
    table+=bytes(6)
    name=title.replace(b'alpha.35',b'alpha.36R3' if padded else b'alpha.36R2' if diagnostic else b'alpha.36')
    assert name!=title
    assert max(map(len,new))<=MAX_UNIT_BYTES
    # AP20 offset/marker validation with complete original native V2 markers
    # restored only in audit view; actual branches have been checked above.
    shape=new.copy()
    for g in groups:shape[g]=DISPATCH_V2+new[g][len(DISPATCH_V2):]
    links=pc16_displacements(shape)
    assert len(links)==len(pc16_displacements(parts))+2
    assert new[-2:]==[b'',b'']
    for r in walk_tokens(table):
        for errors in (True,False):
            assert compiler_source_index(r['instruction'],len(new),errors)==r['instruction']
            assert compiler_source_index(r['function'],len(new),errors)==r['function']
    image=repack_ap20(parent,table,new,name)
    assert unpack_ap20(image)==(table,new,name)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert list(walk_tokens(table))[:-2]==list(walk_tokens(tokens))
    if padded:
        assert len(image)==231008 and sha256(image).hexdigest()==ALPHA36_R3_SHA
    elif diagnostic:
        assert len(image)==230628 and sha256(image).hexdigest()==ALPHA36_R2_SHA
    else:
        assert len(image)==229508 and sha256(image).hexdigest()==ALPHA36_SHA
    return image

def verify_r3_pair(image, good, root=ROOT):
    """Fast exact active-slot verification, independent of the VASM build."""
    assert len(image)==231008 and sha256(image).hexdigest()==ALPHA36_R3_SHA
    parent=alpha35_reference(root)
    verify_pair35(parent,good,root)
    t,p,n=unpack_ap20(image)
    pt,pp,pn=unpack_ap20(parent)
    assert n==pn.replace(b'alpha.35',b'alpha.36R3')
    assert len(p)==277 and p[-2:]==[b'',b'']
    rows=list(walk_tokens(t))
    assert rows[:-2]==list(walk_tokens(pt))
    assert [(r['name'],r['signature']) for r in rows[-2:]]==[(name,sig) for name,sig,_ in NEW]
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return parent


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--diagnostic',action='store_true',help='isolated R2 diagnostic, no production replacement')
    p.add_argument("--r3",action="store_true",help="isolated padded R3 diagnostic")
    args=p.parse_args()
    image=build(args.vasm.resolve(),args.diagnostic,args.r3)
    assert build(args.vasm.resolve(),args.diagnostic,args.r3)==image
    print('M21_ALPHA36_R3_LINK_PASS' if args.r3 else 'M21_ALPHA36_R2_LINK_PASS' if args.diagnostic else 'M21_ALPHA36_PUBLIC_LINK_PASS',len(image),sha256(image).hexdigest())
