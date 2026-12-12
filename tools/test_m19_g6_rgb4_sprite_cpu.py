#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G6 CPU experiment. No installable output, no DMA, no OS claim.

Use the S2k disposable environment from m19-g6-rgb4-sprite.yml.
Two serialized machines exchange pinned snapshots. The sprite machine
runs the rebuilt group. The Copper machine runs the original G6 entries
with private On/Off adapters. No address below is valid outside this test.
"""
import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build_m19_g4_sprite_public_link as g
import build_m19_g5_bob_geometry_link as g5
from m19_g6_copper_capacity_source import build
from test_m19_g4_sprite_public_api_cpu import model_info
from struct import pack
from hashlib import sha256
from test_m19_g4_sprite_public_api_cpu import G4Public, GFX, VP
from test_m19_s3a2_public_pointer_gate_a import VIEW, LOF, CPR1
from compiler_relocation import unpack_ap20, repack_ap20
from ap20_v2_island_dispatch import pc16_displacements
from test_m19_g6_copper_capacity_cpu import Harness, pairs, route, LIST, COP, DATA, SCREEN
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import inspect,parse,token_role_issues

PIN = 0x15c000
BANDS = ((20,3840),(80,240),(140,15),(200,0))

def link(z, folder, asm, vasm):
    image = z['image']
    assert sha256(image).hexdigest() == '0b8a317b148ac190b17474dcc9f2be72d60802ae7abcdfaf04eee19830de30dc'
    tokens, groups, title = unpack_ap20(image)
    info = dict(z['info'])
    sg = info['sprite_group']
    assert sg == 202
    old = groups[sg]
    master = folder/z['master']
    def assemble():
        raw = g.assemble_bin(vasm,folder,master,'g6_cpu.bin')
        table = 16 + 4*len(info['source_symbols'])
        body = raw[:-table]
        assert body.endswith(g.SLOT)
        return DISPATCH_V2+body[:-8]+old[-8:], raw[-table:]
    original, marks = assemble()
    assert original == old
    # Byte-exact source reconstruction above pins the stack layout. Only
    # label continuations with no intervening display mutation in this model.
    # None = full validation, particularly after Get, Move, Change or WaitTOF.
    sites = {
        'PUBLIC': {
            'g6_check': ['public_return', None],
            's2d_pub_context_now': ['after_entry','after_pick','before_claim',None,'after_prepare'],
        },
        'EXT_HIDDEN_SHOW': {
            'g6_check': ['context_return'],
            's2d_c_hidden_refs': ['pre_hide',None,None,None,None],
            's2d_c_context': [None,'hidden_return'],
        },
        'EXT_FRAME': {
            's2d_c_context': ['refs_return'],
            's2d_x_current': ['before_move','before_exchange'],
            's2d_x_refs': ['stage_clear','commit'],
        },
    }
    for name,count in [('PUBLIC',2),('EXT_HIDDEN_SHOW',1),('EXT_FRAME',0)]:
        path = folder/('M19_S2D_'+name+'_MC68020.s')
        s = path.read_text()
        assert s.count('    tst.l 20(a0)\n') == count
        s = s.replace('    tst.l 20(a0)\n','    bsr.w g6_check\n')
        if name=='PUBLIC':
            assert s.count('    bsr.w s2d_pub_pick\n') == 1
            s = s.replace('    bsr.w s2d_pub_pick\n','    bsr.w g6_pick\n')
        for target,labels in sites[name].items():
            instruction='    bsr.w '+target+'\n'
            pieces=s.split(instruction)
            assert len(pieces)==len(labels)+1, (name,target)
            s=pieces[0]+''.join(instruction+('g6_'+label+':\n' if label else '')+tail
                                for label,tail in zip(labels,pieces[1:]))
        path.write_text(s)
    mix = folder/'M19_S2K_MIXED_PUBLIC_MC68020.s'
    marker = 's2k_mixed_bob_call:'
    assert mix.read_text().count(marker)==1
    mix.write_text(mix.read_text().replace(marker,
        f'G6_PIN equ ${PIN:x}\n'+asm.read_text()+'\n'+marker))
    unit, new_marks = assemble()
    delta = len(unit)-len(old)
    assert delta+sum(map(len,ADAPTERS.values()))<=2048
    assert marks==new_marks and 0<delta<=1536 and len(unit)<=65534
    updated = list(groups)
    updated[sg] = unit
    assert pc16_displacements(updated)==pc16_displacements(groups)
    info['g6_delta'] = delta
    info['mixed_site'] += delta
    info['sprite_unit_bytes'] += delta
    result = repack_ap20(image,tokens,updated,title)
    assert abs(len(result)-len(image)-delta)<=2 and len(result)-len(image)<=2048
    audit = inspect(parse(result))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    print('G6 private RAM',delta,len(result),sha256(result).hexdigest(),flush=True)
    return result,info

COUNT = PIN+32   # existing registry count mirrored by the two-VM driver
ADAPTERS = {}

def adapters(folder, asm, vasm):
    for name in ('on','off'):
        file=folder/(name+'.s')
        file.write_text(f'G6_COUNT equ {COUNT}\nG6_PIN equ {PIN}\nG6_VP equ {VP}\n'
                        f'G6_ON equ {int(name=="on")}\n'+asm.read_text())
        ADAPTERS[name]=g.assemble_bin(vasm,folder,file,name+'.bin')
    total=sum(map(len,ADAPTERS.values()))
    assert total <= 512
    print('Copper private wrappers',total,flush=True)

def copper(image, fail=None):
    tokens,groups,_=unpack_ap20(image)
    bodies={}
    for key,(_,expected) in pairs().items():
        group,pos=route(tokens,groups,key)
        assert groups[group][pos:pos+len(expected)]==expected
        bodies[key]=ADAPTERS.get(key,b'')+expected
    h=Harness(0x100000,bodies)
    h.call('clear')
    for line,rgb in BANDS:
        h.call('wait',line,0)
        h.call('move',384,rgb)
    h.call('end')
    h.mem.w32(COUNT,1)
    h.call('on',ok=0)
    assert not h.calls and not h.mem.r32(PIN)
    h.mem.w32(COUNT,0)
    h.fail=fail
    h.call('on',ok=int(fail is None))
    return h

def attach(m,h):
    m.put32(VIEW+8,0)
    m.put16(VIEW+16,0)
    m.put16(GFX+158,0)
    m.put16(CPR1+8,580)
    # Model OS palette and bitplane setup, never run DMA on these values.
    words=[0x2201fffe]
    for bank in range(8):
        for low in (0,512):
            words.append(0x01060000 | bank<<13 | low | 0xc40)
            words.extend(r<<16 for r in range(384,448,2))
    words.extend([0x010c0011,0x008e2c81,0x01000210,0x0104000c,0x01060c40])
    words.extend(r<<16 for r in [144,146,148,258,264,266,*range(224,256,2),484])
    words.append(0x01fc0003|m.word(GFX+446))
    for line,rgb in BANDS:
        words.extend([((line+44)<<24)|0x1fffe,0x01800000|rgb])
    m.uc.mem_write(LOF,pack('>567I',*words,0xfffffffe))
    # Poison the 13 spare entries reported by the real V40 descriptor.
    m.uc.mem_write(LOF+567*4,pack('>13I',*([0x00880000]*13)))
    for address,size in [(LIST,12),(COP,32),(DATA,6144)]:
        m.uc.mem_write(address,bytes(h.mem.r_block(address,size)))
    m.put32(VP+20,h.mem.r32(SCREEN+64))
    m.put32(VP+298,h.mem.r32(SCREEN+342))
    m.uc.mem_write(PIN,pack('>8I',h.mem.r32(PIN),LIST,COP,DATA,GFX,VIEW,CPR1,LOF))

def run(image,info,capture=None):
    G4Public.SOURCE_SYMBOLS=info['source_symbols']
    for layout,width,w,hgt in [('runtime',16,320,256),('compiled',32,352,288)]:
        m=G4Public(image,info,layout,width,40,'runtime' if layout=='runtime' else 'direct')
        m.screen_geometry(w,hgt,256)
        ptr=m.os_pointer()
        h=copper(image)
        try:
            attach(m,h)
            if layout=='runtime' and capture:
                import re
                data=capture.read_bytes()
                assert sha256(data).hexdigest()=='f7ca685bf858ede653ccf07a4bd712df4a7fbbb305c2108f2c4833a8ee9c6c26'
                rows=re.findall(r'(?m)^\s*\*?([0-9a-f]{8}): ([0-9a-f]{4}) ([0-9a-f]{4})',
                                data.decode().split('>o 2 300')[1])[:567]
                assert len(rows)==567
                for i,(address,reg,value) in enumerate(rows):
                    assert int(address,16)==0x69428+4*i
                    m.put32(LOF+4*i,int(reg+value,16))
                print('Replaying 567 captured instructions in CPU model',flush=True)
            m.trace_enabled=True
            rc=m.sprite5(n=17,image=1,layer=1,x=30,y=60)
            assert rc==1,(rc,m.native_trace[-8:],m.ext_events[-5:])
            m.published(2,1,30,60)
            assert m.get(m.cell)==m.named+56 and m.get(m.named+56)==1
            h.mem.w32(COUNT,m.get(m.named+56))
            h.call('off',ok=0)
            assert not h.calls and h.mem.r32(PIN)==VP and h.mem.r32(SCREEN+64)==LIST
            assert m.sprite5(n=17,image=2,layer=1,x=35,y=75)==1
            m.published(2,2,35,75)
            assert m.off(17)==1
            m.empty_wide()
            assert m.os_pointer()==ptr
            h.mem.w32(COUNT,0)
            h.call('off')
            assert not h.mem.r32(PIN)
            h.detached()
            print(layout,'PASS')
        finally:
            h.machine.cleanup()

def refusals(image,info):
    G4Public.SOURCE_SYMBOLS=info['source_symbols']
    m=G4Public(image,info,'runtime',16,40,'runtime')
    m.screen_geometry(320,256,256)
    ptr=m.os_pointer()
    h=copper(image)
    try:
        attach(m,h)
        bad=[(VP+20,0),(VP+20,0xdeadbeef),(VP+298,LIST|2),(LIST+4,0xdeadbeef),
             (COP+12,0xdeadbeef),(COP+16,DATA+48),(COP+28,8<<16|1024),
             (DATA+6,0x000001a2),(DATA+48,0),(GFX+50,0xdeadbeef),
             (VIEW+8,1),(CPR1+4,0xdeadbeef),(CPR1+8,566<<16),
             (CPR1+8,8193<<16),
             (LOF+8,0x00880000),(LOF+529*4,0x010c0022),
             (LOF+533*4,0x01060e40),(LOF+558*4,0x4001ffff),
             (LOF+559*4,0x01a20f00),(LOF+561*4,0x01800001),
             (LOF+566*4,0)]
        for addr,value in bad:
            old=m.get(addr)
            assert old!=value
            m.put32(addr,value)
            assert m.sprite5(n=17,image=1,layer=1)!=1,hex(addr)
            assert m.os_pointer()==ptr and m.get(addr)==value and not m.ext
            m.put32(addr,old)
        m.put16(CPR1+8,567)  # Original compact fixture must still work.
        assert m.sprite5(n=17,image=7,layer=1)!=1 and not m.ext
        assert m.sprite5(n=17,image=10,layer=1)!=1 and not m.ext
        assert m.sprite5(n=17,image=1,layer=1)==1
        assert m.sprite5(n=42,image=3,layer=2)!=1
        before=m.read(m.record(2),228)
        m.put32(GFX+50,LOF+4)
        assert m.sprite5(n=17,image=2,layer=1)!=1
        assert before==m.read(m.record(2),228)
        m.put32(GFX+50,LOF)
        assert m.off(17)==1 and m.os_pointer()==ptr
        h.call('off')
        h.detached()
        print('21 list faults, attached/width, second sprite, drift PASS',flush=True)
    finally:
        h.machine.cleanup()
    for failure in ('make','rethink'):
        h=copper(image,failure)
        try:
            attach(m,h)
            assert m.sprite5(n=17,image=1,layer=1)!=1 and not m.ext
            h.fail=None
            h.call('off')
            h.detached()
        finally:
            h.machine.cleanup()
    plain=G4Public(image,info,'runtime',16,40,'runtime')
    plain.screen_geometry(320,256,256)
    assert plain.sprite5(n=17,image=1,layer=1)==1
    assert plain.sprite5(n=42,image=3,layer=2)==1
    assert plain.off(17)==plain.off(42)==1
    plain.empty_wide()
    print('On failures and ordinary two-sprite path PASS',flush=True)

def same_address_faults(image, info):
    """Corrupt the last palette MOVE without changing any list pointer."""
    from unicorn import UC_HOOK_MEM_READ

    class Fault(G4Public):
        armed = None
        fired = False

        def on_code(self, uc, address, size, user):
            super().on_code(uc,address,size,user)
            if self.armed == address and not self.fired:
                self.fired = True
                self.put32(LOF+528*4,0x01be1000)

    Fault.SOURCE_SYMBOLS=info['source_symbols']
    for vector in (930,426,1026,270):
        m=Fault(image,info,'runtime',16,40,'runtime')
        m.screen_geometry(320,256,256)
        ptr=m.os_pointer()
        h=copper(image)
        try:
            attach(m,h)
            if vector!=930:
                assert m.sprite5(n=17,image=1,layer=1)==1
            sampled=[]
            addr=LOF+528*4
            m.uc.hook_add(UC_HOOK_MEM_READ,
                          lambda uc,t,a,n,v,u: sampled.append(m.fired),
                          begin=addr,end=addr)
            m.armed=GFX-vector
            frame=2 if vector in (270,1026) else 1
            rc=m.sprite5(n=17,image=frame,layer=1,x=45,y=70)
            assert m.fired and True in sampled and rc!=1, (vector,rc,sampled)
            assert m.get(GFX+50)==LOF and m.os_pointer()==ptr
            print('In-place palette corruption rejected',vector,flush=True)
        finally:
            h.machine.cleanup()


def profile(image,info):
    """Count palette/CEND reads and added instructions, not CPU cycles."""
    from unicorn import UC_HOOK_MEM_READ, UC_HOOK_CODE
    from test_m19_g4_sprite_public_api_cpu import CODE
    G4Public.SOURCE_SYMBOLS=info['source_symbols']
    for layer in (1,2,3):
        m=G4Public(image,info,'runtime',16,40,'runtime')
        m.screen_geometry(320,256,256)
        ptr=m.os_pointer()
        h=copper(image)
        try:
            attach(m,h)
            reads=[]
            m.uc.hook_add(UC_HOOK_MEM_READ,
                          lambda uc,t,a,n,v,u: reads.append(a),begin=LOF,end=LOF+580*4-1)
            # The prototype is inserted immediately before the final
            # Sprite->Bob relay. Keep its range separate from native OS calls.
            first=CODE+info['mixed_site']-info['g6_delta']
            instructions=[]
            m.uc.hook_add(UC_HOOK_CODE,lambda uc,a,n,u: instructions.append(a),
                          begin=first,end=CODE+info['mixed_site']-1)
            totals=[]
            counts=[]
            for ident,x in ((layer*2-1,30),(layer*2-1,35),(layer*2,40)):
                reads.clear()
                instructions.clear()
                assert m.sprite5(n=17,image=ident,layer=layer,x=x,y=60)==1
                totals.append(len(instructions))
                assert reads and max(reads)<LOF+567*4, 'read past CEND'
                counts.append((reads.count(LOF+8),reads.count(LOF+566*4)))
                m.published(2*layer,ident,x,60)
            assert all(0<n<limit for n,limit in zip(totals,(36661,16284,52923))),totals
            print('Guard instructions show/move/change',totals,flush=True)
            assert counts==[(5,9),(2,4),(7,13)],counts
            print('Channel',2*layer,'full/end show/move/change',counts,flush=True)
            assert m.off(17)==1 and m.os_pointer()==ptr
            m.empty_wide()
            h.call('off')
            h.detached()
        finally:
            h.machine.cleanup()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', type=Path, required=True)
    parser.add_argument('--reference-alpha14', type=Path, required=True)
    parser.add_argument('--capture', type=Path, help='optional original four-band log')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Assertions required')
    vasm = args.vasm.resolve()
    ref = args.reference_alpha14.resolve()
    native = Path(__file__).resolve().parents[1]/'src/native/m19_g6'
    z = {}
    original = g.assemble_bin
    with TemporaryDirectory(prefix='g6_rgb4_cpu_') as temporary:
        folder = Path(temporary)/'source'

        def capture(*a, **kw):
            image, report = g.build(*a, **kw)
            z.update(report=report, p11=image)
            return image, report

        def observe(v, work, master, name, *a, **kw):
            if name == 'g4_sprite.bin':
                shutil.copytree(work, folder)
                z['master'] = master.name
            return original(v, work, master, name, *a, **kw)

        with patch.object(g,'assemble_bin',observe), patch.object(g5,'build_p11',capture):
            z['image'] = build(vasm,ref)
        z['info'] = model_info(z['p11'],z['report'],vasm,ref)
        adapters(folder,native/'G6_COPPER_ADAPTER_MC68020.s',vasm)
        pair = link(z,folder,native/'G6_RGB4_SPRITE_MC68020.s',vasm)
        refusals(*pair)
        run(*pair,capture=args.capture)
        profile(*pair)
        same_address_faults(*pair)


if __name__ == '__main__':
    main()
