#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only final alpha.15 preview and exact future single-campaign source.

Never writes a Lib or changes the live campaign. The final tested integration
image is authenticated before its title-only transformation. This is a
qualification receipt, not permission to install or publish.
"""
import json
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory
from subprocess import check_call
import sys
from compiler_relocation import unpack_ap20,repack_ap20,RBSR,GETP
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from m19_s2k_gate_identity import identity

PARENT_SHA='9cd5fc7f9328fbdbb297a5866053be9f9aecbb8062fc630e46d3d26f9e6b583a'
PARENT_REF='ea13ec22f34442b13887e562c66dcc0e99a32ba7'
PARENT_RUN=47532371697
PROTECTED={
    'dist/AMOSPro_AGA.Lib':'e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7',
    'dist/AMOSPro_AGA_LAST_GOOD.Lib':'a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc',
    'tests/current/SPRITE_PUBLIC.asc':'39945dbbd6d3cb04fca693d6736f0ac6820fbee2e2345a836fb67b4b7cdb8c36',
    'tests/current/AGSP_HOTSPOT_TEST.ABK':'b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0',
}
PHASE="' S3a.3: classic results above are kept, then a fresh exclusive screen per width.\n_STAGE=400\n_RC=Aga Mouse Cursor(1)\nIf _RC<>1\n   _ERR=_STAGE : Goto _CLEANUP\nEnd If\n_HIDDEN=0\nAga Screen Close\nAmos To Front\nFor _WAIT=1 To 4\n   Wait Vbl\nNext _WAIT\nIf Aga Mouse X<>-1\n   _ERR=_STAGE : Goto _CLEANUP\nEnd If\n_OPEN=0\nTrap Load _ABK$,29\n_IO=Errtrap\nIf Length(29)<>0\n   _ASSET=1\nEnd If\nIf _IO<>0 or Length(29)<>8288\n   _ERR=401 : Goto _CLEANUP\nEnd If\nFor _CW=0 To 2\n   _WIDTH=16\n   If _CW=1\n      _WIDTH=32\n   End If\n   If _CW=2\n      _WIDTH=64\n   End If\n   _BASE=1+8*_CW : _PTR_ID=25+2*_CW\n   _STAGE=410\n   _CLOSED=0\n   _RC=Aga Sprite Exclusive(1)\n   Print #1,\"EX WIDTH \";_WIDTH;\" SELECT \";_RC\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _OPEN=Aga Screen Open(320,256,256,$21000)\n   Print #1,\"EX WIDTH \";_WIDTH;\" OPEN \";_OPEN\n   If _OPEN=-211\n      _OPEN=1 : _ERR=_STAGE : Goto _CLEANUP\n   End If\n   If _OPEN<>1\n      _RC=Aga Sprite Exclusive(0)\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   Amos To Back\n   Aga Wait Vbl\n   Aga Wait Vbl\n   _RC=Aga Double Buffer\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   Gosub _EX_PALETTE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n   Aga Sprite Bank 29\n   _SELECTED=1\n   Aga Bob Bank 24\n   _STAGE=411\n   For _LAY=1 To 3\n      For _PAR=0 To 1\n         _N=2*_LAY-1+_PAR\n         _XX=32+96*(_LAY-1) : _YY=64+64*_PAR\n         _IM=_BASE+2*(_LAY-1)\n         _RC=Aga Sprite(_N,_XX,_YY,_IM,_LAY)\n         If _RC<>1\n            _ERR=_STAGE : Goto _CLEANUP\n         End If\n      Next _PAR\n   Next _LAY\n   For _N=7 To 8\n      _XX=16+96*(_N-7)\n      _RC=Aga Sprite(_N,_XX,200,_PTR_ID)\n      Print #1,\"EX WIDTH \";_WIDTH;\" LOW ID \";_N;\" RC \";_RC\n      If _RC<>1\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      If Aga Sprite Layer(_N)<>0 or Aga I Sprite(_N)<>_PTR_ID\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n   Next _N\n   _RC=Aga Sprite(64,16,200,_PTR_ID)\n   If _RC=1 or Aga I Sprite(64)<>-32769\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _EX8=_EX8+1\n   _CAPTION$=\"EXCLUSIVE: 8 SIMPLE\"\n   Gosub _EX_PAGE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n   _STAGE=412\n   Aga Bob 17,280,16,2\n   _RC=Aga Bob Auto Update(1)\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   For _CY=1 To 4\n      _XX=16+_CY : _IM=_PTR_ID+(_CY Mod 2)\n      _RC=Aga Sprite(7,_XX,200,_IM)\n      If _RC<>1\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      _RC=Aga Sprite Flip(7,_CY Mod 2)\n      If _RC<>1\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      If Aga X Sprite(7)<>_XX or Aga Y Sprite(7)<>200 or Aga I Sprite(7)<>_IM\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      _RC=Aga Sprite Col(7,8,0)\n      If _RC<>0\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      _RC=Aga Sprite Bob Col(7,17,0)\n      If _RC<>0\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      _RC=Aga Swap\n      If _RC<>1\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n      _EX_DB=_EX_DB+1\n   Next _CY\n   _RC=Aga Bob Auto Update(0)\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   Aga Bob Off 17\n   _STAGE=413\n   For _N=7 To 8\n      _RC=Aga Sprite Off(_N)\n      If _RC<>1 or Aga I Sprite(_N)<>-32769\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n   Next _N\n   _RC=Aga Swap\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _RC=Aga Sprite(7,16,200,_PTR_ID)\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _RC=Aga Sprite(8,112,200,_PTR_ID)\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _EX_REARM=_EX_REARM+1\n   _STAGE=414\n   _CAPTION$=\"FOCUS: 8 SIMPLE BEFORE SWITCH\"\n   Gosub _EX_PAGE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n   Print #1,\"EX FOCUS OUT WIDTH \";_WIDTH\n   Amos To Front\n   For _WAIT=1 To 150\n      Wait Vbl\n   Next _WAIT\n   Amos To Back\n   For _WAIT=1 To 8\n      Wait Vbl\n   Next _WAIT\n   _RC=Aga Sprite(7,24,200,_PTR_ID)\n   Print #1,\"EX FOCUS RETURN WIDTH \";_WIDTH;\" MOVE \";_RC\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _CAPTION$=\"FOCUS: 8 SIMPLE AFTER SWITCH\"\n   Gosub _EX_PAGE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n   _EX_FOCUS=_EX_FOCUS+1\n   _STAGE=415\n   For _N=1 To 8\n      _RC=Aga Sprite Off(_N)\n      If _RC<>1\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n   Next _N\n   For _N=1 To 3\n      _XX=32+96*(_N-1)\n      _RC=Aga Sprite(_N,_XX,80,_BASE+6,_N)\n      If _RC<>1\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n   Next _N\n   _RC=Aga Sprite(4,16,176,_BASE+6)\n   If _RC<>1 or Aga Sprite Layer(4)<>0\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _RC=Aga Sprite(4,24,176,_BASE+7)\n   If _RC<>1 or Aga I Sprite(4)<>_BASE+7\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _RC=Aga Sprite Flip(4,1)\n   If _RC<>1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _RC=Aga Sprite(64,16,176,_BASE+6)\n   If _RC=1 or Aga I Sprite(64)<>-32769\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _EX4=_EX4+1\n   _CAPTION$=\"EXCLUSIVE: 4 ATTACHED - CLOSE LIVE\"\n   Gosub _EX_PAGE\n   If _ERR<>0\n      Goto _CLEANUP\n   End If\n   _STAGE=416\n   ' Deliberately close with all four attached objects still present.\n   Aga Screen Close\n   Amos To Front\n   For _WAIT=1 To 4\n      Wait Vbl\n   Next _WAIT\n   If Aga Mouse X<>-1\n      _ERR=_STAGE : Goto _CLEANUP\n   End If\n   _OPEN=0 : _SELECTED=0 : _CLOSED=1\n   For _N=1 To 8\n      If Aga I Sprite(_N)<>-32769\n         _ERR=_STAGE : Goto _CLEANUP\n      End If\n   Next _N\n   _EX_CLOSE=_EX_CLOSE+1\n   Print #1,\"EX WIDTH \";_WIDTH;\" PASS\"\nNext _CW\n"
PAGE="_EX_PAGE:\nIf _ERR<>0\n   Return\nEnd If\n_RC=Aga Blit Fill(0,0,320,40,0)\nIf _RC<>1\n   _ERR=_STAGE : Return\nEnd If\n_RC=Aga Text(8,20,1,_CAPTION$)\nIf _RC<>1\n   _ERR=_STAGE : Return\nEnd If\n_RC=Aga Swap\nIf _RC<>1\n   _ERR=_STAGE : Return\nEnd If\n_EX_VIS=_EX_VIS+1\nFor _WAIT=1 To 100\n   Aga Wait Vbl\nNext _WAIT\nReturn\n"

def once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)

def protected(root):
    out={p:identity((root/p).read_bytes()) for p in PROTECTED}
    assert all(out[p]['sha256']==s for p,s in PROTECTED.items())
    assert sorted(p.name for p in (root/'tests/current').glob('*.asc'))==['SPRITE_PUBLIC.asc']
    return out

def campaign(raw):
    assert sha256(raw).hexdigest()==PROTECTED['tests/current/SPRITE_PUBLIC.asc']
    eol='\r\n' if b'\r\n' in raw else '\n'
    s=raw.decode('ascii').replace('\r\n','\n')
    assert s.replace('\n',eol).encode('ascii')==raw
    # Inherit the actual proven palette, not a second hand-maintained table.
    palette=s[s.index('_RC=Aga Palette Set(0,12,20,30)'):s.index('_RC=Aga Mouse Cursor(0)')]
    assert 'Aga Palette Set(31,255,0,255)' in palette
    palette=palette.replace('_ERR=12 : Goto _CLEANUP','_ERR=_STAGE : Return')
    s=once(s,"' M19 S3a.2 alpha.11 - protected seventh sprite and inherited checks.","' M19 S3a.3 alpha.15 - full classic then exclusive campaign.")
    s=s.replace('M19_S3A2_','M19_S3A3_')
    s=once(s,'M19_S3A3_POINTER_V1','M19_S3A3_EXCLUSIVE_V1')
    s=once(s,'_PTR_MIX_OK=0 : _PTR_MIX_SKIP=0\n',
        '_PTR_MIX_OK=0 : _PTR_MIX_SKIP=0\n_EX8=0 : _EX4=0 : _EX_DB=0 : _EX_REARM=0 : _EX_FOCUS=0 : _EX_CLOSE=0 : _EX_VIS=0\n')
    s=once(s,'_CLEANUP:\n',PHASE+'_CLEANUP:\n')
    # Preserve the inherited counters; exclusive pages are separate.
    s=once(s,'            _RESULT=1 : _VERDICT$="VISUAL_CONFIRMATION_REQUIRED"\n',
        '            If _EX8=3 and _EX4=3 and _EX_DB=12 and _EX_REARM=3 and _EX_FOCUS=3 and _EX_CLOSE=3 and _EX_VIS=12\n'
        '               _RESULT=1 : _VERDICT$="VISUAL_CONFIRMATION_REQUIRED"\n'
        '            End If\n')
    s=once(s,'Print #1,"CHANNEL_OK ";_CHAN_OK\n',
        "Print #1,\"EX8 \";_EX8;\" EX4 \";_EX4;\" EX_DB \";_EX_DB;\" EX_REARM \";_EX_REARM;\" EX_FOCUS \";_EX_FOCUS;\" EX_CLOSE \";_EX_CLOSE;\" EX_VIS \";_EX_VIS\n"+'Print #1,"CHANNEL_OK ";_CHAN_OK\n')
    s=s.rstrip('\n')+'\n'+PAGE+'_EX_PALETTE:\n'+palette+'Return\n'
    # Catch escaped line breaks outside the AMOS string before export.
    assert r'\nPrint #1' not in s
    assert '\nPrint #1,"CHANNEL_OK ";_CHAN_OK\n' in s
    assert all(len(line)<=220 for line in s.splitlines())
    return s.replace('\n',eol).encode('ascii')

def preview(image,meta,source_root):
    root=Path(source_root).resolve()
    before=protected(root)
    assert sha256(image).hexdigest()==PARENT_SHA==meta['sha256']
    assert meta['focus_return'] and meta['public_db'] and meta['public_exclusive_token']
    assert not meta['installable']
    tok,parts,title=unpack_ap20(image)
    base_tok,_,base_title=unpack_ap20((root/'dist/AMOSPro_AGA.Lib').read_bytes())
    # The experimental title has multiple version occurrences in the
    # AP20 title block. Reconstruct the intended title from the exact
    # authenticated alpha.14 template, not an assumed marker count.
    assert b'alpha.14' in base_title
    assert title==base_title.replace(b'alpha.14',b'I3pubtst'),(title,base_title)
    newtitle=base_title.replace(b'alpha.14',b'alpha.15')
    candidate=repack_ap20(image,tok,parts,newtitle)
    assert len(candidate)==len(image) and unpack_ap20(candidate)==(tok,parts,newtitle)
    assert repack_ap20(candidate,tok,parts,title)==image
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=list(walk_tokens(tok));base=list(walk_tokens(base_tok))
    signatures=lambda r:[(x['name'],x['signature']) for x in r]
    assert signatures(rows)==signatures(base)+[('aga sprite exclusive','00')]
    assert len(parts)==252 and all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert len([r for r in rows if r['signature']])==120
    assert len({r['name'] for r in rows if r['signature']})==119
    exclusive=next(r for r in rows if r['name']=='aga sprite exclusive')
    i=exclusive['function'];stub=parts[i]
    assert parts[i-1]==GETP and stub[:2]==RBSR
    assert unpack_from('>H',stub,2)[0]==meta['core_group']
    pc16_displacements(parts)
    raw=campaign((root/'tests/current/SPRITE_PUBLIC.asc').read_bytes())
    assert raw==campaign((root/'tests/current/SPRITE_PUBLIC.asc').read_bytes())
    with TemporaryDirectory(prefix='m19_alpha15_preflight_') as folder:
        p=Path(folder)/'SPRITE_PUBLIC.asc'
        p.write_bytes(raw)
        check_call([sys.executable,'-B',str(root/'tools/amos_preflight.py'),'--strict-target',str(p)])
    assert protected(root)==before
    receipt=dict(stage='alpha.15-title-only-preview',parent_ref=PARENT_REF,parent_run=PARENT_RUN,
        parent_sha256=PARENT_SHA,candidate=identity(candidate),asc=identity(raw),
        abk=before['tests/current/AGSP_HOTSPOT_TEST.ABK'],
        protected=before,commands=119,signatures=120,entries=252,
        installable=False,runtime_tested=False,compiler_tested=False,physical_tested=False,
        lifecycle_free=meta['lifecycle_free'],unit142_free=meta['unit142_free'])
    print('M19_ALPHA15_PREVIEW_PASS '+json.dumps(receipt,sort_keys=True),flush=True)
    return receipt
