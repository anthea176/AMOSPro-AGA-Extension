#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact v11 campaign generation and read-only delivery receipt.

The existing alpha.9 campaign is immutable input. Its collision oracle
and ABK are retained. The generated ASC is NOT installed by this script.
"""
import argparse,base64,json,tempfile
from pathlib import Path
from amos_preflight import analyze_source
from test_current_ram_log import verify
from test_m19_s2k_visual_asc_static import check
from m19_s1_agsp_bank import parse_abk
from m19_s2k_gate_identity import protected_identity,identity,ROOT

BLOCK="""' S3a.1 independent hardware channels; the rank remains a pair.
_STAGE=300 : _WIDTH=16
For _CW=0 To 2
   _BASE=1+8*_CW
   For _LAY=1 To 3
      For _PAR=0 To 1
         _N=2*_LAY-1+_PAR
         _XX=32+96*(_LAY-1) : _YY=64+64*_PAR
         _IM=_BASE+2*(_LAY-1)
         _RC=Aga Sprite(_N,_XX,_YY,_IM,_LAY)
         If _RC<>1
            _ERR=_STAGE : Goto _CLEANUP
         End If
         If Aga X Sprite(_N)<>_XX or Aga Y Sprite(_N)<>_YY or Aga I Sprite(_N)<>_IM
            _ERR=_STAGE : Goto _CLEANUP
         End If
         If Aga Sprite Layer(_N)<>_LAY
            _ERR=_STAGE : Goto _CLEANUP
         End If
         _CHAN_OK=_CHAN_OK+1
      Next _PAR
   Next _LAY
   _STAGE=301
   _RC=Aga Sprite(64,32,32,_BASE,1)
   If _RC=1 or Aga I Sprite(64)<>-32769
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _CHAN_OK=_CHAN_OK+1
   _CAPTION$="6 SIMPLE SPRITES - 3 PAIRS"
   Gosub _PAGE
   If _ERR<>0
      Goto _CLEANUP
   End If
   _STAGE=302 : _FRAME=0
   For _CY=1 To 8
      _FRAME=1-_FRAME
      For _LAY=1 To 3
         For _PAR=0 To 1
            _N=2*_LAY-1+_PAR
            _XX=32+96*(_LAY-1)+_CY : _YY=64+64*_PAR+_CY
            _IM=_BASE+2*(_LAY-1)+_FRAME
            _RC=Aga Sprite(_N,_XX,_YY,_IM,_LAY)
            If _RC<>1
               _ERR=_STAGE : Goto _CLEANUP
            End If
            _RC=Aga Sprite Flip(_N,_FRAME)
            If _RC<>1
               _ERR=_STAGE : Goto _CLEANUP
            End If
         Next _PAR
      Next _LAY
      For _LAY=1 To 3
         For _PAR=0 To 1
            _N=2*_LAY-1+_PAR
            _XX=32+96*(_LAY-1)+_CY : _YY=64+64*_PAR+_CY
            _IM=_BASE+2*(_LAY-1)+_FRAME
            If Aga X Sprite(_N)<>_XX or Aga Y Sprite(_N)<>_YY or Aga I Sprite(_N)<>_IM
               _ERR=_STAGE : Goto _CLEANUP
            End If
            _CHAN_OK=_CHAN_OK+1
         Next _PAR
      Next _LAY
      Aga Wait Vbl
   Next _CY
   _STAGE=303
   For _LAY=1 To 3
      _N=2*_LAY-1 : _PEER=_N+1
      _XX=40+96*(_LAY-1) : _IM=_BASE+2*(_LAY-1)
      _RC=Aga Sprite Off(_PEER)
      If _RC<>1 or Aga I Sprite(_PEER)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      If Aga X Sprite(_N)<>_XX or Aga Y Sprite(_N)<>72 or Aga I Sprite(_N)<>_IM
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite(64,32,32,_BASE+6,_LAY)
      If _RC=1 or Aga I Sprite(64)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _CHAN_OK=_CHAN_OK+1
      _RC=Aga Sprite(_PEER,_XX,136,_IM,_LAY)
      If _RC<>1 or Aga I Sprite(_PEER)<>_IM
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _CHAN_OK=_CHAN_OK+1
      _RC=Aga Sprite Off(_N)
      If _RC<>1 or Aga I Sprite(_N)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
      If Aga X Sprite(_PEER)<>_XX or Aga Y Sprite(_PEER)<>136 or Aga I Sprite(_PEER)<>_IM
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite(_N,_XX,72,_IM,_LAY)
      If _RC<>1 or Aga I Sprite(_N)<>_IM
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _CHAN_OK=_CHAN_OK+1
   Next _LAY
   For _N=1 To 6
      _RC=Aga Sprite Off(_N)
      If _RC<>1 or Aga I Sprite(_N)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _N
   _STAGE=304
   _RC=Aga Sprite(1,32,64,_BASE+6,1)
   If _RC<>1
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _CHAN_OK=_CHAN_OK+1
   For _LAY=2 To 3
      For _PAR=0 To 1
         _N=2*_LAY-1+_PAR
         _IM=_BASE+2*(_LAY-1)
         _RC=Aga Sprite(_N,32+96*(_LAY-1),64+64*_PAR,_IM,_LAY)
         If _RC<>1 or Aga I Sprite(_N)<>_IM
            _ERR=_STAGE : Goto _CLEANUP
         End If
         _CHAN_OK=_CHAN_OK+1
      Next _PAR
   Next _LAY
   _CAPTION$="1 ATTACHED + 4 SIMPLE"
   Gosub _PAGE
   If _ERR<>0
      Goto _CLEANUP
   End If
   _RC=Aga Sprite Bank Free(29)
   If _RC<>1
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _SELECTED=0
   For _N=1 To 6
      If Aga I Sprite(_N)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _N
   Aga Sprite Bank 29
   _SELECTED=1
   _STAGE=305
   For _LAY=1 To 3
      _XX=32+96*(_LAY-1)
      _RC=Aga Sprite(_LAY,_XX,96,_BASE+6,_LAY)
      If _RC<>1
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _RC=Aga Sprite(_LAY,_XX,96,_BASE+7,_LAY)
      If _RC<>1 or Aga I Sprite(_LAY)<>_BASE+7
         _ERR=_STAGE : Goto _CLEANUP
      End If
      _CHAN_OK=_CHAN_OK+1
   Next _LAY
   _CAPTION$="3 ATTACHED SPRITES"
   Gosub _PAGE
   If _ERR<>0
      Goto _CLEANUP
   End If
   For _N=1 To 3
      _RC=Aga Sprite Off(_N)
      If _RC<>1 or Aga I Sprite(_N)<>-32769
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _N
   Print #1,"CHANNEL WIDTH ";_WIDTH;" CHECKS ";_CHAN_OK
   _WIDTH=_WIDTH*2
Next _CW
If _CHAN_OK<>216
   _ERR=306 : Goto _CLEANUP
End If
_STAGE=15
"""

def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def campaign():
    before=protected_identity()
    s=check().decode('ascii')
    active=(ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes()
    assert active==s.encode('ascii')
    _,_,bank=parse_abk((ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes())
    for i,w in enumerate((16,32,64)):
        for j in range(8):
            im=bank.image(1+i*8+j)
            assert im.width==w and im.depth==(2 if j<6 else 4)
    s=s.replace('M19_S2K_', 'M19_S3A1_')
    s=replace(s,"SOURCE_TAG M19_S3A1_COLLISIONS_V1","SOURCE_TAG M19_S3A1_CHANNELS_V1")
    s=replace(s,"' M19 S2k alpha.9 - Sprite/Sprite and Sprite/Bob collisions.",
              "' M19 S3a.1 alpha.10 - six channels and inherited collisions.")
    s=replace(s,"_BOB_OWN=0 : _STAGE=1","_BOB_OWN=0 : _STAGE=1 : _CHAN_OK=0")
    s=replace(s,"_STAGE=15\n_RC=Aga Sprite Col(17,42,0)",BLOCK+"_RC=Aga Sprite Col(17,42,0)")
    s=replace(s,"_VIS_OK=23","_VIS_OK=32 and _CHAN_OK=216")
    s=replace(s,'Print #1,"SS_OK ";_SS_OK;', 'Print #1,"CHANNEL_OK ";_CHAN_OK\nPrint #1,"SS_OK ";_SS_OK;')
    with tempfile.TemporaryDirectory(prefix='s3a1_campaign_') as t:
        p=Path(t)/'SPRITE_PUBLIC.asc'
        p.write_bytes(s.encode('ascii'))
        assert not analyze_source(p,strict_target=True)
        verify(s)
    assert protected_identity()==before
    print('S3A1_CAMPAIGN_PREFLIGHT_PASS',identity(s.encode('ascii')),flush=True)
    return s.encode('ascii')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',type=Path)
    a=p.parse_args()
    asc=campaign()
    if not a.vasm:return
    from build_m19_s3a1_in_memory import build_s3a1,protected
    before=protected();originals=protected_identity()
    image,info=build_s3a1(a.vasm)
    assert (image,info)==build_s3a1(a.vasm)
    bank=(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert protected()==before and protected_identity()==originals
    for tag,data in (('LIB',image),('ASC',asc),('ABK',bank)):
        print('S3A1_DELIVERY_ID',tag,json.dumps(identity(data),sort_keys=True),flush=True)
        for i in range(0,len(data),1536):
            print('S3A1_PAYLOAD',tag,i//1536,base64.b64encode(data[i:i+1536]).decode(),flush=True)
    print('S3A1_DELIVERY_BYTES_AND_PREFLIGHT_PASS_NOT_ACTIVATION',flush=True)
if __name__=='__main__':main()
