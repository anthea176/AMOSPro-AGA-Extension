#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""R3 differential phases, actual relocated MC68020 HUNK / modeled OS."""
import argparse
from hashlib import sha256
from pathlib import Path
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR
from test_m21_p4b_r2_hunk import R2, b, A, D, relocate
from test_m21_p4a_hunk import ALT, VECTORS


class R3(R2):
    expected_refreshes=518
    switch_modulo=1
    pass_marker=b"P4BR3 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED"
    markers=(b"PHASE A: PF1 256 SWAPS; PF2 FIXED",
             b"PHASE B: PF1 FIXED; PF2 32 REBUILDS / 256 ITERATIONS",
             b"PHASE C: PF1 256 SWAPS; PF2 32 REBUILDS")

    def __init__(self, *, fail_phase=2, pf2fault='', **kw):
        super().__init__(**kw)
        self.fail_phase=fail_phase
        self.requested_fault=pf2fault
        self.phase=0
        self.local_frames=0
        self.phase_swaps=[0,0,0]
        self.phase_switches=[0,0,0]
        self.phase_markers=[]
        self.gaps=0
        self.static_pf1=None
        self.held=False

    def bytes_pf1(self):
        return tuple(bytes(self.uc.mem_read(self.read(bm+8+4*i)-1,8002))
                     for bm in (b.BMP1, ALT) for i in range(4))

    def check_frame_pixels(self, bm, frame):
        # The same two established setup swaps on every new screen.
        # B stays at the second setup frame for all observation delays.
        super().check_frame_pixels(bm,1 if self.phase==2 and self.local_frames>=2 else self.local_frames)

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        live=self.screen_alive and self.read(b.RAS1)!=0
        if name=='open':
            self.phase+=1
            self.local_frames=0
            self.static_pf1=None
            self.pf2fault=self.requested_fault if self.phase==self.fail_phase else ''
        if name=='write':
            msg=bytes(uc.mem_read(self.reg(D[2]),self.reg(D[3])))
            if msg.rstrip() in self.markers:
                assert self.local_frames==2 and self.phase==len(self.phase_markers)+1
                assert msg.rstrip()==self.markers[self.phase-1]
                assert self.phase_swaps[self.phase-1]==2 and self.phase_switches[self.phase-1]==0
                assert self.read(b.RAS1+4)==b.BMP1
                self.phase_markers.append(msg.rstrip())
                if self.phase==2:
                    self.static_pf1=self.bytes_pf1()
        if live and self.phase==2 and self.local_frames>=2:
            assert self.static_pf1==self.bytes_pf1()
            assert name not in (*VECTORS.values(),'swap','scrollvp')
        if name=='delay' and self.reg(D[1])==50 and self.hold_expected:
            assert b'UNSAFE RETIRE' in self.log and live and self.alt_alive
            self.check_sealed()
            assert len(self.ports)==len(self.buffers)==2
            assert self.alt_frees==self.phase-1
            self.held=True
            uc.emu_stop()
            return
        if name=='delay' and self.reg(D[1])==100 and not self.screen_alive:
            assert not self.ports and not self.buffers and not self.alt_alive
            assert self.phase in (1,2) and self.local_frames==258
            self.gaps+=1
            self.events.append(name)
            for reg,val in ((D[0],0),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
                self.set(reg,val)
            return
        old_swaps=self.swaps
        old_switches=self.pf2_switches
        is_frame=name=='delay' and live and self.reg(D[1])==2
        super().os_call(uc,address,size,user)
        if self.swaps!=old_swaps:
            assert self.phase!=2 or self.local_frames<2
            assert self.swaps==old_swaps+1
            self.phase_swaps[self.phase-1]+=1
        if self.pf2_switches!=old_switches:
            assert self.phase in (2,3) and self.local_frames>=2
            assert self.local_frames%8==self.switch_modulo
            self.phase_switches[self.phase-1]+=1
        if is_frame:
            self.local_frames+=1

    def run_r3(self, expected, hold=False):
        self.hold_expected=hold
        self.set(UC_M68K_REG_SR,0)
        self.set(A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        for i,r in enumerate(D[2:]+A[2:7]):
            self.set(r,0x98760000+i)
        self.uc.emu_start(b.CODE,b.STOP,timeout=120000000)
        if hold:
            assert self.held and self.screen_alive and self.bitmap_alive and self.alt_alive
            assert len(self.ports)==len(self.buffers)==2
            assert self.alt_frees==self.phase-1
            return
        assert self.reg(UC_M68K_REG_PC)==b.STOP and self.reg(A[7])==b.STACK+4
        for i,r in enumerate(D[2:]+A[2:7]):
            assert self.reg(r)==0x98760000+i
        assert self.reg(D[0])==expected,self.log
        assert not self.ports and not self.buffers and not self.libs
        assert not self.screen_alive and not self.bitmap_alive and not self.alt_alive
        assert self.desc()[0]==0
        if expected==0:
            assert self.phase_markers==list(self.markers)
            assert self.phase_swaps==[258,2,258]
            assert self.phase_switches==[0,32,32]
            assert self.frames==774 and self.swaps==self.safe==self.disp==518
            assert self.refreshes==self.expected_refreshes and self.polls==518
            assert self.pf2_makes==self.pf2_merges==64 and self.pf2_tofs==128
            assert self.alt_frees==3 and self.gaps==2
            assert self.log.count(self.pass_marker)==3
            assert self.log.count(b'CLEAN:')==3
        else:
            assert self.pass_marker not in self.log and self.log.count(b'CLEAN:')==1


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4br3',type=Path,required=True)
    raw=parser.parse_args().p4br3.read_bytes()
    assert sha256(raw).hexdigest()=='f300a8f24bf12b71ab735002fe0b5aaf4f3b094118bd1e0e483bf83d6cc1ad53'
    R3.binary_b,R3.data_image=relocate(raw)
    m=R3()
    m.run_r3(0)
    # First-phase clean refusal; R2 already exercises the common failure paths.
    for fault in ('port','refuse'):
        R3(fault=fault).run_r3(10)
    # A clean earlier phase must not permit release of uncertain B/C storage.
    for phase,fault in ((2,'make'),(3,'copper')):
        m=R3(fail_phase=phase,pf2fault=fault)
        m.run_r3(0,hold=True)
        assert m.phase==phase and m.local_frames==9
        assert m.phase_switches[phase-1]==int(fault=='copper')
        assert m.log.count(m.pass_marker)==phase-1
    print('M21 P4b R3 HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '3 phases 256 iterations; 518 PF1 swaps incl 6 setup; 64 PF2 rebuilds; 2 refusals, 2 retained; modeled OS')


if __name__=='__main__':
    main()
