# AGA_NATIVE_MIN_CPU: MC68020
"""Execute the G6 private RGB24 routine against the independent host model."""
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from, iter_unpack
from random import Random

import capstone as cs
import unicorn as u
from unicorn import m68k_const as reg

from rgb24 import Context, CEND, END, append_after_wait, field, context, verify_merge
from rgb24_emit import emit, SIZE, HEADER
from native_cpu_policy import policy_errors

ROOT = Path(__file__).resolve().parents[3]
CTX = Context(0xc40, 0x11)
STACK, STOP = 0x700800, 0x701000
GUARD = b'\xf5'*16
FILL = b'\x76'*SIZE
TAIL = pack(">6H",1,20,0,*CEND)


def register(name):
    return getattr(reg, "UC_M68K_REG_"+name)


class CPU:
    def __init__(self, base, buf):
        self.base, self.buf = base, buf
        self.ok = self.refused = 0
        self.code = emit()
        dis = cs.Cs(cs.CS_ARCH_M68K, cs.CS_MODE_BIG_ENDIAN | cs.CS_MODE_M68K_020)
        ops = list(dis.disasm(self.code, base))
        assert sum(op.size for op in ops) == len(self.code)
        assert ops[-1].mnemonic == 'rts' and all(op.id for op in ops)
        cpu = self.cpu = u.Uc(u.UC_ARCH_M68K, u.UC_MODE_BIG_ENDIAN)
        cpu.ctl_set_cpu_model(reg.UC_CPU_M68K_M68020)
        cpu.mem_map(base & ~4095,4096)
        cpu.mem_write(base,self.code)
        cpu.mem_protect(base & ~4095,4096,u.UC_PROT_READ | u.UC_PROT_EXEC)
        cpu.mem_map(buf & ~4095,8192,u.UC_PROT_READ | u.UC_PROT_WRITE)
        cpu.mem_map(0x700000,8192)
        cpu.hook_add(u.UC_HOOK_MEM_WRITE | u.UC_HOOK_MEM_READ,self.access)

    def access(self, cpu, kind, address, size, value, arg):
        if STACK-28 <= address and address+size <= STACK+4:
            if kind == u.UC_MEM_WRITE:
                assert address+size <= STACK
            return
        assert self.buf <= address and address+size <= self.buf+SIZE, hex(address)
        if kind == u.UC_MEM_WRITE:
            self.writes.append((address-self.buf,size))

    def run(self, pen=0, rgb=0x123456, ctx=CTX, payload=TAIL, height=256,
            state=1, cursor=0, capacity=1024, count=None, address=None):
        cpu = self.cpu
        n = len(payload)//6
        ptr = self.buf+HEADER+len(payload)-6+cursor
        def header(total, pos):
            return pack(">HHI4H",total,capacity,pos,height,state,ctx.bpl3,ctx.bpl4)
        head = header(n if count is None else count,ptr)
        before = head+payload+FILL[len(head)+len(payload):]
        assert len(before) == SIZE
        expected = before
        if (state == 1 and capacity == 1024 and 0 < height <= 32767 and
                cursor in (0,6) and count is None and address is None):
            try:
                new = append_after_wait(payload,ctx,pen,rgb,height)
            except ValueError:
                pass
            else:
                expected = header(n+5,ptr+30)+new+before[HEADER+len(new):]
        cpu.mem_write(self.buf-16,GUARD+before+GUARD)
        cpu.mem_write(STACK,pack(">I",STOP))
        cpu.reg_write(register("SR"),0x2000)
        cpu.reg_write(register("A7"),STACK)
        saved = {"A0": self.buf if address is None else address,"D1":rgb & 0xffffffff}
        saved.update({f"D{i}":0xadbcc000+i for i in range(2,8)})
        saved.update({f"A{i}":0xcdef0000+i for i in range(1,7)})
        for name,val in saved.items():
            cpu.reg_write(register(name),val)
        cpu.reg_write(register("D0"),pen & 0xffffffff)
        self.writes = []
        cpu.emu_start(self.base,STOP,count=200)
        assert cpu.reg_read(register("PC")) == STOP and cpu.reg_read(register("A7")) == STACK+4
        for name,val in saved.items():
            assert cpu.reg_read(register(name)) == val, name
        rc = cpu.reg_read(register("D0"))
        assert rc == int(expected != before), (pen,rgb,ctx,rc,n,cursor)
        actual = bytes(cpu.mem_read(self.buf-16,SIZE+32))
        assert actual == GUARD+expected+GUARD, (pen,rgb,ctx,n,cursor)
        if not rc:
            assert not self.writes
            self.refused += 1
            return None
        self.ok += 1
        tail = HEADER+len(payload)-6
        assert self.writes[-2:] == [(4,4),(0,2)]
        assert all(tail <= offset and offset+size <= tail+36 for offset,size in self.writes[:-2])
        return actual[16+HEADER:16+HEADER+len(payload)+30]


def exercise(cpu):
    rng = Random(0x68020)
    for pen in range(256):
        # Every index both allowed and tested against split and shared Sprite banks.
        for b4 in (0 if pen >= 16 else 0x11, 0x11, 0x2f, 0xf2):
            for cursor in (0,6):
                cpu.run(pen,rng.getrandbits(24),Context(rng.getrandbits(16),b4),cursor=cursor)
    for banks in range(256):
        ctx = Context(0x6241,0xa500 | banks)
        for bank in (banks >> 4,banks & 15):
            assert cpu.run(16*bank+1,ctx=ctx) is None
            assert cpu.run(16*bank+15,ctx=ctx) is None
            assert cpu.run(16*bank+12,ctx=ctx)
    for component in (0,8,16):
        for val in range(256):
            cpu.run(32,val << component,Context(0xffff,0x11))
    for rgb in (0,0xfff,0x123456,0x1f3e5d,0xffffff):
        assert cpu.run(rgb=rgb)
    for bad in (dict(pen=-1),dict(pen=256),dict(rgb=-1),dict(rgb=1<<24),
                dict(address=0),dict(address=cpu.buf+1),dict(address=0xfffffffe),
                dict(height=0),dict(height=0x8000),dict(capacity=1023),dict(capacity=1025)):
        assert cpu.run(**bad) is None
    for key, values in [('state',(0,2,3,5,0xffff)),('count',(0,1,1024,65535)),
                        ('cursor',(-6,-1,1,2,4,8,12))]:
        for value in values:
            assert cpu.run(**{key:value}) is None
    for i in (0,1,6,7,8,9,10,11):
        bad = bytearray(TAIL)
        bad[i] ^= 1
        assert cpu.run(payload=bytes(bad)) is None
    for y in (0,255,256,287,288,65535):
        for x in (0,1,222,223,224,65535):
            for height in (256,288):
                out = cpu.run(payload=pack(">6H",1,y,x,*CEND),height=height)
                assert bool(out) == (y < height and x in (0,222))
    # Exercise full capacity and the spare entry, with both cursor conventions.
    for delta in (0,6):
        for n in (1017,1018,1019,1023,1024):
            prefix = pack(">HHH",0,384,0)*(n-2)
            assert bool(cpu.run(payload=prefix+TAIL,cursor=delta)) == (n <= 1018)
        payload = TAIL[-6:]
        for y in range(170):
            payload = payload[:-6]+pack(">6H",1,y,0,*CEND)
            payload = cpu.run(payload=payload,cursor=delta,rgb=y*0x010101)
        assert len(payload) == 1021*6
        assert cpu.run(payload=payload[:-6]+pack(">6H",1,170,0,*CEND),cursor=delta) is None
    raw = (ROOT/"docs/evidence/M19_S3A3_P9D_COPPER.BIN").read_bytes()
    assert sha256(raw).hexdigest() == "25a67d33924296c3a01522d3b0a9357d28be22e3841e946ea70fff375830bf38"
    for i in range(4):
        words = field(raw[4160*i+64:4160*(i+1)])
        ctx = context(words,len(words)-1)
        for rgb in (0x123456,0x1f3e5d):
            result = cpu.run(32,rgb,ctx)
            # Strip the CopIns opcode for a synthetic, contiguous hardware suffix.
            writes = [r<<16 | v for op,r,v in iter_unpack(">HHH",result[6:-6]) if op==0]
            assert len(writes)==5
            w = 0x9001fffe
            trial = [*words[:-1],w,*writes,END]
            verify_merge(pack(">"+str(len(trial))+"I",*trial),len(words)-1,w,ctx,32,rgb)
    print("G6 RGB24 MC68020 PASS",hex(cpu.base),cpu.ok,"accepted",cpu.refused,"refused")


if __name__ == "__main__":
    # The global path filter covers tools/ and src/ only. Apply its emitter
    # rules explicitly to the isolated tests/proto source as well.
    source = Path(__file__).with_name("rgb24_emit.py")
    errors = policy_errors("tools/"+source.name,source.read_text())
    assert not errors, errors
    digest = sha256(emit()).hexdigest()
    assert digest == "e622fd320228608ba073a916d84fe39f003b40e2c8e6b3670ac85b90b5e3017b"
    print("Private RGB24",len(emit()),"bytes",digest)
    for placement in ((0x10000,0x100100),(0x310062,0x500202)):
        exercise(CPU(*placement))
