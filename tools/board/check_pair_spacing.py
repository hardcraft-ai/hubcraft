#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check how far the high-speed USB pairs keep from each other: edge to edge, five track widths or more.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/check_pair_spacing.py BOARD.kicad_pcb

Five widths (1.34 mm) is the "5W rule" of TI's layout guides for high-speed interfaces (SPRAAR7, SLLA414). The hub
chips' pins are 0.5 mm apart, so near the chips the pairs cannot keep it: those stretches are allowed within NEAR of
the chip's middle and are listed with their length. Anywhere else a stretch below the rule is a fault (exit code 1).
The controller's own pair is full speed (12 Mbit/s) and not held to the rule.
"""
import math
import re
import sys
from collections import defaultdict

import pcbnew

WIDTH = 0.268
APART = 5 * WIDTH
CHIPS, NEAR = ('U7', 'U8'), 13.0       # mm from the chip's middle; the chips are 9 and 6 mm across
STEP = 0.1
PAIR = re.compile(r'(?:/(P\d)|/hub/(HUB4|USB_UP))_D[PM]$')


def main(path):
    b = pcbnew.LoadBoard(path)
    mm = pcbnew.ToMM
    lines = defaultdict(list)
    for t in b.GetTracks():
        m = PAIR.match(t.GetNetname())
        if m and t.Type() != pcbnew.PCB_VIA_T:
            lines[m[1] or m[2], t.GetLayer()].append((mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()) / 2))
    chips = [(mm(p.x), mm(p.y)) for p in (b.FindFootprintByReference(r).GetPosition() for r in CHIPS)]

    def gap(x, y, s):
        ax, ay, bx, by, half = s
        dx, dy = bx - ax, by - ay
        n = dx * dx + dy * dy
        t = 0 if n == 0 else max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / n))
        return math.hypot(x - ax - t * dx, y - ay - t * dy) - half

    bad = 0
    keys = sorted(lines)
    for i, one in enumerate(keys):
        for two in keys[i + 1:]:
            if one[1] != two[1]: continue
            chip = far = 0.0
            least, clear, reach = 99.0, 99.0, 0.0
            for s in lines[one]:
                length = math.hypot(s[2] - s[0], s[3] - s[1])
                n = max(1, round(length / STEP))
                for k in range(n):
                    q = (k + 0.5) / n
                    x, y = s[0] + q * (s[2] - s[0]), s[1] + q * (s[3] - s[1])
                    g = min(gap(x, y, z) for z in lines[two]) - s[4]
                    least = min(least, g)
                    d = min(math.hypot(x - cx, y - cy) for cx, cy in chips)
                    if d > NEAR: clear = min(clear, g)
                    if g < APART - 0.001:
                        reach = max(reach, d)
                        if d <= NEAR: chip += length / n / 2          # both tracks of the pair are walked
                        else: far += length / n / 2
            if least >= APART: continue
            bad += far > 0
            print(f'{one[0]:7} {two[0]:7} at the chip {least:.2f} mm, below {APART:.2f} for {chip:.1f} mm of the pair, up to {reach:.1f} mm '
                  f'from the chip; elsewhere {clear:.2f} mm' + (f', FAULT: {far:.1f} mm below the rule' if far else ''))
    print('faults:', bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
