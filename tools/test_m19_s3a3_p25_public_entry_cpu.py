#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P25: run exact P24 public MODE/Open 68k, CORE reader, and return ABI on M68020.

The 239100-byte in-memory P24 image is source-built with historical VASM,
its 254 AP20 units and SHA256 are authenticated. The actual 100-byte MODE
source is mapped untouched, along with CORE (65534 bytes) and both function
stubs (RBSR + RTS). We emulate AMOS RBSR's BSR-and-RTS transfer only;
the existing native Select, Cursor and Open CORE services are mocked.
The CORE read-only root accessor executes with real MC68020 instructions.

This is NOT AMOS Runtime, AMOS Compiler, OS Intuition, Copper DMA adoption
or stream-retirement proof. P24 remains noninstallable and RC1 unproved.
"""
from pathlib import Path
from struct import pack,unpack_from
from hashlib import sha256
import argparse,json

from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,RBSR,GETP
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from audit_ap20 import walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
import build_m19_s3a3_p24_pc16_mode_ap20_in_memory as p24

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STACK=0x480000
STOP=0x50000
IMAGE_SHA="1435610c28207c268bda09b49527dc76aee5aae35ee5d50c31d4ef0066a6886b"
RTS=bytes.fromhex("4e75")
BLOCK=0x600000


def native_offsets(image,report,meta):
    tok,parts,title=unpack_ap20(image)
    assert sha256(image).hexdigest()==IMAGE_SHA==report["p24_image_sha256"]
    assert report["p24_entries"]==len(parts)==254
    core_group=report["p24_original_core_group"]
    mode_group=report["p24_mode_group"]
    assert mode_group==146 and core_group==147
    assert report["p24_original_life_group"]==148
    assert report["p24_original_sprite_group"]==199
    assert report["p24_mode_group_rbsr_to_core_safe"]
    core=parts[core_group]
    mode=parts[mode_group]
    d=len(DISPATCH_V2)
    assert len(core)==MAX_UNIT_BYTES and core.startswith(DISPATCH_V2)
    assert mode.startswith(DISPATCH_V2)
    assert len(mode)==d+report["p24_source_mode_bytes"]==d+100
    rows=list(walk_tokens(tok))
    exact={
        "selector":("aga sprite exclusive",report["p24_public_exclusive_entry"]),
        "open":("aga screen open",report["p24_public_open_entry"]),
    }
    entry={}
    pos=report["p24_mode_labels"]
    for role,(name,at) in exact.items():
        row=next(row for row in rows if row["name"]==name)
        assert row["function"]==at and row["instruction"]==1
        assert parts[at-1]==GETP
        p=parts[at]
        assert p[:2]==RBSR and p[6:]==RTS
        grp,off=unpack_from(">HH",p,2)
        assert grp==mode_group and off%2==0 and 0<=off<len(mode)-d
        label="s3xp_select" if role=="selector" else "s3xp_open"
        assert off==pos[label]
        entry[role]=(at,off)

    old_relay={}
    mode_sites=[]
    for name in ("select","cursor","open","cell"):
        at=d+pos["s3xp_old_"+name]
        stub=mode[at:at+8]
        assert stub[:2]==RBSR and stub[6:]==RTS
        grp,off=unpack_from(">HH",stub,2)
        assert grp==core_group and not off&1
        assert d+off<len(core)
        old_relay[name]=(at,off)
        mode_sites.append(at)
    internal=p24.internal_pc16(parts,{mode_group:mode_sites})
    assert len(internal)==4 and all(rec[2]==core_group for rec in internal)
    assert max(abs(rec[3]) for rec in internal)<32766
    assert old_relay["select"][1]+d==meta["session_labels"]["s3x_select"]
    assert old_relay["cursor"][1]+d==meta["session_labels"]["s3x_cursor_mode"]
    assert old_relay["open"][1]+d==report["p24_hook_target"]==64276
    assert core[report["p24_hook_target"]:report["p24_hook_target"]+2]==bytes.fromhex("48e7")
    cell=meta["session_labels"]["p2f_root"]
    accessor=len(core)-6
    assert old_relay["cell"][1]+d==accessor
    assert core[accessor:accessor+2]==bytes.fromhex("203a")
    assert core[accessor+4:accessor+6]==RTS
    displacement=unpack_from(">h",core,accessor+2)[0]
    assert accessor+2+displacement==cell
    assert len(pc16_displacements(parts))>=10
    return parts,dict(
        selector_entry=entry["selector"][0],
        open_entry=entry["open"][0],
        mode_group=mode_group,
        core_group=core_group,
        core_cell=cell,
        core_accessor=accessor,
        old_relays=old_relay,
    )


class Machine:
    def __init__(self,parts,sites,variant,case):
        self.parts,self.sites,self.case=parts,sites,case
        self.core_base=0x100000+variant*0x30000
        self.mode_base=0x200000+variant*0x30000
        self.entry_base=0x300000+variant*0x30000
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,BLOCK)
        self.u.mem_write(self.core_base,parts[sites["core_group"]])
        self.u.mem_write(self.mode_base,parts[sites["mode_group"]])
        self.u.mem_write(self.entry_base,parts[sites["selector_entry"]])
        self.u.mem_write(self.entry_base+0x100,parts[sites["open_entry"]])
        self.public={
            self.entry_base: "selector",
            self.entry_base+0x100: "open",
        }
        self.relay={
            self.mode_base+site:"relay_"+name
            for name,(site,off) in sites["old_relays"].items()
        }
        self.old_targets={}
        for name,(at,off) in sites["old_relays"].items():
            address=self.core_base+len(DISPATCH_V2)+off
            assert address not in self.old_targets
            self.old_targets[address]=name
        assert self.old_targets[self.core_base+sites["core_accessor"]]=="cell"
        self.relay_count=0
        self.trace=[]
        self.steps=0
        self.memory_writes=0
        root=case["root"]
        self.u.mem_write(self.core_base+sites["core_cell"],pack(">I",root))
        self.start_bytes=bytes(self.u.mem_read(self.core_base, len(parts[sites["core_group"]])))
        self.mode_bytes=bytes(self.u.mem_read(self.mode_base,len(parts[sites["mode_group"]])))
        self.u.mem_write(STACK-0x400,bytes([0xa7])*0x400)
        self.u.mem_write(STACK+4,bytes([0xb6])*0x100)
        self.u.mem_write(STACK,pack(">I",STOP))
        for i,reg in enumerate(D+A):
            self.u.reg_write(reg,(0x11220000+0x01010101*i)&0xffffffff)
        self.u.reg_write(D[0],0x12345678)
        self.u.reg_write(D[3],case["arg"]&0xffffffff)
        self.reg_d=[self.u.reg_read(reg) for reg in D]
        self.reg_a=[self.u.reg_read(reg) for reg in A]
        # On MC68020, switching S toggles USP/SSP: set supervisor SR
        # before assigning the active A7, or the CPU uses the old SSP.
        self.u.reg_write(UC_M68K_REG_SR,0x2000)
        self.u.reg_write(UC_M68K_REG_A7,STACK)
        self.u.hook_add(UC_HOOK_CODE,self.code)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)

    def write(self,u,access,address,size,value,user):
        self.memory_writes+=1
        assert STACK-0x200<=address and address+size<=STACK,(
            "unapproved memory write",self.case["name"],hex(address),size
        )

    def ret(self):
        u=self.u
        sp=u.reg_read(UC_M68K_REG_A7)
        target=unpack_from(">I",bytes(u.mem_read(sp,4)))[0]
        u.reg_write(UC_M68K_REG_A7,sp+4)
        u.reg_write(UC_M68K_REG_PC,target)

    def call_subroutine(self,address,target):
        u=self.u
        sp=u.reg_read(UC_M68K_REG_A7)-4
        assert STACK-0x200<=sp<STACK
        u.mem_write(sp,pack(">I",address+6))
        u.reg_write(UC_M68K_REG_A7,sp)
        u.reg_write(UC_M68K_REG_PC,target)

    def code(self,u,address,size,user):
        self.steps+=1
        assert self.steps<600,("unbounded loop",self.case["name"])
        if address in self.old_targets and self.old_targets[address]!="cell":
            name=self.old_targets[address]
            values=self.case["mock"]
            assert name in values,("unexpected old entry",name)
            self.trace.append("old_"+name)
            if name=="cursor":
                expected_input=self.case["arg"] if self.case["path"]=="selector" else 1
                assert u.reg_read(D[3])==expected_input&0xffffffff,(
                    "cursor argument",self.case["name"],u.reg_read(D[3])
                )
            u.reg_write(D[3],values[name]&0xffffffff)
            self.ret()
            return
        if address in self.old_targets:
            assert self.old_targets[address]=="cell"
            self.trace.append("execute_core_cell")
        if address in self.public or address in self.relay:
            raw=bytes(u.mem_read(address,8))
            assert raw[:2]==RBSR and raw[6:8]==RTS,(
                "incorrect RBSR",self.case["name"],hex(address)
            )
            group,off=unpack_from(">HH",raw,2)
            if address in self.public:
                name=self.public[address]
                assert name==self.case["path"]
                assert group==self.sites["mode_group"]
                target=self.mode_base+len(DISPATCH_V2)+off
                self.trace.append("public_"+name)
            else:
                name=self.relay[address]
                assert group==self.sites["core_group"]
                target=self.core_base+len(DISPATCH_V2)+off
                self.trace.append(name)
            self.relay_count+=1
            self.call_subroutine(address,target)
            return
        # Reject any code accidentally escaping into another program/OS unit.
        assert (self.mode_base<=address<self.mode_base+len(self.parts[self.sites["mode_group"]])
                or self.core_base<=address<self.core_base+len(self.parts[self.sites["core_group"]])
                or address in self.public
                or address in (self.entry_base+6,self.entry_base+0x106)),(
            "foreign program counter",self.case["name"],hex(address)
        )

    def execute(self):
        u=self.u
        addr=self.entry_base if self.case["path"]=="selector" else self.entry_base+0x100
        u.emu_start(addr,STOP,count=1000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP,(self.case["name"],"PC")
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4,(self.case["name"],"stack")
        for i,reg in enumerate(D):
            if i==3:
                assert u.reg_read(reg)==self.case["expected"]&0xffffffff,(
                    self.case["name"],"D3",u.reg_read(reg),self.case["expected"]
                )
            else:
                assert u.reg_read(reg)==self.reg_d[i],(
                    self.case["name"],"D"+str(i),u.reg_read(reg),self.reg_d[i]
                )
        for i,reg in enumerate(A):
            assert u.reg_read(reg)==self.reg_a[i],(
                self.case["name"],"A"+str(i)
            )
        assert tuple(self.trace)==tuple(self.case["trace"]),(
            self.case["name"],self.trace,self.case["trace"]
        )
        assert self.relay_count==sum(x.startswith("public_") or x.startswith("relay_")
                                     for x in self.trace)
        assert self.memory_writes>0
        assert bytes(u.mem_read(STACK-0x400,0x200))==bytes([0xa7])*0x200
        assert bytes(u.mem_read(STACK+4,0x100))==bytes([0xb6])*0x100
        assert bytes(u.mem_read(self.core_base,len(self.start_bytes)))==self.start_bytes
        assert bytes(u.mem_read(self.mode_base,len(self.mode_bytes)))==self.mode_bytes
        return 1


CASES=[
    dict(name="selector_accept",path="selector",arg=1,root=0,
         mock={"select":1},expected=1,
         trace=("public_selector","relay_select","old_select")),
    dict(name="selector_idempotent",path="selector",arg=1,root=0,
         mock={"select":2},expected=2,
         trace=("public_selector","relay_select","old_select")),
    dict(name="selector_uncertain",path="selector",arg=1,root=0,
         mock={"select":-211},expected=-211,
         trace=("public_selector","relay_select","old_select")),
    dict(name="selector_fallback_arm",path="selector",arg=1,root=0,
         mock={"select":0,"cursor":1},expected=1,
         trace=("public_selector","relay_select","old_select",
                "relay_cursor","old_cursor")),
    dict(name="selector_fallback_refuse",path="selector",arg=1,root=0,
         mock={"select":0,"cursor":0},expected=0,
         trace=("public_selector","relay_select","old_select",
                "relay_cursor","old_cursor")),
    dict(name="selector_fallback_disarm",path="selector",arg=0,root=0,
         mock={"select":0,"cursor":1},expected=1,
         trace=("public_selector","relay_select","old_select",
                "relay_cursor","old_cursor")),
    dict(name="open_fail",path="open",arg=0,root=0,
         mock={"open":0},expected=0,
         trace=("public_open","relay_open","old_open")),
    dict(name="open_uncertain",path="open",arg=0,root=0x99990,
         mock={"open":-211},expected=-211,
         trace=("public_open","relay_open","old_open")),
    dict(name="open_legacy_no_root",path="open",arg=0,root=0,
         mock={"open":1},expected=1,
         trace=("public_open","relay_open","old_open","relay_cell",
                "execute_core_cell")),
    dict(name="open_root_cursor_ok",path="open",arg=0,root=0x99990,
         mock={"open":1,"cursor":1},expected=1,
         trace=("public_open","relay_open","old_open","relay_cell",
                "execute_core_cell","relay_cursor","old_cursor")),
    dict(name="open_root_cursor_fail",path="open",arg=0,root=0x99990,
         mock={"open":1,"cursor":0},expected=-211,
         trace=("public_open","relay_open","old_open","relay_cell",
                "execute_core_cell","relay_cursor","old_cursor")),
    dict(name="open_root_cursor_pending",path="open",arg=0,root=0x99990,
         mock={"open":1,"cursor":-211},expected=-211,
         trace=("public_open","relay_open","old_open","relay_cell",
                "execute_core_cell","relay_cursor","old_cursor")),
    dict(name="open_root_cursor_pending_2",path="open",arg=0,root=0x99880,
         mock={"open":1,"cursor":-211},expected=-211,
         trace=("public_open","relay_open","old_open","relay_cell",
                "execute_core_cell","relay_cursor","old_cursor")),
]


def qualify(image,report,meta):
    parts,sites=native_offsets(image,report,meta)
    total=0
    for variant in (0,1):
        for case in CASES:
            total+=Machine(parts,sites,variant,case).execute()
    assert total==26
    print("M19_P25_P24_LINKED_PUBLIC_MODE_REAL_MC68020_CPU_PASS",total,
          "P24",sha256(image).hexdigest(),flush=True)
    print("M19_P25_ONLY_AMOS_RBSR_AND_OLD_CORE_SERVICES_MOCKED_NO_DMA_RC1",
          flush=True)
    return total


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("vasm","historical-alpha10","exact-alpha14",
                 "source-root","cache"):
        parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args()
    report,image,meta=p24.build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                                 a.source_root,a.cache,include_image=True)
    print(json.dumps(report,indent=2,sort_keys=True),flush=True)
    n=qualify(image,report,meta)
    assert n==26
    assert not report["installable"]
    print("M19_P25_PUBLIC_ENTRY_CPU_QUALIFICATION_ONLY_NOT_INSTALLABLE",flush=True)


if __name__=="__main__":
    main()
