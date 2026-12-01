#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3 read-only exact v12 campaign and delivery receipt.

The alpha.10 ASC/ABK are authenticated inputs. All original 24 AGSP
images are preserved. Append two simple pair0 frames per width.
A native context refusal is reported separately from functional failure
and cannot certify the seventh channel. No writes to dist or current.
"""
import argparse,base64,json,tempfile
from pathlib import Path
from amos_preflight import analyze_source
from test_current_ram_log import verify
from prepare_m19_s3a1_delivery import campaign as parent_campaign,replace
from m19_s1_agsp_bank import parse_abk,put_capture,make_abk
from m19_s2d_visual_fixture import RGB,pixels
from m19_s2k_gate_identity import protected_identity,identity,ROOT

ASC_SHA='1192f2d873b772579f94c4d9226d4f4583f894565f0b38288b0a8673f21945f1'
ABK_SHA='df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a'
ABK_BLOB='fcc7f978aa73ae755d8028905f8e4a84c001214e'

SIMPLE="""   ' S3a.2: old six slots full. Channel 1 is AUTO only.
   _STAGE=310 : _PTR_ID=25+2*_CW
   _RC=Aga Sprite(7,8,200,_BASE)
   If _RC=1 or Aga I Sprite(7)<>-32769
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _PTR_REF=_PTR_REF+1
   _RC=Aga Sprite(7,8,200,_PTR_ID,1)
   If _RC=1 or Aga I Sprite(7)<>-32769
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _PTR_REF=_PTR_REF+1
   _RC=Aga Sprite(7,8,200,_BASE+6)
   If _RC=1 or Aga I Sprite(7)<>-32769
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _PTR_REF=_PTR_REF+1
   _STAGE=311
   _RC=Aga Sprite(7,8,200,_PTR_ID)
   Print #1,"POINTER WIDTH ";_WIDTH;" SIMPLE RC ";_RC
   If _RC=1
      If Aga Sprite Layer(7)<>0 or Aga I Sprite(7)<>_PTR_ID
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite(64,8,200,_PTR_ID)
      If _RC=1 or Aga I Sprite(64)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite(7,16,200,_PTR_ID+1)
      If _RC<>1
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite Flip(7,1)
      If _RC<>1 or Aga I Sprite(7)<>_PTR_ID+1
         _ERR=_STAGE : Goto _CLEANUP
      End If
      If Aga X Sprite(7)<>16 or Aga Y Sprite(7)<>200
         _ERR=_STAGE : Goto _CLEANUP
      End If
      If Aga Sprite Col(7,1,0)<>0 or Aga Sprite Col(7,1,1)<>0
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _CAPTION$="7 SIMPLE - CHECK MOUSE POINTER"
      Gosub _PAGE
      If _ERR<>0
         Goto _CLEANUP
      End If
      _RC=Aga Sprite Off(7)
      If _RC<>1 or Aga I Sprite(7)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite(7,8,200,_PTR_ID)
      If _RC<>1 or Aga Sprite Layer(7)<>0
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite Off(7)
      If _RC<>1 or Aga I Sprite(7)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _PTR_OK=_PTR_OK+1
   Else
      If Aga I Sprite(7)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _PTR_SKIP=_PTR_SKIP+1
      _CAPTION$="6 SIMPLE - POINTER GUARD REFUSAL"
      Gosub _PAGE
      If _ERR<>0
         Goto _CLEANUP
      End If
   End If
   _STAGE=312
   For _LAY=1 To 3
      For _PAR=0 To 1
         _N=2*_LAY-1+_PAR
         _XX=32+96*(_LAY-1) : _YY=64+64*_PAR
         _IM=_BASE+2*(_LAY-1)
         If Aga X Sprite(_N)<>_XX or Aga Y Sprite(_N)<>_YY or Aga I Sprite(_N)<>_IM
            _ERR=_STAGE : Goto _CLEANUP
         End If
      Next _PAR
   Next _LAY
"""

MIXED="""   _STAGE=313
   _RC=Aga Sprite(7,8,200,_PTR_ID)
   Print #1,"POINTER WIDTH ";_WIDTH;" MIXED RC ";_RC
   If _RC=1
      If Aga Sprite Layer(7)<>0 or Aga I Sprite(7)<>_PTR_ID
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite Off(7)
      If _RC<>1 or Aga I Sprite(7)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _PTR_MIX_OK=_PTR_MIX_OK+1
   Else
      If Aga I Sprite(7)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _PTR_MIX_SKIP=_PTR_MIX_SKIP+1
   End If
   For _LAY=1 To 3
      If Aga I Sprite(_LAY)<>_BASE+7 or Aga Sprite Layer(_LAY)<>_LAY
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _LAY
"""


def campaign(active_asc,active_bank):
    witnesses=protected_identity()
    asc=active_asc.read_bytes()
    old=active_bank.read_bytes()
    assert identity(asc)['sha256']==ASC_SHA and len(asc)==20326
    assert asc==parent_campaign()
    assert identity(old)==dict(bytes=6836,sha256=ABK_SHA,git_blob=ABK_BLOB)
    assert old==(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    number,flags,prior=parse_abk(old)
    assert (number,flags)==(29,1)
    assert tuple(im.image_id for im in prior.images)==tuple(range(1,25))
    payload=prior.raw
    for i,w in enumerate((16,32,64)):
        # Establish that wrong palette and separated collision tests are
        # discriminating for the exact original bank, not a mock image.
        for pair in range(3):
            im=prior.image(1+i*8+2*pair)
            assert im.palette[3:12]!=RGB[:9]
            assert abs(im.hotspot_y)<64
        for f in (0,1):
            payload=put_capture(payload,25+2*i+f,pixels(w,16,3,f),w,16,
                                0,0,w,16,bytes(3)+RGB[:9],0,mode='s2')
    bank=make_abk(number,payload)
    _,_,new=parse_abk(bank)
    assert new.images[:24]==prior.images and len(new.images)==30
    for i,w in enumerate((16,32,64)):
        for f in (0,1):
            im=new.image(25+2*i+f)
            assert (im.width,im.height,im.depth,im.opaque_count)==(w,16,2,3)
            assert im.palette[:12]==bytes(3)+RGB[:9]
            assert bytes(im.index(x,y) for y in range(16) for x in range(w))==pixels(w,16,3,f)
    n=len(payload)
    s=asc.decode('ascii').replace('M19_S3A1_','M19_S3A2_')
    s=replace(s,'SOURCE_TAG M19_S3A2_CHANNELS_V1','SOURCE_TAG M19_S3A2_POINTER_V1')
    s=replace(s,"' M19 S3a.1 alpha.10 - six channels and inherited collisions.",
              "' M19 S3a.2 alpha.11 - protected seventh sprite and inherited checks.")
    s=replace(s,'_BOB_OWN=0 : _STAGE=1 : _CHAN_OK=0',
              '_BOB_OWN=0 : _STAGE=1 : _CHAN_OK=0\n_PTR_OK=0 : _PTR_SKIP=0 : _PTR_REF=0\n_PTR_MIX_OK=0 : _PTR_MIX_SKIP=0')
    s=replace(s,'   _STAGE=302 : _FRAME=0\n',SIMPLE+'   _STAGE=302 : _FRAME=0\n')
    s=replace(s,'   _CAPTION$="3 ATTACHED SPRITES"\n   Gosub _PAGE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n',
              '   _CAPTION$="3 ATTACHED SPRITES"\n   Gosub _PAGE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n'+MIXED)
    assert s.count('6816')==5 and s.count('6815')==1
    s=s.replace('6816',str(n)).replace('6815',str(n-1))
    s=replace(s,'_VIS_OK=32 and _CHAN_OK=216','_VIS_OK=35 and _CHAN_OK=216')
    s=replace(s,'      _RESULT=1 : _VERDICT$="VISUAL_CONFIRMATION_REQUIRED"\n',
              '      If _PTR_REF=9 and _PTR_OK+_PTR_SKIP=3 and _PTR_MIX_OK+_PTR_MIX_SKIP=3\n'
              '         If _PTR_OK=3 and _PTR_MIX_OK=3\n'
              '            _RESULT=1 : _VERDICT$="VISUAL_CONFIRMATION_REQUIRED"\n'
              '         Else\n'
              '            _VERDICT$="POINTER_CONTEXT_REFUSED"\n'
              '         End If\n'
              '      End If\n')
    s=replace(s,'Print #1,"CHANNEL_OK ";_CHAN_OK\n',
              'Print #1,"CHANNEL_OK ";_CHAN_OK\n'
              'Print #1,"PTR_OK ";_PTR_OK;" PTR_SKIP ";_PTR_SKIP;" PTR_REF ";_PTR_REF\n'
              'Print #1,"PTR_MIX_OK ";_PTR_MIX_OK;" PTR_MIX_SKIP ";_PTR_MIX_SKIP\n')
    assert all(len(line)<=220 for line in s.splitlines())
    with tempfile.TemporaryDirectory(prefix='s3a2_campaign_') as t:
        p=Path(t)/'SPRITE_PUBLIC.asc'
        p.write_bytes(s.encode('ascii'))
        assert not analyze_source(p,strict_target=True)
        verify(s)
    assert protected_identity()==witnesses
    return s.encode('ascii'),bank


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--active-alpha10',required=True,type=Path)
    p.add_argument('--active-dir',required=True,type=Path)
    p.add_argument('--vasm',type=Path)
    a=p.parse_args()
    from build_m19_s3a2_in_memory import build_s3a2,protected
    from test_m19_s3a2_integrated_gate_a import exact
    before=protected();witnesses=protected_identity()
    args=(a.active_dir/'SPRITE_PUBLIC.asc',a.active_dir/'AGSP_HOTSPOT_TEST.ABK')
    asc,bank=campaign(*args)
    assert (asc,bank)==campaign(*args)
    print('S3A2_CAMPAIGN_PREFLIGHT_PASS',identity(asc),identity(bank),
          'BYTE_OK',len(bank)-20,'VIS_OK',35,flush=True)
    if a.vasm:
        image,info=build_s3a2(a.vasm,a.active_alpha10)
        exact(image,info)
        assert (image,info)==build_s3a2(a.vasm,a.active_alpha10)
        for tag,data in (('LIB',image),('ASC',asc),('ABK',bank)):
            print('S3A2_DELIVERY_ID',tag,json.dumps(identity(data),sort_keys=True),flush=True)
            for i in range(0,len(data),1536):
                print('S3A2_PAYLOAD',tag,i//1536,base64.b64encode(data[i:i+1536]).decode(),flush=True)
        print('S3A2_DELIVERY_BYTES_AND_PREFLIGHT_PASS_NOT_ACTIVATION',flush=True)
    assert protected()==before and protected_identity()==witnesses


if __name__=='__main__':main()
