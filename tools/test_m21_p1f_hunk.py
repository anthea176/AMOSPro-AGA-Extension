#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Run the relocated P1f CLI on a mocked V40 OS. No chipset/DMA proof."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

import test_m21_p1b_native_cpu as b
import test_m21_p1c_native_cpu as c
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

p=argparse.ArgumentParser()
p.add_argument("--p1f",required=True,type=Path)
args=p.parse_args()
blob=args.p1f.read_bytes()
assert blob[:4]==b"\x00\x00\x03\xf3", "HUNK_HEADER absent"
assert b"\x00\x00\x03\xf2" in blob, "HUNK_END absent"
assert 5500<len(blob)<65536,("unexpected HUNK size",len(blob))
for token in (
    b"M21F44 4+4 scrolling PF1 X / PF2 Y",
    b"R2 CM256 MODE=$00000440",
    b"VISUAL PF1 X / PF2 Y",
    b"PF2 PEN0 HOLES",
    b"AGA CHIPREV=$",
    b"NEED ALICE+LISA=$0000000C",
    b"PALETTE REFUSED",
    b"UNSAFE RETIRE",
    b"CLEAN:",
):
    assert token in blob,("missing diagnostic",token)

# VASM -Fhunkexe -nosym produces CODE, compact relocations to DATA, DATA.
# Keep the sections far apart so missed absolute references cannot work.
DATA, DOS, CM = 0x300000, 0x28000, 0x60000
VP = b.SCREEN + 44
A, D = b.A, b.D
PLANES = ((b.BMP1, 0x800000, 40, 200), (b.BMP2, 0x880000, 44, 224))


def relocate(image):
    header = unpack_from(">9I", image)
    assert header[:5] == (0x3f3, 0, 2, 0, 1)
    assert header[7:] == (0x3e9, header[5])
    pos = 36 + 4*header[5]
    code = bytearray(image[36:pos])
    kind, count, target = unpack_from(">IHH", image, pos)
    assert (kind, target) == (0x3f7, 1) and count
    pos += 8
    for offset in unpack_from(f">{count}H", image, pos):
        addend, = unpack_from(">I", code, offset)
        assert addend < header[6]*4
        code[offset:offset+4] = pack(">I", DATA+addend)
    pos += count*2
    assert unpack_from(">H", image, pos) == (0,)
    pos = (pos+2+3) & ~3  # zero terminator, then align to a longword
    assert unpack_from(">3I", image, pos) == (0x3f2, 0x3ea, header[6])
    data = image[pos+12:-4]
    assert len(data) == 4*header[6] and image[-4:] == pack(">I", 0x3f2)
    return bytes(code), data


CODE_IMAGE, DATA_IMAGE = relocate(blob)
b.OS_VECTORS.update({
    c.EXEC-552:"openlib", c.EXEC-414:"closelib", c.EXEC-534:"chip",
    DOS-60:"output", DOS-48:"write", DOS-198:"delay", b.GFX-732:"next",
    b.GFX-708:"video", b.GFX-882:"rgb",
})


class Cli(c.Machine):
    binary_b = CODE_IMAGE

    def __init__(self, *, count=256, fail_set=False, priority=True):
        super().__init__(depth1=4, depth2=4, mode=0)
        self.config = b.Config(0,320,200,4,352,224,4)
        self.modeid_in_db = 0x440 if priority else 0x400
        self.display_flags = 0x001ceae6 if priority else 0x001ceae2
        self.uc.mem_write(DATA, DATA_IMAGE)
        self.uc.mem_write(b.GFX+236, b"\x1f")
        self.memput(VP+4, CM)
        self.uc.mem_write(CM+2, pack(">H", count))
        self.count, self.fail_set = count, fail_set
        self.set_hide_on_rethink = True
        self.raw = (8,0,False)
        self.log = bytearray()
        self.libs = []
        self.colors = []
        for bm, base, stride, rows in PLANES:
            for i in range(4):
                addr = base + i*0x4000
                self.memput(bm+8+4*i, addr)
                self.uc.mem_write(addr-1, b"\xcc"+b"\xee"*(stride*rows)+b"\xcc")

    def os_call(self, uc, address, size, user):
        name = b.OS_VECTORS.get(address)
        if not name:
            return
        a0, a1 = self.reg(A[0]), self.reg(A[1])
        result = 0
        if name == "openlib":
            lib = bytes(uc.mem_read(a1,32)).split(b"\0")[0]
            result = {b"dos.library":DOS, b"graphics.library":b.GFX,
                      b"intuition.library":b.INTUI}[lib]
            self.libs.append(result)
        elif name == "closelib":
            assert self.libs.pop() == a1 and not (self.bitmap_alive or self.screen_alive)
        elif name == "output":
            result = 1
        elif name == "write":
            result = self.reg(D[3])
            self.log.extend(uc.mem_read(self.reg(D[2]),result))
        elif name == "next":
            result = self.modeid_in_db if self.reg(D[0]) == 0xffffffff else -1
        elif name == "open":
            assert self.reg(A[6]) == b.INTUI and a0 == 0
            tags = {self.read(a1+i):self.read(a1+i+4) for i in range(0,64,8)}
            assert self.read(a1+64) == 0
            assert tags == {0x80000023:320,0x80000024:200,0x80000025:4,
                            0x80000032:0,0x80000028:tags[0x80000028],
                            0x80000038:1,0x8000003b:1,0x8000003c:256}
            self.screen_alive = True
            result = b.SCREEN
        elif name == "attr" and a0 == b.BMP1:
            result = {0:200,4:4,8:320,12:10}[self.reg(D[1])]
        elif name == "chip":
            assert any(base+i*0x4000 <= a1 < base+i*0x4000+stride*rows
                       for _,base,stride,rows in PLANES for i in range(4))
            result = 2
        elif name == "video":
            assert self.count >= 256 and a0 == CM and self.screen_alive
            tags = tuple(self.read(a1+i) for i in range(0,32,8))
            if tags == (0x80000026,0x80000027,0x80000039,0):
                uc.mem_write(a1,pack(">6I",0x8000002a,8,0x8000002b,0,0x80000038,0))
            else:
                assert tags[:2] == (0x8000002a,0x8000002b) and tags[3] == 0
                assert tags[2] in (0x80000038,0x8000003a)
                self.raw = (self.read(a1+4),self.read(a1+12),tags[2]==0x80000038)
                if self.fail_set and self.raw[2]:
                    result = 1  # nonzero after changing the map requires rollback
        elif name == "rgb":
            assert a0 == VP and self.vpmodes() & 0x440 == 0x440
            assert self.read(a1+196) == 0
            self.colors.append(self.read(a1))
        elif name == "delay":
            raise AssertionError(("unexpected unsafe retirement",self.log))
        else:
            if name == "make":
                if self.read(b.RAS1):
                    assert self.raw == (16,0,True) and self.vpmodes() & 0x440 == 0x440
                    assert self.read(self.read(b.RAS1)+4) == b.BMP2
                else:
                    assert self.vpmodes() & 0x440 == 0
                    if self.colors:
                        assert self.raw == (8,0,False)
            if name == "close":
                if "make" in self.events:
                    assert self.vpmodes() & 0x2440 == 0x2000
                assert self.read(b.RAS1) == 0 and self.raw == (8,0,False)
            if name == "tof" and self.read(b.RAS1):
                assert self.colors == [0x100000,0x100010]
                self.check_frame(self.waits)
            return super().os_call(uc,address,size,user)
        self.events.append(name)
        self.set(D[0],result)
        self.set(D[1],0xdeadbeef)
        self.set(A[0],0xbad000)
        self.set(A[1],0xbad100)

    def check_frame(self, frame):
        # PF2 over PF1, including the transparent band and its boundaries.
        for x,y in ((0,0),(0,16),(0,32),(0,48),(56,16),(319,199)):
            pens = []
            for _,base,stride,_ in PLANES:
                addr = base+y*stride+x//8
                pens.append(sum(((self.uc.mem_read(addr+0x4000*i,1)[0] >>
                                  (7-x%8)) & 1) << i for i in range(4)))
            visible = self.raw[0]+pens[1] if pens[1] else self.raw[1]+pens[0]
            bg = (1,3,7,15,14,12,8,0)[((x+frame)//8)%8]
            assert visible == (bg,21,26,31)[((y+frame)//16)%4]

    def execute(self, expected):
        self.set(UC_M68K_REG_SR,0)
        self.set(A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        for i,reg in enumerate(D[2:]+A[2:7]):
            self.set(reg,0x98760000+i)
        self.uc.emu_start(b.CODE,b.STOP,timeout=15000000)
        assert self.reg(UC_M68K_REG_PC)==b.STOP and self.reg(A[7])==b.STACK+4
        for i,reg in enumerate(D[2:]+A[2:7]):
            assert self.reg(reg)==0x98760000+i
        assert self.reg(D[0]) == expected and not self.libs, self.log
        if expected == 5:
            assert "open" not in self.events
            return
        assert self.events.count("free")==1 and self.events.count("close")==1
        assert self.events.index("close") < self.events.index("wait") < self.events.index("free")
        assert b"CLEAN:" in self.log
        for _,base,stride,rows in PLANES:
            for plane in range(4):
                addr = base + plane*0x4000
                assert self.uc.mem_read(addr-1,1) == self.uc.mem_read(addr+stride*rows,1) == b"\xcc"
                for y in range(rows):
                    used = 40 if y<200 else 0
                    assert self.uc.mem_read(addr+y*stride+used,stride-used)==b"\xee"*(stride-used)
        if expected:
            assert not self.colors
            if "make" in self.events:
                assert self.waits==2 and self.events.count("make")==2
                assert b"REASON=$00000004" in self.log
            else:
                assert self.waits==0 and b"PALETTE REFUSED" in self.log
        else:
            assert self.waits==194 and b"M21F FRAMES=$000000C0" in self.log
            assert b"CM COUNT=$00000100" in self.log


Cli().execute(0)
Cli(priority=False).execute(5)
missing_flag = Cli()
missing_flag.display_flags = 0x001ceae2
missing_flag.execute(5)
rollback = Cli()
rollback.make_fail = 1
rollback.execute(10)
Cli(count=32).execute(10)
Cli(fail_set=True).execute(10)
print(f"M21_P1F_HUNK_PASS bytes={len(blob)} sha256={sha256(blob).hexdigest()}")
print("M21_P1F_RELOCATED_MC68020_PASS 192 frames + 2 detach waits, 5 refusals, OS mocked")
