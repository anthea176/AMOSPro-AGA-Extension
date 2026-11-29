#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2j public AP20, independent geometry oracle and S2i lifecycle."""
import argparse
import json
import os
from itertools import product
from pathlib import Path
from struct import pack, unpack_from
from compiler_relocation import GETP, RBSR, unpack_ap20
from build_m19_s2j_in_memory import APIS, build_s2j, protected
from test_m19_s2i_native_gate_a import Editor
from test_m19_s1p1c_amos_bank_commit import CODE
from test_m19_s2d_ext_prepare_cpu import plane
import test_m19_s2d_public_display_gate_a as display
from m19_s2i_agsp_edit import insert_blank
from m19_s2j_geometry import SCREEN, effective, geometry, limit, plane as raster

MODE, MLR, MTB = 196, 200, 204
GLOB = 736


class Geometry(Editor):
    def __init__(self, image, info, layout, width, version):
        super().__init__(image, info, layout, width, version)
        _, parts, _ = unpack_ap20(image)
        self.geom = {}
        for j, (name, sig) in enumerate(APIS):
            i = info['geometry_entries'][name]
            g, off = unpack_from('>HH', parts[i], 2)
            assert parts[i-1] == GETP and parts[i][:2] == RBSR
            assert g == info['sprite_group'] and off == info['geometry_at']+4*j
            if layout == 'runtime':
                pc = CODE-sum(map(len, parts[i:g]))
                raw = pack('>Hh', 0x6100, CODE-(pc+2))+parts[i][4:]
            else:
                pc = CODE-0x400+(12+j)*0x20
                raw = pack('>HIH', 0x4eb9, CODE, off)+b'\x4e\x75'
            self.uc.mem_write(pc, raw)
            self.geom[name] = pc

    def flip(self, n, mode):
        return self.invoke_any(self.geom['aga sprite flip'], mode, (n,))

    def limits(self, n, x, y, w, h):
        return self.invoke_any(self.geom['aga limit sprite'], h, (w, y, x, n))

    def rendered(self, ch, ident, x, y, mode, clip=SCREEN):
        r = self.record(ch)
        im = self.original(ch, ident)
        p = geometry(x, y, im.hotspot_x, im.hotspot_y,
                     im.width, im.height, mode, clip)
        assert self.get(r+MODE) == mode
        assert self.get(r+176) == (0x80000000 if p.status == 3 else
                                  (p.dx & 65535)<<16 | (p.dy & 65535))
        l,t,rr,b = p.clip
        assert self.get(r+MLR) == l<<16 | rr
        assert self.get(r+MTB) == t<<16 | b
        assert self.get(r+24) == 31 and self.get(r+104) == ident
        assert self.coords(self.get(r+96)) == (x, y, ident, ch//2)
        stride = im.width//8
        planes = [raster(plane(im,i), im.width, im.height, mode,
                         p.dx, p.dy, p.clip) for i in range(im.depth)]
        for part, offset in enumerate((52,56) if im.depth==4 else (52,)):
            ext = self.get(r+offset)
            data,w,h,att = self.ext[ext]
            assert (w,h,att) == (im.width,im.height,bool(part))
            assert self.get(display.FAST_TABLE+4*(ch+part)) == ext
            assert self.pointer(ch+part) == data
            assert (self.word(ext+6),self.word(ext+8)) == (p.x,p.y)
            want = b''.join(planes[2*part][row*stride:(row+1)*stride]+
                            planes[2*part+1][row*stride:(row+1)*stride]
                            for row in range(h))
            assert self.read(data+2*stride,len(want)) == want
            assert self.read(data+3,1)[0]>>7 == int(att)
            assert self.read(data+stride+1,1)[0]>>7 == int(att)
        if im.depth == 2:
            assert self.pointer(ch+1) == display.NEUTRAL
        self.owned()


def cases(image, info, layout):
    count = 0
    for w, version in product((16,32,64),(39,40)):
        m = Geometry(image,info,layout,w,version)
        for args in ((65,0,0,1,1),(-1,0,0,1,1),(0,0,0,0,1),
                     (0,0,0,-1,1),(0,2147483647,0,1,1),
                     (0,0,2147483647,1,1),(1,0,0,2,2)):
            assert m.limits(*args) == 0
            m.empty_wide(); count += 1
        assert m.limits(0,0,0,0,0) == 1
        assert m.flip(1,1) == 0
        m.empty_wide()
        gargs = (25,24,96,61)
        g = limit(*gargs)
        assert m.limits(0,*gargs) == 1
        root = m.root()
        assert m.get(root) == 0 and m.get(root+GLOB) == (0x80000000 | 25<<16 | 121)
        assert m.get(root+GLOB+4) == (24<<16 | 85)
        assert not m.ext
        m.owned()
        before = m.bank_bytes()
        assert m.insert(4096,w,1,2) == 1
        assert m.bank_bytes() == insert_blank(before,4096,w,1,2,registry_present=False)
        m.node = m.bynum(29)
        m.payload = m.bank_bytes()
        assert m.root() == root
        m.owned()
        assert m.sprite5(n=17,image=1,layer=1,x=50,y=50) == 1
        assert m.sprite5(n=42,image=7,layer=2,x=70,y=65) == 1
        m.rendered(2,1,50,50,0,g)
        m.rendered(4,7,70,65,0,g)
        assert m.insert(4095,w,1,2) == 0
        peer = m.peer(4)
        for mode in (1,2,3,0,1,0,1):
            assert m.flip(17,mode) == 1
            m.rendered(2,1,50,50,mode,g)
            assert m.peer(4) == peer
            count += 1
        allocs = m.ext_allocs, m.temp_tries
        assert m.flip(17,0) == 1 and m.flip(17,1) == 1
        assert (m.ext_allocs,m.temp_tries) == allocs
        m.rendered(2,1,50,50,1,g)
        iargs = (45,43,9,8)
        old = m.ext_events[:]
        assert m.limits(17,*iargs) == 1
        assert m.ext_events == old and m.peer(4) == peer
        m.rendered(2,1,50,50,1,g)
        both = effective(g,limit(*iargs))
        assert m.flip(17,1) == 1
        m.rendered(2,1,50,50,1,both)
        assert m.peer(4) == peer
        assert m.sprite5(n=17,image=2,layer=1,x=51,y=48) == 1
        m.rendered(2,2,51,48,1,both)
        assert m.limits(17,0,0,0,0) == 1
        assert m.limits(0,500,0,1,1) == 1
        m.rendered(2,2,51,48,1,both)
        m.rendered(4,7,70,65,0,g)
        assert m.flip(17,3) == 1
        m.rendered(2,2,51,48,3,(0,0,0,0))
        assert m.limits(0,0,0,0,0) == 1
        assert m.flip(17,3) == 1
        m.rendered(2,2,51,48,3)
        assert m.peer(4) == peer
        assert m.flip(17,4) == 0 and m.flip(17,-1) == 0
        m.erase()
        for mode in (2,1,3,0):
            assert m.flip(17,mode) == 1
            m.rendered(2,2,51,48,mode)
            count += 1
        assert m.limits(0,*gargs) == 1
        assert m.off(17) == 1 and m.off(42) == 1
        assert m.get(root) == 0 and m.root() == root
        m.owned()
        assert m.flip(17,1) == 0 and m.limits(17,*iargs) == 0
        assert m.limits(0,0,0,0,0) == 1
        m.empty_wide()
        for end in (False,True):
            m = Geometry(image,info,layout,w,version)
            assert m.limits(0,*gargs) == 1
            m.close(end=end)
            m.empty_wide()
            count += 1
        m = Geometry(image,info,layout,w,version)
        assert m.sprite5(n=17,image=7,layer=1,x=80,y=80) == 1
        old = m.peer(2)
        m.fail_temp_at = m.temp_tries+1
        assert m.flip(17,1) == 0
        assert m.peer(2) == old
        m.rendered(2,7,80,80,0)
        m.fail_temp_at = 0
        m.fail_ext_at = m.ext_allocs+2
        assert m.flip(17,3) == 0
        assert m.peer(2) == old
        m.rendered(2,7,80,80,0)
        m.fail_ext_at = 0
        assert m.limits(0,*gargs) == 1
        assert m.flip(17,1) == 1
        m.rendered(2,7,80,80,1,g)
        assert m.bankfree(29) == 1
        assert m.get(m.root()) == 0
        m.close()
        m.empty_wide()
        count += 14
    print('S2J_PUBLIC_MC68020_PASS',layout,count,flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--suite',required=True,choices=('runtime','compiled'))
    a = p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k] = str(a.historical)
    before = protected()
    image, info = build_s2j(a.vasm)
    print('S2J_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    cases(image,info,a.suite)
    assert protected() == before


if __name__ == '__main__':
    main()
