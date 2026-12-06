#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P14: source-linked PRIVATE v15 AP20 candidate in memory, NOT installable.

Reconstruct the exact historic v14 via its authoritative checkpoint, then
reassemble the actual S3a.2/S3a.3 source observer under the v15 ROOT, REG,
CHECK and LIFE transforms. Reuse its authentic AP20 linker, CPU target,
marker relocation, token and PC16 audits. Never patch a binary and never
write a Lib to dist. P4/P5/P7/P8 are NOT linked into public dispatch.
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from hashlib import sha256
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import parse,inspect,token_role_issues
from m19_s3a3_lifetime_source import (
    BASE_SHA,CHECK,TAIL,REG,ROOT,revise_core,pack_linked_revision)
import m19_s3a3_v14_checkpoint as checkpoint
import m19_s3a3_slot0_source as v14
import m19_s3a3_v15_root_source as v15
import m19_s3a3_v15_stage_source as stage

ROOT_SOURCE_BLOB="7904e4f8c18a4ea91a96aea536e6b7d26004833e"
V14_EMITTER_BLOB="a040f319a9f9dec0fb6b4366515f1c312eb427de"
V15_EMITTER_BLOB="2c18b219043e5bc67ef9bd7cb3fff6d74fe3d18d"

class V15Source:
    """Adapt only authored schema sources to the original linker contract."""
    PARENT_SHA=checkpoint.V14_SHA
    STAGE="M19_P14_V15_IN_MEMORY"
    TITLE=v14.TITLE   # no new API title/token contract
    CORE_LABELS=v14.CORE_LABELS
    LIFE_LABELS=v14.LIFE_LABELS
    prepare=staticmethod(v14.prepare)
    normalize=staticmethod(v14.normalize)
    def life_source(self,source):
        # The real LIFE code contains backend, tail, slot0 guard and plan.
        # P13 reconstructs the exact v14 LIFE first.
        assert Path(source).resolve()==stage.NATIVE.resolve()
        old,new=stage.generate()
        stage.validate(old,new)
        return new["LIFE"]
    def relocate(self,core,child,labels,life_index,dispatcher_size):
        core,info=v14.relocate(core,child,labels,life_index,dispatcher_size)
        assert info["registry_version"]==14 and info["registry_bytes"]==2132
        info.update(registry_version=15,registry_bytes=2136,
                    root_bytes=2080,owner_slot_offset=2076,
                    p5_owner_pointer_reserved_only=True,
                    public_p5_integrated=False)
        return core,info

EXT=V15Source()

def _with_v15_schema(parent,source_root,callback):
    orig_reg,orig_s3=parent.registry,parent.S3
    with tempfile.TemporaryDirectory(prefix="m19_p14_v15_schema_") as tmp:
        folder=Path(tmp)
        for name in (CHECK,parent.PLAN,parent.GUARD):
            shutil.copyfile(orig_s3/name,folder/name)
        native=(source_root/"src/native/m19_s3"/TAIL).read_text(encoding="ascii")
        p=folder/CHECK
        p.write_text(v15.check_source(p.read_text(encoding="ascii"),native),
                     encoding="ascii")
        parent.S3=folder
        parent.registry=lambda name:v15.transform(name,parent.read(parent.S2/name))
        try:
            return callback()
        finally:
            parent.registry,parent.S3=orig_reg,orig_s3

def _baseline(vasm,alpha10,exact,source_root,cache,parent):
    if not cache.exists():
        checkpoint.seed(vasm,alpha10,exact,source_root,cache)
    assert (cache/"manifest.json").is_file()
    assert json.loads((cache/"manifest.json").read_text())==checkpoint.manifest(cache)
    saved=json.loads((cache/"parent.json").read_text())
    assert saved["schema"]==checkpoint.SCHEMA
    image=(cache/"parent.ap20").read_bytes()
    info=saved["info"]
    folder=cache/"close"
    master=folder/saved["master"]
    core=(cache/"core.raw").read_bytes()
    life=(cache/"life.raw").read_bytes()
    def link():
        revision=revise_core(parent,vasm,folder,master,core,life,source_root,v14)
        output,meta=pack_linked_revision(parent,image,info,exact,revision,v14)
        checkpoint.verify(output,meta)
        return output,meta
    return checkpoint.with_schema(parent,source_root,link)

def _v15(vasm,alpha10,exact,source_root,parent):
    prior_reg,prior_s3,prior_close=parent.registry,parent.S3,parent.close_source
    seen={}
    def observe(vasm,folder,master,original_core,original_life,root_offset):
        core,life=prior_close(vasm,folder,master,original_core,root_offset)
        assert not seen,"only one source observer is accepted"
        seen["revision"]=revise_core(
            parent,vasm,folder,master,core,life,source_root,EXT)
        return core,life
    def assemble():
        parent.close_source=observe
        try:
            image,info=parent.build_s3a2(vasm,alpha10)
        finally:
            parent.close_source=prior_close
        assert "revision" in seen
        return pack_linked_revision(parent,image,info,exact,seen["revision"],EXT)
    try:
        return _with_v15_schema(parent,source_root,assemble)
    finally:
        parent.registry,parent.S3,parent.close_source=prior_reg,prior_s3,prior_close

def audit(old,old_info,image,meta):
    assert sha256(old).hexdigest()==checkpoint.V14_SHA
    token0,oldparts,title0=unpack_ap20(old)
    token1,newparts,title1=unpack_ap20(image)
    assert token0==token1, "public compiler token contract changed"
    assert title0==title1, "unexpected title mutation"
    assert len(newparts)==len(oldparts)==249
    core,life=142,143
    sprite=old_info["sprite_group"]
    changed={i for i,(a,b) in enumerate(zip(oldparts,newparts)) if a!=b}
    assert changed=={core,life,sprite},("unexpected AP20 unit changes",changed)
    assert meta["registry_version"]==15 and meta["registry_bytes"]==2136
    assert meta["owner_slot_offset"]==2076
    assert meta["record_slots"]==old_info["record_slots"]==8
    assert meta["public_p5_integrated"] is False
    assert meta["p5_owner_pointer_reserved_only"] is True
    assert meta["installable"] is False
    assert all(len(p)<=MAX_UNIT_BYTES for p in newparts)
    links=pc16_displacements(newparts)
    parsed=inspect(parse(image))
    assert not parsed["issues"] and not token_role_issues(parsed["tokens"])
    assert newparts[core] and newparts[life] and newparts[sprite]
    return dict(
        stage="M19_S3A3_P14_V15_PRIVATE_AP20_MEMORY",
        exact_v14_parent_sha256=checkpoint.V14_SHA,
        v15_image_sha256=sha256(image).hexdigest(),
        v15_image_size=len(image),
        changed_ap20_units=sorted(changed),
        sprite_group=sprite,
        core_free_bytes=MAX_UNIT_BYTES-len(newparts[core]),
        life_free_bytes=MAX_UNIT_BYTES-len(newparts[life]),
        max_pc16_displacement=max(map(abs,links.values())),
        token_entries=len(newparts),root_tag="000f0858",
        named_allocation_bytes=2136,root_bytes=2080,owner_slot=2076,
        public_tokens_unchanged=True,public_p5_integrated=False,
        true_ap20_assembler_link_executed=True,emitted_to_dist=False,
        installable=False,gate_A_complete=False,
        hardware_dma_retirement_proven=False,
        safe_to_free_any_stream=False)

def build(vasm,alpha10,exact_path,source_root,cache):
    import build_m19_s3a2_in_memory as parent
    vasm,alpha10,exact_path,source_root,cache=map(
        lambda p:Path(p).resolve(),(vasm,alpha10,exact_path,source_root,cache))
    exact=exact_path.read_bytes()
    assert sha256(exact).hexdigest()==BASE_SHA
    assert checkpoint.V14_SHA=="5386a0d04968343b57ef32dfcfe92d9cf989185d6397cc3ed29626f0b7de4ce5"
    old,old_meta=_baseline(vasm,alpha10,exact,source_root,cache,parent)
    image,meta=_v15(vasm,alpha10,exact,source_root,parent)
    report=audit(old,old_meta,image,meta)
    return report,image,old

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",required=True,type=Path)
    parser.add_argument("--historical-alpha10",required=True,type=Path)
    parser.add_argument("--exact-alpha14",required=True,type=Path)
    parser.add_argument("--source-root",required=True,type=Path)
    parser.add_argument("--cache",required=True,type=Path)
    a=parser.parse_args()
    report,_,_=build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                     a.source_root,a.cache)
    print(json.dumps(report,indent=2,sort_keys=True))
    print("M19_P14_V15_AP20_MEMORY_PASS_NOT_INSTALLED")

if __name__=="__main__":
    main()
