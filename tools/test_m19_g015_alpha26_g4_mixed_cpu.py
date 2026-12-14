#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Replay the source-owned mixed Sprite/Bob P11 cycle on exact alpha.26.

G14 authenticates all 260 units and P2e callback/Close offsets. The P11
test executes native capture, mask, mixed collisions, limit, flip,
B8 back-buffer restore, pending Safe rejection, and Close/End. No DMA/B/C.
"""
import test_m19_g015_alpha26_g14_cpu as g14
import test_m19_g4_sprite_bob_active_cpu as mixed


def run(image,info):
    count=mixed.run(image,info)
    assert count==2
    print("G4_ALPHA26_MIXED_NATIVE_PASS",count,
          "true native Sprite/Bob code; two placements; OS mocked",flush=True)


if __name__=="__main__":
    g14.main({"mixed":run})
