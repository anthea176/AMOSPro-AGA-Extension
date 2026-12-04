#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Authenticated source checkpoint for the *existing* lifetime observer.

Cold: run the existing historical alpha.14 builder with the v14 source
transforms. Reassemble and authenticate the exact qualified I3c.2a image.
Warm: reassemble the same v14 CORE/LIFE from the saved prepared assembly
tree and require the identical full AP20 SHA before assembling any delta.
No executable Python, new native code, or installed Lib is read from the
cache. No binary patching or alternative assembler/linker.
"""
from pathlib import Path
from hashlib import sha256
import json
import shutil
import tempfile
from compiler_relocation import unpack_ap20
from m19_s3a3_lifetime_source import (
    BASE_SHA,CHECK,TAIL,REG,ROOT,revise_core,pack_linked_revision)
import m19_s3a3_slot0_source as v14

V14_SHA='5386a0d04968343b57ef32dfcfe92d9cf989185d6397cc3ed29626f0b7de4ce5'
V14_BLOB='bf28f8abe17445f20738b93290bcc413b6d0936c'
SCHEMA=1


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def manifest(folder):
    files={}
    for p in sorted(folder.rglob('*')):
        assert not p.is_symlink(),p
        if p.is_file() and p.name!='manifest.json':
            files[p.relative_to(folder).as_posix()]=digest(p)
    return files


def copy_source(folder,dest):
    # The historical observer supplies the prepared VASM source tree.
    # Preserve all its assembly inputs, not transient assembler outputs.
    shutil.copytree(folder,dest,ignore=shutil.ignore_patterns(
        '*.o','*.bin','*.Lib','*.lib','*.lst','__pycache__','.git'))
    assert all(not p.is_symlink() for p in dest.rglob('*'))


def verify(image,info):
    assert sha256(image).hexdigest()==V14_SHA
    assert info['sha256']==V14_SHA and info['git_blob']==V14_BLOB
    assert info['registry_version']==14 and info['record_slots']==8
    assert info['unit142']==65484 and info['lifecycle_bytes']==35868
    assert info['sprite_unit_bytes']==32504
    assert info['commands']==118 and info['signatures']==119 and info['entries']==249
    assert info['installable'] is False
    print('M19_V14_EXACT_CHECKPOINT_PASS',V14_SHA,flush=True)


def with_schema(parent,source_root,callback):
    orig_reg,orig_s3=parent.registry,parent.S3
    with tempfile.TemporaryDirectory(prefix='m19_v14_schema_') as tmp:
        folder=Path(tmp)
        for name in (CHECK,parent.PLAN,parent.GUARD):
            shutil.copyfile(orig_s3/name,folder/name)
        p=folder/CHECK
        p.write_text(v14.check_source(p.read_text(encoding='ascii'),
            (source_root/'src/native/m19_s3'/TAIL).read_text(encoding='ascii')),encoding='ascii')
        parent.S3=folder
        parent.registry=lambda name:v14.transform(name,parent.read(parent.S2/name))
        try:return callback()
        finally:parent.registry,parent.S3=orig_reg,orig_s3


def seed(vasm,alpha10,exact,source_root,cache):
    import build_m19_s3a2_in_memory as parent
    assert not cache.exists()
    cache.mkdir(parents=True)
    original_close,original_sprite=parent.close_source,parent.sprite_source
    seen={}
    def close(vasm,folder,master,original,root):
        raw_core,raw_life=original_close(vasm,folder,master,original,root)
        assert not seen
        copy_source(folder,cache/'close')
        (cache/'core.raw').write_bytes(raw_core)
        (cache/'life.raw').write_bytes(raw_life)
        seen['master']=master.name
        seen['revision']=revise_core(parent,vasm,folder,master,raw_core,raw_life,source_root,v14)
        return raw_core,raw_life
    def sprite(vasm,folder,master,native,meta):
        copy_source(folder,cache/'sprite')
        (cache/'sprite.raw').write_bytes(native)
        # Exact historical sprite_source reads only meta['at']. Do not
        # serialize unrelated binary metadata from ancestor observers.
        assert type(meta['at']) is int and 0 <= meta['at'] <= len(native)
        (cache/'sprite.json').write_text(json.dumps(dict(master=master.name,meta={'at':meta['at']}),sort_keys=True))
        return original_sprite(vasm,folder,master,native,meta)
    parent.close_source,parent.sprite_source=close,sprite
    try:
        image,info=with_schema(parent,source_root,lambda:parent.build_s3a2(vasm,alpha10))
    finally:parent.close_source,parent.sprite_source=original_close,original_sprite
    baseline,meta=pack_linked_revision(parent,image,info,exact,seen['revision'],v14)
    verify(baseline,meta)
    (cache/'parent.ap20').write_bytes(image)
    (cache/'parent.json').write_text(json.dumps(dict(schema=SCHEMA,master=seen['master'],info=info),sort_keys=True))
    (cache/'manifest.json').write_text(json.dumps(manifest(cache),sort_keys=True))
    print('M19_V14_SOURCE_CACHE_CREATED',len(manifest(cache)),flush=True)


def linked(vasm,alpha10,exact_path,source_root,cache,extension):
    import build_m19_s3a2_in_memory as parent
    vasm,source_root,cache=Path(vasm).resolve(),Path(source_root).resolve(),Path(cache).resolve()
    exact=Path(exact_path).read_bytes()
    assert sha256(exact).hexdigest()==BASE_SHA
    assert extension.PARENT_SHA==V14_SHA
    if not cache.exists():
        seed(vasm,alpha10,exact,source_root,cache)
    assert (cache/'manifest.json').is_file()
    assert json.loads((cache/'manifest.json').read_text())==manifest(cache)
    saved=json.loads((cache/'parent.json').read_text())
    assert saved['schema']==SCHEMA
    image=(cache/'parent.ap20').read_bytes()
    info=saved['info']
    folder=cache/'close'
    master=folder/saved['master']
    core=(cache/'core.raw').read_bytes()
    life=(cache/'life.raw').read_bytes()
    assert master.parent==folder and master.is_file()
    def assemble_stage():
        # Authenticate current source, not a cached final candidate. All
        # legacy registry and symbol witnesses run again on warm caches.
        prior=revise_core(parent,vasm,folder,master,core,life,source_root,v14)
        baseline,meta=pack_linked_revision(parent,image,info,exact,prior,v14)
        verify(baseline,meta)
        # Reassemble the actual Sprite source from the saved observer too.
        # The mixed AP20 marker is resolved exactly as in build_s3a2.
        sp=json.loads((cache/'sprite.json').read_text())
        sf=cache/'sprite'
        raw,offsets=parent.sprite_source(vasm,sf,sf/sp['master'],
            (cache/'sprite.raw').read_bytes(),sp['meta'])
        _,parts,_=unpack_ap20(image)
        assert raw.endswith(parent.SLOT) and len(raw)==len(parts[info['sprite_group']])
        assert raw[:-len(parent.SLOT)]==parts[info['sprite_group']][:-len(parent.SLOT)]
        assert all(offsets[k]==info[k] for k in offsets)
        rev=revise_core(parent,vasm,folder,master,core,life,source_root,extension)
        out,new_meta=pack_linked_revision(parent,image,info,exact,rev,extension)
        extension.compare_linked(baseline,meta,out,new_meta)
        return out,new_meta
    return with_schema(parent,source_root,assemble_stage)
