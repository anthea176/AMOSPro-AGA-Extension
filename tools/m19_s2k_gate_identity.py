#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2k P3 exact candidate identity and read-only CI receipts.

The active alpha.8 ASC/ABK are protection witnesses only; they are not
a new alpha.9 AMOS collision campaign. Never export an installable Lib.
"""
import json
from hashlib import sha1,sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CANDIDATE=(175200,'4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b','3cad03fe397d4ee3be7cdd6c386d847a03dee18c')
ACTIVE_ASC='fee3d370473258caebeab10101cec650904664971f0acd0530f565d92a8a1d8a'
ACTIVE_ABK='df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a'
ACTIVE_LIB='6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760'
LAST_GOOD='a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc'

def identity(raw):
    return dict(bytes=len(raw),sha256=sha256(raw).hexdigest(),
                git_blob=sha1(f'blob {len(raw)}'.encode()+b'\0'+raw).hexdigest())

def candidate_identity(image,info):
    actual=identity(image)
    assert tuple(actual[k] for k in ('bytes','sha256','git_blob'))==CANDIDATE
    assert all(info[k]==v for k,v in actual.items())
    assert (info['commands'],info['signatures'],info['entries'])==(118,119,248)
    assert (info['sprite_group'],info['bob_group'])==(193,239)
    return actual

def protected_identity():
    names={'asc':('tests/current/SPRITE_PUBLIC.asc',ACTIVE_ASC),
           'abk':('tests/current/AGSP_HOTSPOT_TEST.ABK',ACTIVE_ABK),
           'active_lib':('dist/AMOSPro_AGA.Lib',ACTIVE_LIB),
           'last_good':('dist/AMOSPro_AGA_LAST_GOOD.Lib',LAST_GOOD)}
    result={key:identity((ROOT/path).read_bytes()) for key,(path,_) in names.items()}
    if result['active_lib']['sha256']==CANDIDATE[1]:
        from verify_m19_s2k_delivery import verify_library,verify_asc,S2K_ASC_SHA
        verify_library((ROOT/names['active_lib'][0]).read_bytes(),(ROOT/names['last_good'][0]).read_bytes())
        verify_asc((ROOT/names['asc'][0]).read_bytes())
        names['active_lib']=(names['active_lib'][0],CANDIDATE[1])
        names['asc']=(names['asc'][0],S2K_ASC_SHA)
    from verify_m19_sprite_channels_delivery import S3A1_SHA, S3A1_ASC_SHA
    if result['active_lib']['sha256']==S3A1_SHA:
        from verify_m19_sprite_channels_delivery import verify_library,verify_asc
        verify_library((ROOT/names['active_lib'][0]).read_bytes(),(ROOT/names['last_good'][0]).read_bytes())
        verify_asc((ROOT/names['asc'][0]).read_bytes())
        names['active_lib']=(names['active_lib'][0],S3A1_SHA)
        names['asc']=(names['asc'][0],S3A1_ASC_SHA)
    from verify_m19_sprite_pointer_delivery import S3A2_ACTIVE_SHAS,S3A2_ASC_SHA,S3A2_ABK_SHA
    if result['active_lib']['sha256'] in S3A2_ACTIVE_SHAS:
        from verify_m19_sprite_pointer_delivery import verify_library,verify_asc
        verify_library((ROOT/names['active_lib'][0]).read_bytes(),(ROOT/names['last_good'][0]).read_bytes())
        verify_asc((ROOT/names['asc'][0]).read_bytes(),(ROOT/names['abk'][0]).read_bytes())
        names['active_lib']=(names['active_lib'][0],result['active_lib']['sha256'])
        names['asc']=(names['asc'][0],S3A2_ASC_SHA)
        names['abk']=(names['abk'][0],S3A2_ABK_SHA)
    assert all(result[key]['sha256']==digest for key,(_,digest) in names.items())
    return result

def receipt(path,suite,image,info,before):
    actual=candidate_identity(image,info)
    assert protected_identity()==before
    if path is not None:
        p=path.resolve()
        assert not p.is_relative_to(ROOT)
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('x',encoding='ascii') as out:
            json.dump(dict(suite=suite,**actual,protected=before),out,sort_keys=True)
