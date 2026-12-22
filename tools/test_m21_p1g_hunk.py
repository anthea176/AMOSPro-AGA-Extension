#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Run the relocated P1g CLI on a mocked V40 OS. No chipset/DMA proof."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

import test_m21_p1b_native_cpu as b
import test_m21_p1c_native_cpu as c
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

def validate_p1g(blob):
    assert sha256(blob).hexdigest() == "5d130b76458c97df213f076601f8762eec6aea0f9c54e364e15fc8411d26b534"
    assert blob[:4]==b"\x00\x00\x03\xf3", "HUNK_HEADER absent"
    assert b"\x00\x00\x03\xf2" in blob, "HUNK_END absent"
    assert 5500<len(blob)<65536,("unexpected HUNK size",len(blob))
    for token in (
        b"M21G44 4+4 qualification CM256 MODE=$00000440",
        b"VISUAL PF1 blue columns / PF2 warm bands",
        b"PALETTE READBACK=$",
        b"MEM CYCLE=$",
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


b.OS_VECTORS.update({
    c.EXEC-552:"openlib", c.EXEC-414:"closelib", c.EXEC-534:"chip",
    c.EXEC-216:"avail", DOS-60:"output", DOS-48:"write", DOS-198:"delay", b.GFX-732:"next",
    b.GFX-708:"video", b.GFX-882:"rgb",
})


class Cli(c.Machine):
    binary_b = None
    data_image = None

    def __init__(self, *, count=256, fail_set=False, priority=True, bad_readback=False):
        super().__init__(depth1=4, depth2=4, mode=0)
        self.config = b.Config(0,320,200,4,352,224,4)
        self.modeid_in_db = 0x440 if priority else 0x400
        self.display_flags = 0x001ceae6 if priority else 0x001ceae2
        self.uc.mem_write(DATA, self.data_image)
        self.uc.mem_write(b.GFX+236, b"\x1f")
        self.memput(VP+4, CM)
        self.uc.mem_write(CM+2, pack(">H", count))
        self.count, self.fail_set = count, fail_set
        self.bad_readback = bad_readback
        self.frame = 0
        self.static = 0
        self.samples = []
        self.hold_expected = False
        self.held = False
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
        elif name == "avail":
            assert not self.screen_alive and not self.bitmap_alive
            flag = self.reg(D[1])
            assert flag in (2,4)
            self.samples.append(flag)
            result = 0x180000 if flag == 2 else 0x400000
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
            assert not self.screen_alive and not self.bitmap_alive
            self.screen_alive = True
            self.colors = []
            self.frame = 0
            self.uc.mem_write(VP+32,pack(">H",0))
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
                first, second, full = self.raw
                if full and self.bad_readback:
                    first = 8
                uc.mem_write(a1,pack(">6I",0x8000002a,first,0x8000002b,second,0x80000038,0xffffffff if full else 0))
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
            table = [bytes(uc.mem_read(a1+4+12*i,12)) for i in range(16)]
            assert len(set(table)) == 16
        elif name == "delay":
            if self.hold_expected and self.reg(D[1]) == 50:
                assert b"UNSAFE RETIRE" in self.log
                assert self.screen_alive and self.bitmap_alive and len(self.libs)==3
                assert "free" not in self.events and "closelib" not in self.events
                self.held = True
                uc.emu_stop()
                return
            assert self.reg(D[1]) == 100, ("unexpected unsafe retirement",self.log)
            self.check_frame(0)
            for i in range(16):
                assert self.read_pen(0,i*8,0) == i
                assert self.read_pen(1,0,i*8) == i
            self.static += 1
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
                self.check_frame(self.frame)
                self.frame += 1
            return super().os_call(uc,address,size,user)
        self.events.append(name)
        self.set(D[0],result)
        self.set(D[1],0xdeadbeef)
        self.set(A[0],0xbad000)
        self.set(A[1],0xbad100)

    def read_pen(self, pf, x, y):
        _,base,stride,_ = PLANES[pf]
        addr=base+y*stride+x//8
        return sum(((self.uc.mem_read(addr+0x4000*i,1)[0] >>
                     (7-x%8)) & 1) << i for i in range(4))

    def check_frame(self, frame):
        # Independent local pen and composition oracles for every frame.
        for x,y in ((0,0),(0,8),(0,64),(0,120),(56,16),(319,199),(127,127),(128,128)):
            p1,p2=(self.read_pen(pf,x,y) for pf in (0,1))
            bg=((x+frame)//8)%16
            fg=((y+frame)//8)%16
            assert (p1,p2)==(bg,fg), (frame,x,y,p1,p2,bg,fg)
            visible=self.raw[0]+p2 if p2 else self.raw[1]+p1
            assert visible==(16+fg if fg else bg)

    def execute_hold(self):
        self.hold_expected = True
        self.fail_close_once = True
        self.set(UC_M68K_REG_SR,0)
        self.set(A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        self.uc.emu_start(b.CODE,b.STOP,timeout=45000000)
        assert self.held and b"CLEAN:" not in self.log
        assert self.events.count("close")==1 and self.events.count("free")==0
        assert self.samples == [2,4]  # baseline only, no false post-close sample

    def execute(self, expected):
        self.set(UC_M68K_REG_SR,0)
        self.set(A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        for i,reg in enumerate(D[2:]+A[2:7]):
            self.set(reg,0x98760000+i)
        self.uc.emu_start(b.CODE,b.STOP,timeout=45000000)
        assert self.reg(UC_M68K_REG_PC)==b.STOP and self.reg(A[7])==b.STACK+4
        for i,reg in enumerate(D[2:]+A[2:7]):
            assert self.reg(reg)==0x98760000+i
        assert self.reg(D[0]) == expected and not self.libs, self.log
        if expected == 5:
            assert "open" not in self.events
            return
        cycles = 2 if expected == 0 else 1
        assert self.events.count("free")==cycles and self.events.count("close")==cycles
        assert self.samples == [2,4,2,4]*cycles
        assert self.log.count(b"MEM CYCLE=$") == 2*cycles
        assert self.log.count(b"CLEAN:") == cycles
        for i,event in enumerate(self.events):
            if event == "close":
                assert self.events[i+1:i+3] == ["wait","free"]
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
                assert b"REASON=$00000004" in self.log or b"PALETTE READBACK=$00000000" in self.log
            else:
                assert self.waits==0 and b"PALETTE REFUSED" in self.log
        else:
            assert self.waits==260 and self.log.count(b"M21G FRAMES=$00000080")==2
            assert self.static == 2
            assert self.log.count(b"PALETTE READBACK=$00000001")==2
            assert b"CM COUNT=$00000100" in self.log


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--p1g",required=True,type=Path)
    args=p.parse_args()
    blob=args.p1g.read_bytes()
    validate_p1g(blob)
    Cli.binary_b, Cli.data_image = relocate(blob)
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
    Cli(bad_readback=True).execute(10)
    Cli().execute_hold()
    print(f"M21_P1G_HUNK_PASS bytes={len(blob)} sha256={sha256(blob).hexdigest()}")
    print("M21_P1G_RELOCATED_MC68020_PASS 2x128 frames + 2 static screens + 4 detach waits, 6 clean refusals + CloseScreen refusal retains ownership, OS mocked")


if __name__=="__main__":
    main()
