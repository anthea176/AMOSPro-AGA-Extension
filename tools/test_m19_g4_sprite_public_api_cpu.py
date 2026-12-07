#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 P9/P10/P11: source-linked Sprite/Bob paths with modeled AmigaOS.

The author-qualified alpha.14 7-channel S3a.2 CPU fixture is reused,
never altered. The complete G2384+G4 source-linked image is substituted
and every moved AP20 entry is mapped by unchanged name/signature.
Runtime/compiled below mean CPU *placement* models, not AMOS B/C.
No Lib, ASC, ABK, Copper or LAST_GOOD replacement.
P9 publication uses the private S2g five-argument stub. P10 explicitly
adds the advertised four-argument token, limits and CORE/LIFE teardown.
"""
from __future__ import annotations

import gc
from itertools import product
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import (
    UC_M68K_REG_D0,UC_M68K_REG_A0,UC_M68K_REG_A1,
    UC_M68K_REG_A2,UC_M68K_REG_A3,
)
from test_m19_s1p1c_amos_bank_commit import CODE,STACK
from hashlib import sha256
from struct import unpack_from
from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20,GETP,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from build_m19_s3a1_close_split_in_memory import build_split, CORE, LIFE, TAIL, ROOT_AT
from build_m19_g4_sprite_public_link import ACTIVE_SHA
from test_m19_s3a2_public_pointer_gate_a import V12,CHANNELS,NEUTRAL,FAST_TABLE
from test_m19_s2d_public_display_gate_a import GFX,VP
from test_m19_s1p2i_gate_a import STATE,CI
from test_m19_s1p1c_pipeline import COLORMAP
from test_m19_s2d_ext_prepare_cpu import plane
from m19_s2j_geometry import plane as raster


def signed_word(value):
    """The MoveSprite ABI and SimpleSprite positions are signed WORDs."""
    return (value & 65535) - (65536 if value & 32768 else 0)


def model_info(image,report,vasm,reference_alpha14):
    """Authenticate and relocate the historic public fixture, not token guesses."""
    original,info=build_split(Path(vasm))
    old_tok,old_parts,_=unpack_ap20(original)
    new_tok,new_parts,_=unpack_ap20(image)
    protected=Path(reference_alpha14).read_bytes()
    assert sha256(protected).hexdigest()==ACTIVE_SHA
    # G2384 is a separately source-authenticated candidate and can
    # legitimately update CORE. G4 must not alter CORE/LIFE beyond G2384.
    from build_m19_g2384_bob_dynamic_candidate import build as build_g2384
    parent,_=build_g2384(parent=protected)
    _,g2384_parts,_=unpack_ap20(parent)
    # G2384 moves AP20 positions. Never infer the CORE unit from old
    # index 142: locate the *actual* source-qualified registry signature.
    marker=bytes.fromhex('00000000414753490001001000000000')
    cores=[i for i,p in enumerate(new_parts)
           if len(p)>=TAIL+16 and p[ROOT_AT:TAIL]==marker]
    assert len(cores)==1,('unique CORE receipt not found',cores)
    core_group=cores[0]
    core=new_parts[core_group]
    assert core[TAIL:TAIL+2]==RBSR and core[TAIL+6:TAIL+8]==bytes.fromhex('4e75')
    life_group,first_life_off=unpack_from('>HH',core,TAIL+2)
    assert first_life_off==0 and core_group<life_group<len(new_parts)
    assert new_parts[core_group]==g2384_parts[core_group], 'G4 changed G2384 CORE'
    assert new_parts[life_group]==g2384_parts[life_group], 'G4 changed G2384 LIFE'
    assert core_group!=CORE,('expected verified G2384 reindex of CORE',core_group)
    oldrows=list(walk_tokens(old_tok))
    newrows=list(walk_tokens(new_tok))
    assert [(r['name'],r['signature']) for r in oldrows]==[
           (r['name'],r['signature']) for r in newrows]
    mapping={}
    for old,new in zip(oldrows,newrows):
        for role in ('instruction','function'):
            before,after=old[role],new[role]
            if before in mapping:assert mapping[before]==after,(role,old,new)
            mapping[before]=after
    result=dict(info)
    for name in ('sprite_select_entry','sprite_capture_entry',
                 'sprite_collision_entry','sprite_mixed_entry',
                 'playfield_entry'):
        result[name]=mapping[info[name]]
    # S2g private Sprite5 is an unadvertised AP20 stub, deliberately not
    # present in the 119 public signatures. Resolve its *source-proven*
    # RBSR target, not a guessed index shift.
    private=old_parts[info['private_entry']]
    assert private[:2]==RBSR
    old_group,old_offset=unpack_from('>HH',private,2)
    assert old_group==info['sprite_group']
    matches=[i for i,part in enumerate(new_parts)
             if part[:2]==RBSR and unpack_from('>HH',part,2)==(
               report['sprite_group'],old_offset)]
    assert len(matches)==1,('missing private S2g Sprite5 stub',matches)
    result['private_entry']=matches[0]
    for name in ('remapped','ergonomics_entries',
                 'bank_edit_entries','geometry_entries'):
        result[name]={n:mapping[i] for n,i in info[name].items()}
    assert info['sprite_group']!=report['sprite_group']
    result.update(sprite_group=report['sprite_group'],
                  bob_group=report['bob_group'],
                  playfield_group=unpack_from('>H',
                                        new_parts[result['playfield_entry']],2)[0],
                  core_group=core_group,
                  unit142=len(new_parts[core_group]),
                  lifecycle_group=life_group,
                  lifecycle_sites=(TAIL,TAIL+8),
                  lifecycle_offsets=(0,4),
                  lifecycle_pc16=report['embedded_core_lifecycle_relocation']['core_life_pc16'],
                  registry_version=12,registry_bytes=1712,record_bytes=228,
                  sprite_unit_bytes=report['sprite_bytes'],
                  mixed_site=report['sprite_tail_site'],
                  bob_at=report['bob_tail_offset'])
    result.update(report['public_offsets'])
    result['source_symbols']=report['source_symbols']
    dynamic=report['bob_dynamic_source']
    for key in ('bob_callbacks','bob_prefix','bob_context_delta','identity_delta'):
        assert dynamic[key]==info[key], ('Bob source callback drift',key)
    assert dynamic['tail_start']==info['bob_tail_start']
    result.update(bob_unit_bytes=report['bob_bytes'],
                  bob_group_free=report['bob_free'],
                  bob_source_symbols=dynamic['symbols'],
                  bob_tail_symbols=dynamic['tail_symbols'])
    sprite=new_parts[result['sprite_group']]
    assert sprite.startswith(DISPATCH_V2)
    assert new_parts[result['sprite_group']][-8:]==(
        RBSR+__import__('struct').pack('>HH',result['bob_group'],result['bob_at'])
        +bytes.fromhex('4e75'))
    for name in ('sprite_select_entry','sprite_capture_entry',
                 'sprite_collision_entry','sprite_mixed_entry'):
        stub=new_parts[result[name]]
        assert stub[:2]==RBSR and unpack_from('>H',stub,2)[0]==result['sprite_group']
    assert len(new_parts)==257 and 0<result['unit142']<=65534
    assert result['core_group']<result['sprite_group']
    print('G4_PUBLIC_API_FIXTURE_REMAP_PASS',
          'core-group',core_group,'life-group',life_group,
          'sprite',result['sprite_group'],'bob',result['bob_group'],
          'core-bytes',result['unit142'],'entry-mapping',len(mapping),flush=True)
    return result


class G4Public(V12):
    """Keep alpha.14 full native CPU/OS fixture and mutate only video geometry."""
    def __init__(self,*args,**kwargs):
        self.trace_enabled=False
        self.native_trace=[]
        self.os_moves=[]
        super().__init__(*args,**kwargs)
        for label in ('s2d_pub_preget','s2d_pub_context_now',
                      's2d_pub_palette','s2d_pub_expect',
                      's2d_pub_retire_failed','s2d_pub_new_root'):
            offset=self.SOURCE_SYMBOLS.get(label)
            if offset is not None:
                # VASM receipts address the native payload; this public
                # fixture maps its V2 dispatcher before that payload.
                entry=CODE+len(DISPATCH_V2)+offset
                self.uc.hook_add(UC_HOOK_CODE,self.trace_entry,
                                 user_data=label,begin=entry,end=entry)

    def trace_entry(self,u,address,size,name):
        if self.trace_enabled:
            a2=u.reg_read(UC_M68K_REG_A2)
            d0=u.reg_read(UC_M68K_REG_D0)
            phase=(self.get(a2+132) if STACK-4096<=a2<=STACK-136 else None)
            self.native_trace.append((name,hex(d0),phase))

    def screen_geometry(self,w,h,colors=256,cm_count=256):
        assert 16<=w<=32767 and 1<=h<=32767 and colors in (16,256)
        self.screen_w,self.screen_h=w,h
        self.put32(STATE+12,w)
        self.put32(STATE+16,h)
        self.put32(STATE+20,colors)
        self.put32(STATE+28,4 if colors==16 else 8)
        self.put16(VP+24,w)
        self.put16(VP+26,h)
        self.put16(COLORMAP+2,cm_count)

    def model_move(self,p,x,y):
        # V40 simplesprites.asm 39.41, blob 9795ab23dfb810f04511002fc05d20df48203027:
        # positions are WORDs (1169-1170), and pointer clipping is signed
        # y>DHeight OR signed16((y>>LACE)+height)<0 (1471-1478).
        # In particular y==DHeight is NOT the neutral-pointer condition.
        assert p in self.ext
        ch=self.word(p+10)
        data,sw,sh,attached=self.ext[p]
        assert ch in CHANNELS and (ch!=1 or not attached)
        x,y=signed_word(x),signed_word(y)
        self.put16(p+6,x & 65535)
        self.put16(p+8,y & 65535)
        self.put32(FAST_TABLE+4*ch,p)
        hidden=self.os_hidden(y,self.word(p+4))
        self.copper(ch,NEUTRAL if hidden else data)
        self.os_moves.append((ch,x,y,hidden))
        if not ch&1:
            odd=self.get(FAST_TABLE+4*(ch+1))
            if odd in self.ext and self.ext[odd][3]:
                self.model_move(odd,x,y)

    def os_hidden(self,y,height):
        mode=self.word(VP+32)
        y=signed_word(y)
        return (bool(mode & 0x2000) or
                y>signed_word(self.word(VP+26)) or
                signed_word((y>>1 if mode & 4 else y)+height)<0)

    def on_code(self,uc,address,size,user):
        if address!=GFX-1026 or not getattr(self,'pointer_ready',False):
            return super().on_code(uc,address,size,user)
        # Retain the qualified parent's ownership/phase/peer assertions;
        # only its fixed (0,257) ChangeExtSpriteA model is generalized.
        # V40 source lines1043-1045 copies old ss_x/ss_y, then MoveSprite.
        before=self.os_pointer()
        a0=uc.reg_read(UC_M68K_REG_A0)
        a1=uc.reg_read(UC_M68K_REG_A1)
        a2=uc.reg_read(UC_M68K_REG_A2)
        assert a0==VP and a1 in self.ext and self.depth==0
        ch=self.word(a1+10)
        r,part=self.owner(ch)
        mask=self.read(GFX+166,1)[0]
        assert self.get(r+24)==15 and mask & (1<<ch)
        primary=self.get(r+20)
        affected=(primary,primary+1) if self.get(r+16)==4 else (primary,)
        peers={c:self.snapshot_channel(c) for c in CHANNELS if c not in affected}
        assert a2 in self.ext and a1!=a2
        assert self.read(uc.reg_read(UC_M68K_REG_A3),8)==bytes(8)
        assert all(self.pointer(c)==NEUTRAL for c in affected)
        x=signed_word(self.word(a1+6))
        y=signed_word(self.word(a1+8))
        assert x==0 and self.os_hidden(y,self.word(a1+4))
        assert self.os_hidden(y,self.word(a2+4))
        result=0
        if not self.change_fail:
            self.put16(a2+10,ch)
            self.model_move(a2,x,y)
            self.ext_events.append(('change',ch))
            result=0xffffffff
        assert all(self.snapshot_channel(c)==v for c,v in peers.items())
        assert self.os_pointer()==before
        self.volatile(uc,result)

    def published(self,ch,ident,x,y,mode=0):
        """Independent full-screen rectangle/key oracle, no fixed SCREEN."""
        r=self.record(ch)
        im=self.original(ch,ident)
        sw,sh=self.screen_w,self.screen_h
        hx=im.hotspot_x
        hy=im.hotspot_y
        ox=x-(im.width-1-hx if mode&1 else hx)
        oy=y-(im.height-1-hy if mode&2 else hy)
        left=max(0,ox)
        top=max(0,oy)
        right=min(sw,ox+im.width)
        bottom=min(sh,oy+im.height)
        if left>=right or top>=bottom:
            expected_key=0x80000000
            expected_lr=expected_tb=0
            px=py=dx=dy=0
            clip=(0,0,0,0)
        else:
            px=max(0,min(ox,sw-im.width))
            py=max(0,min(oy,sh-im.height))
            dx,dy=ox-px,oy-py
            expected_key=((dx&65535)<<16)|(dy&65535)
            expected_lr=((left-px)<<16)|(right-px)
            expected_tb=((top-py)<<16)|(bottom-py)
            clip=(left-px,top-py,right-px,bottom-py)
        assert self.get(r+196)==mode,(sw,sh,'mode')
        assert self.get(r+176)==expected_key,(sw,sh,x,y,'key',
                         hex(self.get(r+176)),hex(expected_key))
        assert self.get(r+200)==expected_lr,(sw,sh,x,y,'lr',
                         hex(self.get(r+200)),hex(expected_lr))
        assert self.get(r+204)==expected_tb,(sw,sh,x,y,'tb',
                         hex(self.get(r+204)),hex(expected_tb))
        assert self.coords(self.get(r+96))==(x,y,ident,ch//2),(
            sw,sh,self.coords(self.get(r+96)))
        assert self.get(r+24)==31 and self.get(r+104)==ident
        # Pixel oracle uses original planes plus independently calculated
        # viewport intersection. It also checks a fully clipped blank.
        stride=im.width//8
        planes=[raster(plane(im,i),im.width,im.height,mode,dx,dy,clip)
                for i in range(im.depth)]
        for part,offset in enumerate((52,56) if im.depth==4 else (52,)):
            ext=self.get(r+offset)
            data,width,height,attached=self.ext[ext]
            assert (width,height,attached)==(im.width,im.height,bool(part))
            assert self.get(FAST_TABLE+4*(ch+part))==ext
            assert self.pointer(ch+part)==data
            assert (signed_word(self.word(ext+6)),signed_word(self.word(ext+8)))==(px,py)
            want=b''.join(planes[2*part][row*stride:(row+1)*stride]+
                          planes[2*part+1][row*stride:(row+1)*stride]
                          for row in range(height))
            assert self.read(data+2*stride,len(want))==want,(sw,sh,ch,'pixels')
            assert self.read(data+3,1)[0]>>7==int(attached)
            assert self.read(data+stride+1,1)[0]>>7==int(attached)
        if im.depth==2:
            assert all(not self.get(r+i) for i in (8,56,76))
        self.owned()


def positive(image,info,layout,width,geometry,colors,lace=False):
    w,h=geometry
    placement='runtime' if layout=='runtime' else 'direct'
    m=G4Public(image,info,layout,width,40,placement)
    m.screen_geometry(w,h,colors)
    if lace:
        m.put16(VP+32,m.word(VP+32) | 4)
    pointer=m.os_pointer()
    x=w-28
    y=h-28
    m.trace_enabled=True
    rc=m.sprite5(n=17,image=1,layer=1,x=x,y=y)
    m.trace_enabled=False
    if rc!=1:
        print('G4_P9_SHOW_REFUSAL',layout,width,geometry,colors,rc,
              'native_trace',m.native_trace[-25:],
              'events',m.ext_events[-18:],'root',hex(m.get(m.cell)),
              'mask',m.read(GFX+166,1).hex(),flush=True)
        for qw,qh,qc in ((320,256,256),(320,256,16),
                         (352,288,256),(352,288,16)):
            probe=G4Public(image,info,layout,width,40,placement)
            probe.screen_geometry(qw,qh,qc)
            probe.trace_enabled=True
            qrc=probe.sprite5(n=17,image=1,layer=1,
                              x=qw-28,y=qh-28)
            probe.trace_enabled=False
            print('G4_P9_DIAGNOSTIC_MATRIX',layout,width,qw,qh,qc,
                  qrc,probe.native_trace[-8:],probe.ext_events[-12:],
                  flush=True)
            del probe
            gc.collect()
    assert rc==1,('show',layout,width,geometry,colors,rc)
    m.published(2,1,x,y)
    assert m.os_pointer()==pointer
    # Second native public entry; peer and system pointer ownership survive.
    assert m.sprite5(n=42,image=7,layer=2,x=x-4,y=y-3)==1
    m.published(4,7,x-4,y-3)
    assert m.col(17,42,0)==1,('rectangle overlap',layout,geometry)
    assert m.sprite5(n=17,image=2,layer=1,x=x-8,y=y-6)==1
    m.published(2,2,x-8,y-6)
    assert m.flip(17,1)==1
    m.published(2,2,x-8,y-6,1)
    # Fully outside uses a blank at a valid physical origin; moving
    # back must rebuild the visible pixels without stale cache contents.
    assert m.sprite5(n=17,image=2,layer=1,x=w+width,y=h+20)==1
    m.published(2,2,w+width,h+20,1)
    assert m.sprite5(n=17,image=2,layer=1,x=x-8,y=y-6)==1
    m.published(2,2,x-8,y-6,1)
    hidden=[y for _,_,y,is_hidden in m.os_moves if is_hidden]
    assert hidden,('missing hidden publication',layout,geometry)
    if h==32767:
        # A negative sentinel derived from the <=256-line image is in
        # [-513,-3]. A wrapped positive H+1 would become -32768 instead.
        assert all(-513<=y<=-3 for y in hidden),('signed WORD fallback',hidden)
    else:
        assert all(y>h for y in hidden),('off-viewport hide',h,hidden)
    assert m.os_pointer()==pointer
    assert m.off(17)==1 and m.off(42)==1
    m.empty_wide()
    assert m.os_pointer()==pointer
    del m
    gc.collect()
    print('G4_PUBLIC_API_CYCLE_MC68020_PASS',layout,width,w,h,colors,
          'lace-bit',int(lace),flush=True)
    return 1


def refusals(image,info):
    m=G4Public(image,info,'runtime',16,40,'runtime')
    m.screen_geometry(352,288,16,31)
    original=m.os_pointer()
    events=tuple(m.ext_events)
    assert m.sprite5(n=17,image=1,layer=1,x=310,y=274)<0
    assert tuple(m.ext_events)==events
    assert m.os_pointer()==original
    m.empty_wide()
    m.screen_geometry(352,288,16,32)
    assert m.sprite5(n=17,image=1,layer=1,x=310,y=274)==1
    m.published(2,1,310,274)
    prev=m.peer(2)
    m.put16(VP+24,319)
    assert m.sprite5(n=17,image=2,layer=1,x=312,y=276)<0
    assert m.peer(2)==prev
    m.put16(VP+24,352)
    assert m.sprite5(n=17,image=2,layer=1,x=312,y=276)==1
    m.published(2,2,312,276)
    assert m.os_pointer()==original
    assert m.bankfree(29)==1
    m.empty_wide()
    del m
    gc.collect()
    print('G4_PUBLIC_API_REFUSALS_MC68020_PASS',flush=True)
    return 4


def failure_cleanup(image,info,layout,geometry):
    """Exercise failures after allocation and after a real hidden Move."""
    placement='runtime' if layout=='runtime' else 'direct'
    w,h=geometry
    count=0
    for allocation in (1,2,3,4):
        m=G4Public(image,info,layout,32,40,placement)
        m.screen_geometry(w,h,16)
        pointer=m.os_pointer()
        m.fail_ext_at=allocation
        assert m.sprite5(n=17,image=7,layer=1,x=w-28,y=h-28)<0
        assert m.ext_allocs==allocation
        m.empty_wide()
        assert m.os_pointer()==pointer
        count+=1
        del m
        gc.collect()
    for first_show in (True,False):
        m=G4Public(image,info,layout,32,40,placement)
        m.screen_geometry(w,h,16)
        pointer=m.os_pointer()
        if not first_show:
            assert m.sprite5(n=17,image=7,layer=1,x=w-28,y=h-28)==1
            m.published(2,7,w-28,h-28)
        moves=len(m.os_moves)
        changes=sum(e[0]=='change' for e in m.ext_events)
        m.change_fail=True
        ident=7 if first_show else 8
        assert m.sprite5(n=17,image=ident,layer=1,x=w-24,y=h-24)<0
        assert any(hidden for _,_,_,hidden in m.os_moves[moves:])
        assert sum(e[0]=='change' for e in m.ext_events)==changes
        assert any(e[0]=='release' for e in m.ext_events)
        m.empty_wide()
        assert m.os_pointer()==pointer
        count+=1
        del m
        gc.collect()
    print('G4_PUBLIC_API_FAILURE_CLEANUP_MC68020_PASS',layout,geometry,count,
          'allocation/first-change/exchange',flush=True)
    return count


def transactions(image,info):
    """Replay P9 on the caller's authenticated image and entry receipts."""
    G4Public.SOURCE_SYMBOLS=info['source_symbols']
    count=0
    # Limited first transversals, not a disguised 15,000-case manual test.
    for layout,width,geometry,colors,lace in (
      ('runtime',16,(320,256),256,False),
      ('runtime',32,(160,128),16,False),
      ('runtime',32,(352,288),16,False),
      ('compiled',16,(352,288),256,False),
      ('compiled',64,(640,480),256,False),
      ('runtime',16,(352,32766),16,False),
      ('compiled',32,(352,32766),256,False),
      ('runtime',16,(352,32767),16,False),
      ('compiled',64,(640,32767),256,True),
    ):
        count+=positive(image,info,layout,width,geometry,colors,lace)
    count+=refusals(image,info)
    count+=failure_cleanup(image,info,'runtime',(352,288))
    count+=failure_cleanup(image,info,'compiled',(352,32767))
    print('G4_PUBLIC_API_TRANSACTION_MC68020_PASS',count,
          'OS MODELED; AMOS B/C/D NOT RUN',flush=True)
    return count


def run(image,report,vasm,reference_alpha14):
    info=model_info(image,report,vasm,reference_alpha14)
    from test_m19_g4_bob_resolve_cpu import run as resolver_run
    resolver=resolver_run(image,info)
    assert resolver==380, ('G4 P11 Bob resolver coverage',resolver)
    from test_m19_g4_sprite_bob_active_cpu import run as active_run
    active=active_run(image,info)
    assert active==2, ('G4 P11 active Sprite/Bob coverage',active)
    count=transactions(image,info)
    assert count==25, ('G4 P9 public transaction coverage',count)
    from test_m19_g4_sprite_commands_cpu import run as command_run
    from test_m19_g4_sprite_lifecycle_cpu import run as lifecycle_run
    from test_m19_g4_sprite_bob_cpu import run as mixed_run
    commands=command_run(image,info)
    lifecycle=lifecycle_run(image,info)
    mixed=mixed_run(image,info)
    assert (commands,lifecycle,mixed)==(6,18,2), (commands,lifecycle,mixed)
    print('G4_P10_PUBLIC_TOKEN_LIFECYCLE_MC68020_PASS',commands+lifecycle+mixed,
          'commands',commands,'lifecycle',lifecycle,'mixed',mixed,
          report['sha256'],'OS MODELED; AMOS B/C/D NOT RUN',flush=True)
    print('G4_P11_DYNAMIC_BOB_COEXISTENCE_MC68020_PASS',
          'resolver',resolver,'active cycles',active,'public transactions',count,
          'commands',commands,'lifecycle',lifecycle,'mixed',mixed,
          report['sha256'],'AMOS/OS/BLITTER MODELED; AMOS B/C/D NOT RUN',flush=True)
    return resolver+active+count+commands+lifecycle+mixed
