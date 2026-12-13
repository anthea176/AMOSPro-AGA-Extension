#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2a HOST policy for global epoch + lazy per-bank Chip restage.

NOT actual AGBO parsing or native integration. A source below represents
a PREVALIDATED AGBO bank. A changed global epoch forces a transactionally
restaged copy before the next Draw, never exposes stale Chip bytes on fail.
Mutations by non-notifying extensions are explicitly OUT OF CONTRACT.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    ptr: int
    generation: int
    head: int
    size: int
    directory: bytes
    pixels: bytes
    images: frozenset[int]

    def stamp(self):
        return self.ptr,self.generation,self.head,self.size


@dataclass
class Stage:
    stamp: tuple[int,int,int,int]
    seen_epoch: int
    directory: bytes
    chip: bytes
    images: frozenset[int]


class Model:
    def __init__(self):
        self.epoch=1
        self.poison=False
        self.sources: dict[int,Source]={}
        self.stages: dict[int,Stage]={}
        self.bobs: dict[int,tuple[int,int]]={}
        self.restages=0
        self.fast=0
        self.alloc_ok=True
        self.last_draw=None

    def notify(self):
        if self.epoch==0xffffffff:
            self.epoch=0
            self.poison=True
        else:
            self.epoch+=1

    def stage(self,bank):
        src=self.sources.get(bank)
        if not src or self.poison or not src.images or not self.alloc_ok:
            return False
        # The real native version MUST prevalidate the whole AGBO and
        # allocate, copy and WaitBlit transactionally before publication.
        self.stages[bank]=Stage(src.stamp(),self.epoch,src.directory,
                                bytes(src.pixels),src.images)
        self.restages+=1
        return True

    def bind(self,slot,bank,image):
        assert 1<=slot<=64 and 5<=bank<=65535 and 1<=image<=4096
        self.bobs[slot]=(bank,image)

    def draw(self,slot):
        self.last_draw=None
        bank,image=self.bobs[slot]
        src=self.sources.get(bank)
        if not src or self.poison:
            return False
        stage=self.stages.get(bank)
        if not stage or stage.seen_epoch!=self.epoch or stage.stamp!=src.stamp():
            if not self.stage(bank):
                return False  # never expose old bytes after a failed restage
            stage=self.stages[bank]
        else:
            self.fast+=1
        if image not in stage.images:
            return False
        self.last_draw=stage.chip
        return True


def source(pixels=b'\x11\x22',ptr=0x40000,gen=7,head=0x51000,
           images=(1,),directory=b'header-and-directory'):
    return Source(ptr,gen,head,len(directory)+len(pixels),directory,
                  pixels,frozenset(images))


def test_same_address_aba():
    m=Model();m.sources[10]=source()
    m.bind(1,10,1)
    assert m.draw(1) and m.last_draw==b'\x11\x22'
    old=m.stages[10].stamp
    m.sources.pop(10);m.notify()
    assert not m.draw(1)
    m.sources[10]=source(b'\x33\x44');m.notify()
    assert m.sources[10].stamp()==old
    assert m.draw(1) and m.last_draw==b'\x33\x44' and m.restages==2


def test_unrelated_bob_and_alloc_failure():
    m=Model()
    m.sources[10]=source(b'\x01')
    m.sources[11]=source(b'\x02',ptr=0x60000)
    m.bind(1,10,1);m.bind(2,11,1)
    assert m.draw(1) and m.draw(2)
    m.sources[11]=source(b'\x03',ptr=0x60000);m.notify()
    assert set(m.bobs)=={1,2}
    assert m.draw(1) and m.last_draw==b'\x01'
    m.alloc_ok=False
    assert not m.draw(2) and m.last_draw is None
    assert m.stages[11].chip==b'\x02'
    m.alloc_ok=True
    assert m.draw(2) and m.last_draw==b'\x03' and m.restages==4
    assert m.draw(2) and m.restages==4


def test_frame_fast_path_and_unnotified_shrink():
    m=Model();m.sources[10]=source();m.bind(1,10,1)
    assert m.draw(1)
    for _ in range(500):assert m.draw(1)
    assert m.restages==1 and m.fast==500
    # BANK SHRINK does not notify but changes the stored size.
    m.sources[10]=source(b'\x19')
    assert m.draw(1) and m.last_draw==b'\x19' and m.restages==2


def test_pload_and_removed_image():
    m=Model()
    m.sources[10]=source(b'\x05',images=(1,2))
    m.bind(1,10,1);m.bind(2,10,2)
    assert m.draw(1)
    m.notify()  # AMOS PLOAD announces Bnk.Change BEFORE the data copy
    m.sources[10]=source(b'\x06')
    assert m.draw(1) and m.last_draw==b'\x06'
    assert not m.draw(2) and m.last_draw is None
    assert 2 in m.bobs


def test_wrap_and_outside_contract():
    m=Model();m.sources[10]=source();m.bind(1,10,1)
    assert m.draw(1)
    m.epoch=0xffffffff;m.notify()
    assert m.poison and m.epoch==0 and not m.draw(1)
    m=Model();m.sources[10]=source();m.bind(1,10,1)
    assert m.draw(1)
    m.sources[10]=source(b'\x44\x55')  # SAME stamp, no Bnk.Change
    assert m.draw(1) and m.last_draw==b'\x11\x22'  # known limitation
    m.notify()  # external invalidation would be needed
    assert m.draw(1) and m.last_draw==b'\x44\x55'


def main():
    tests=[test_same_address_aba,test_unrelated_bob_and_alloc_failure,
           test_frame_fast_path_and_unnotified_shrink,
           test_pload_and_removed_image,test_wrap_and_outside_contract]
    for case in tests:
        case()
        print('G5_P2A_HOST_POLICY_PASS',case.__name__)
    print('G5_P2A_HOST_POLICY_TOTAL',len(tests),
          'HOST tests only; no native P0f/P0c/P0j integration')


if __name__=='__main__':
    main()
