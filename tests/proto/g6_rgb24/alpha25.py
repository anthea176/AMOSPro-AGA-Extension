# AGA_NATIVE_MIN_CPU: MC68020
"""Reconstruct the diagnostic parent, then relink only the two alpha.23 guards."""
from hashlib import sha256
from unittest.mock import patch
import alpha23 as a
import alpha24
from bench24 import SHA24


def build(vasm,ref,twenty,active22,active23,active24,work):
    g=a.parent.base.g
    assemble=g.assemble_bin
    masters=[]

    def observe(v,folder,master,name,*args,**kw):
        if name=='rgb_sprite.bin':
            masters.append(master)
        return assemble(v,folder,master,name,*args,**kw)

    with patch.object(g,'assemble_bin',observe):
        diagnostic,previous=alpha24.build(vasm,ref,twenty,active22,active23,work)
    assert diagnostic==active24 and sha256(diagnostic).hexdigest()==SHA24
    tok,parts,title=a.unpack_ap20(active23)
    assert sha256(active23).hexdigest()==alpha24.SHA23
    links=a.pc16_displacements(parts)
    pin=a.parent.base.PIN_AT

    def correct(path):
        old='    cmpi.l #$ffdffffe,(a5)+\n    bne.w rgb_invalid\n'
        src=a.parent._replace_once(path.read_text(encoding='ascii'),old,a.source('wrap25.s'))
        path.write_text(src,encoding='ascii')

    # Use the retained non-diagnostic master, with all entry offsets pinned.
    core=work/'rgb_core.s'
    before=assemble(vasm,work,core,'before25.bin')
    assert before[:-24]==parts[a.CORE][pin:]
    correct(core)
    after=assemble(vasm,work,core,'after25.bin')
    assert after[-24:]==before[-24:] and len(after)==len(before)+10
    parts[a.CORE]=parts[a.CORE][:pin]+after[:-24]
    assert parts[a.CORE][pin:pin+44]==bytes(44)
    assert parts[a.CORE][pin+44:pin+56].hex()=='48e7c0e245faffce4aaafd3c'

    master=masters[-1]
    folder=master.parent
    def sprite():
        raw=assemble(vasm,folder,master,'sprite25.bin')
        table=16+4*len(previous['source_symbols'])
        body=raw[:-table]
        assert body.endswith(g.SLOT)
        return a.DISPATCH_V2+body[:-8]+parts[a.SPRITE][-8:],raw[-table:]
    original,marks=sprite()
    assert original==parts[a.SPRITE]
    correct(folder/'M19_S2K_MIXED_PUBLIC_MC68020.s')
    revised,positions=sprite()
    assert marks==positions and len(revised)==len(original)+10
    parts[a.SPRITE]=revised
    assert a.pc16_displacements(parts)==links and max(map(len,parts))<=a.MAX_UNIT_BYTES
    info=dict(previous,unit142=len(parts[a.CORE]))
    for key in ('mixed_site','sprite_unit_bytes','g6_delta'):
        info[key]+=10
    info['lifecycle_pc16']=[info['unit142']-site-2 for site in info['lifecycle_sites']]
    assert all(0<x<32766 and not x%2 for x in info['lifecycle_pc16'])
    assert title.count(b'alpha.23')==2
    title=title.replace(b'alpha.23',b'alpha.25')
    image=a.repack_ap20(active23,tok,parts,title)
    assert a.unpack_ap20(image)==(tok,parts,title)
    audit=a.inspect(a.parse(image))
    assert not audit['issues'] and not a.token_role_issues(audit['tokens'])
    print('G6_ALPHA25_IMAGE',len(image),sha256(image).hexdigest(),
          'CORE',len(parts[a.CORE]),'Sprite',len(revised),flush=True)
    return image,info,previous
