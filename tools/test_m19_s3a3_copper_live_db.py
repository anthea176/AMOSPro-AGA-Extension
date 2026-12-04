#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P12 DB2: inherited P11 CPU tests plus actual serialized DB transaction.
OS, beam and DMA are mocked; no native visual/timing claim.
"""
import sys
from pathlib import Path
from struct import pack, unpack_from
from hashlib import sha256
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_natural_gate_a as natural
import test_m19_s3a3_exclusive_swap_gate_a as swap

def qualify(raw, evidence, base):
    off=raw.index(b'P12M')
    assert raw.count(b'P12M')==1
    (stage,startup,other,fence,check,swap_entry,state,size,core,banks,plan,
     overlay,ctl,receipt,ready,safe,basex,trace,reclaims,writer,banks_check)=unpack_from('>21I',raw,off+4)
    assert 0<stage<state<off<core<len(raw) and size==580
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x100000)
    u.mem_write(base,raw);st=base+state
    ptr=(0x50000,0x54000,0x58000,0x5c000)
    stack,stop,gfx,ci,lof=0x90000,0x80000,0x40000,0x41000,0x42000
    def l(addr,val):u.mem_write(addr,pack('>I',val&0xffffffff))
    def rl(addr):return unpack_from('>I',u.mem_read(addr,4))[0]
    def invoke(entry,expect,a0=0,d1=0):
        u.mem_write(stack,pack('>I',stop))
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A5,st)
        u.reg_write(UC_M68K_REG_A0,a0)
        u.reg_write(UC_M68K_REG_D1,d1)
        u.reg_write(UC_M68K_REG_A7,stack)
        u.emu_start(base+entry,stop,count=400000)
        assert u.reg_read(UC_M68K_REG_PC)==stop
        assert u.reg_read(UC_M68K_REG_A7)==stack+4
        assert u.reg_read(UC_M68K_REG_A5)==st
        assert u.reg_read(UC_M68K_REG_D0)==expect,(hex(entry),expect,hex(u.reg_read(UC_M68K_REG_D0)))
        return 1
    def setup(gen=0,phase=1):
        u.mem_write(st,bytes(size));l(st,gfx)
        u.mem_write(st+banks,pack('>4I',*ptr))
        front=gen&1
        u.mem_write(st+ctl,pack('>8I',phase,st+receipt,*ptr,front,gen))
        u.mem_write(st+receipt+36,pack('>2I',*ptr[front*2:front*2+2]))
        u.mem_write(st+plan,pack('>7I',44,0,256,2,0,256,160)+bytes(16))
        l(st+overlay,1);l(st+ready,int(phase==1));l(st+safe,gen);l(st+basex,160)
    def bodies():
        return [bytes(u.mem_read(a,8192)) for a in ptr]
    setup()
    for a in ptr:u.mem_write(a-8,b'\xa7'*8+b'\x69'*8192+b'\xa7'*8)
    n=0
    # Actual new body and geometry every update, preserving displayed bank.
    for gen in range(64):
        setup(gen);before=bodies()
        n+=invoke(stage,1)
        frame=gen+1;h=256 if frame%16==0 else 64
        y=0 if h==256 else (frame&31)*6
        x=160+(frame&7)-4
        hdr=swap.stream.header(x,44+y,44+y+h)
        body0=b''.join(pack('>4I',0,0,0xffffffff,0xffffffff)
                       if (row+4*frame)&16 else pack('>4I',0xffffffff,0xffffffff,0,0)
                       for row in range(h))
        c=0xffffffff if frame&2 else 0
        body1=pack('>4I',c,c,0,0)*h
        back=1-(gen&1)
        want=list(before)
        want[back*2]=swap.stream.oracle(64,hdr,body0,8192,True)
        want[back*2+1]=swap.stream.oracle(64,hdr|128,body1,8192,True)
        assert bodies()==want and rl(st+ready)==0
        assert rl(st+trace+40)==1
        assert rl(st+plan+40)==hdr
        assert all(bytes(u.mem_read(a-8,8))==bytes(u.mem_read(a+8192,8))==b'\xa7'*8 for a in ptr)
        n+=invoke(stage,0);assert bodies()==want
    for offset,val in ((ctl,2),(ready,0),(safe,1),(ctl+24,2),(receipt+36,ptr[0]+8),
                       (banks+8,ptr[0]+8),(ctl+16,ptr[0]+8),(plan,43),(ctl+4,0)):
        setup();before=bodies();l(st+offset,val)
        n+=invoke(stage,0);assert bodies()==before
    setup();l(st+banks+8,ptr[0]+8);l(st+ctl+16,ptr[0]+8)
    before=bodies();n+=invoke(stage,0);assert bodies()==before

    # V40 startup instruction layout, including all 8 pointer pairs.
    setup();prefix=[0x01800000]*22
    ciwords=prefix[:]
    for ch in range(8):
        a=0x70000+ch*0x100
        ciwords.extend(((0x120+4*ch)<<16|a>>16,(0x122+4*ch)<<16|a&0xffff))
    ciwords.extend((0x0c01fffe,0x0c01fffe,0x008a0000))
    def startup_case(words,expected):
        u.mem_write(ci,b''.join(pack('>I',w) for w in words))
        return invoke(startup,expected,ci)
    n+=startup_case(ciwords,1)
    for i,val in ((0,0x01200000),(0,0x00960020),(0,0x00880000),
                  (0,0x0101ffff),(22,0x01240007),(38,0x0e01fffe),(40,0x00880000)):
        q=ciwords[:];q[i]=val;n+=startup_case(q,0)
    for ch in range(8):
        for a in (ptr[ch%4],ptr[ch%4]+8191):
            q=ciwords[:];q[22+2*ch]=(q[22+2*ch]&0xffff0000)|(a>>16)
            q[23+2*ch]=(q[23+2*ch]&0xffff0000)|(a&0xffff)
            n+=startup_case(q,0)
    assert len(evidence)==16640 and sha256(evidence).hexdigest()==natural.TRACE_SHA
    words=list(unpack_from('>577I',evidence,2*4160+64))
    end=words.index(0xfffffffe)
    def lof_case(q,expect):
        u.mem_write(lof,b''.join(pack('>I',w) for w in q))
        return invoke(other,expect,lof,len(q))
    n+=lof_case(words,1)
    n+=lof_case(words[:end]+[0x01280000]+words[end:],0)
    n+=lof_case(words[:end+1]+[0x01280000],1)
    n+=lof_case(words[:end],0)

    # Real fence instructions, mock the full context guard and linked reclaim.
    # No mock result is a physical DMA witness.
    for a in (base+check,base+swap_entry,gfx-270):u.mem_write(a,b'\x4e\x75')
    events=[];failure=[None];check_count=[0]
    def cb(uc,address,length,user):
        if address==base+check:
            check_count[0]+=1;events.append('check')
            uc.reg_write(UC_M68K_REG_D0,int(failure[0]!=('check',check_count[0])))
        elif address==gfx-270:
            events.append('tof')
            if failure[0]!='no_tick':l(gfx+500,rl(gfx+500)+1)
        else:
            assert address==base+swap_entry and uc.reg_read(UC_M68K_REG_D0)==2
            events.append('reclaim')
            if failure[0]=='reclaim':uc.reg_write(UC_M68K_REG_D0,0)
            else:
                l(st+ctl,1)
                if failure[0]!='short_reclaim':l(gfx+500,rl(gfx+500)+2)
                uc.reg_write(UC_M68K_REG_D0,1)
    for a in (base+check,base+swap_entry,gfx-270):u.hook_add(UC_HOOK_CODE,cb,begin=a,end=a)
    for fail,expect in ((None,1),('no_tick',0),(('check',1),0),(('check',2),0),
                        (('check',3),0),('reclaim',0),('short_reclaim',0),(('check',4),0)):
        setup(1,2);l(st+safe,0);l(gfx+500,0xfffffffe)
        events.clear();failure[0]=fail;check_count[0]=0
        n+=invoke(fence,expect)
        assert rl(st+ready)==expect
        assert rl(st+safe)==expect and rl(st+reclaims)==expect
        if expect:assert events==['check','tof','check','tof','check','reclaim','check']
        if fail=='no_tick':assert 'reclaim' not in events
    # Actual linked normal action2; replay action4 must not exist.
    m=natural.Natural(raw[core:],base,4,True)
    n+=m.setup(44,False);m.mark_ucl();n+=m.tx(0,1,1)
    for gen in range(8):
        n+=m.stage(64 if gen%2 else 256,0,20+gen,13+gen)
        n+=m.tx(1,1,2,beams=(6,9),patch=True)
        n+=m.tx(4,0,2,proof=1,events=[])
        n+=m.tx(2,0,2,proof=1,events=[])
        n+=m.tx(2,1,1,events=['tof','tof'])
    assert m.rl(swap.CTL+28)==8
    print('P12_INHERITED_CPU_PASS',hex(base),n,flush=True)
    return n

def qualify_db(raw, base):
    off=raw.index(b'P12M')
    manifest=unpack_from('>21I',raw,off+4)
    state,size,ctl,ready=manifest[6],manifest[7],manifest[12],manifest[14]
    overlay=manifest[11]
    marker=raw.index(b'DB2M')
    assert raw.count(b'DB2M')==1
    (change,drain,context,check,release,sb,front,pending,dbready,di,
     swaps,safes,disps,refusals,keep,wit,legacy)=unpack_from('>17I',raw,marker+4)
    assert size==580 and sb==512 and pending==sb+20
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x100000)
    u.mem_write(base,raw);st=base+state
    ex,gfx,intui,screen=0x30000,0x40000,0x60000,0x70000
    safeport,dispport=0x71000,0x72000
    wrappers=(0x73000,0x73100);dbi=(0x74000,0x74100)
    stack,stop=0x90000,0x80000
    def l(addr,val):u.mem_write(addr,pack('>I',val&0xffffffff))
    def rl(addr):return unpack_from('>I',u.mem_read(addr,4))[0]
    def result(v):u.reg_write(UC_M68K_REG_D0,v)
    def reg(reg):return u.reg_read(reg)
    def invoke(entry,expect):
        l(stack,stop);u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A5,st);u.reg_write(UC_M68K_REG_A7,stack)
        u.emu_start(base+entry,stop,count=500000)
        assert reg(UC_M68K_REG_PC)==stop and reg(UC_M68K_REG_A7)==stack+4
        assert reg(UC_M68K_REG_A5)==st and reg(UC_M68K_REG_D0)==expect, (hex(entry), expect, reg(UC_M68K_REG_D0), events, rl(st+pending), rl(st+keep))
        return 1
    def setup(page=0,phase=2):
        u.mem_write(st,bytes(size));l(4,ex)
        l(st,gfx);l(st+4,intui);l(st+8,screen)
        l(st+ctl,phase);l(st+ready,0);l(st+overlay,1);l(st+dbready,1)
        l(st+legacy+32,st+sb)
        l(st+sb,wrappers[0]);l(st+sb+4,wrappers[1]);l(st+front,page)
        l(st+sb+12,safeport);l(st+sb+16,dispport)
        l(st+di,dbi[0]);l(st+di+4,dbi[1])
        l(st+wit+20,0x43000);l(st+wit+24,0x44000)
    # First exercise the real p11_check/guard: all DB-specific invalid
    # prefixes must stop before any old P11 bank/LOF/OS checks.
    events=[]
    def lockcb(uc,address,length,user):
        events.append('forbid' if address==ex-132 else 'permit')
    for a in (ex-132,ex-138):
        u.mem_write(a,b'\x4e\x75');u.hook_add(UC_HOOK_CODE,lockcb,begin=a,end=a)
    n=0
    for offset,value in ((legacy+32,0),(legacy+32,st+sb+4),(dbready,0),(pending,1),(pending,2),(pending,3)):
        setup();l(st+offset,value);events.clear()
        before=bytes(u.mem_read(st,size))
        n+=invoke(check,0)
        assert events==['forbid','permit'] and bytes(u.mem_read(st,size))==before

    # Fresh CPU for the mocked witness entry. Do not execute a cached
    # translated block from the earlier real guard tests after patching.
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x100000)
    u.mem_write(base,raw)
    # Execute the real p12_change and real db_drain, mocking only LVO
    # and context witnesses. Assert exact per-page reply message identity.
    case=[None];events.clear();checks=[0];ticks=[0];consumed=set()
    def cb(uc,address,length,user):
        if address==base+check:
            checks[0]+=1;events.append('check')
            result(int(case[0]!=('check',checks[0])))
        elif address==base+context:
            assert reg(UC_M68K_REG_D0)==2
            assert rl(st+pending)==0
            events.append('post')
            if case[0]=='new_cpr':l(st+wit+20,0x45000)
            if case[0]=='new_lof':l(st+wit+24,0x46000)
            result(int(case[0]!='post'))
        elif address==gfx-228:
            events.append('blit')
        elif address==intui-780:
            events.append('change')
            assert rl(st+ctl)==2 and rl(st+ready)==0 and rl(st+pending)==0
            assert reg(UC_M68K_REG_A0)==screen
            assert reg(UC_M68K_REG_A1)==wrappers[1-rl(st+front)]
            result(int(case[0]!='refuse'))
        elif address==gfx-270:
            ticks[0]+=1;events.append('tof')
        elif address==ex-372:
            port=reg(UC_M68K_REG_A0)
            assert port in (safeport,dispport)
            bit=0 if port==safeport else 1
            events.append('safe' if bit==0 else 'disp')
            assert rl(st+pending)&(1<<bit)
            delay=(case[0]=='delay' and ticks[0]<2)
            if delay or case[0]=='timeout' or (case[0]=='safe_only' and bit==1):
                result(0);return
            assert bit not in consumed;consumed.add(bit)
            a=dbi[rl(st+front)]+(8 if bit==0 else 40)
            if case[0]==('bad',bit):a+=4
            result(a)
        else:raise AssertionError(hex(address))
    for a in (base+check,base+context,gfx-228,intui-780,gfx-270,ex-372):
        u.mem_write(a,b'\x4e\x75');u.hook_add(UC_HOOK_CODE,cb,begin=a,end=a)
    def clear(c):
        case[0]=c;events.clear();checks[0]=0;ticks[0]=0;consumed.clear()
    # Full modeled sequence both directions, 64 actual DB transactions.
    setup()
    for i in range(64):
        clear('delay' if i%2 else None)
        n+=invoke(change,1)
        assert rl(st+front)==(i+1)%2 and rl(st+pending)==0
        assert rl(st+swaps)==rl(st+safes)==rl(st+disps)==i+1
        assert rl(st+refusals)==rl(st+keep)==rl(st+ready)==0
        assert events[:3]==['check','blit','change'] and events[-2:]==['post','check']
        assert consumed=={0,1}
    assert rl(st+front)==0
    for page in (0,1):
        for c,accepted,quarantine,mask,ns,nd in (
            (('check',1),0,1,0,0,0),('refuse',0,0,0,0,0),
            ('timeout',1,1,3,0,0),('safe_only',1,1,2,1,0),
            (('bad',0),1,1,0xffffffff,0,0),(('bad',1),1,1,0xffffffff,1,0),
            ('post',1,1,0,1,1),('new_cpr',1,1,0,1,1),
            ('new_lof',1,1,0,1,1),(('check',2),1,1,0,1,1)):
            setup(page);clear(c)
            n+=invoke(change,0)
            assert rl(st+front)==(page^accepted)
            assert rl(st+swaps)==accepted and rl(st+keep)==quarantine
            assert rl(st+pending)==mask and rl(st+safes)==ns and rl(st+disps)==nd
            assert rl(st+refusals)==int(c=='refuse') and rl(st+ready)==0
            if mask:assert 'post' not in events
    for offset,val in ((ctl,1),(ready,1),(ctl,3)):
        setup();l(st+offset,val);clear(None);n+=invoke(change,0);assert events==[]
    print('P12_DB_TRANSACTION_CPU_PASS',hex(base),n,flush=True)
    return n

raw=Path(sys.argv[1]).read_bytes()
evidence=Path(sys.argv[2]).read_bytes()
n=sum(qualify(raw,evidence,b)+qualify_db(raw,b) for b in (0x10000,0x18000))
print('P12_PRIVATE_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
print('NO_NATIVE_DMA_VISUAL_OR_AMOS_QUALIFICATION')
