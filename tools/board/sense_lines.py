#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lay the sense lines from each current amplifier to its shunt.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/sense_lines.py BOARD.kicad_pcb SCHEMATIC.json

The amplifier stands beside its shunt with its two inputs (pins 4 and 5) facing the gap between the shunt's
lands. Each input gets a track 0.2 mm wide that runs into the gap and meets its land in the middle of the
land's inner edge, where the maker of the shunt draws the sense connections. The load current enters the lands
elsewhere, so the amplifier reads the drop of the resistor and not of the solder and copper beside it. The
tracks are locked, so that routing the rest leaves them.

SCHEMATIC.json is what `pcbcraft schematic FILE --json` prints; it gives the parts of each port in order.
"""
import json
import os
import sys

import pcbnew

WIDTH = 0.2
INTO = 0.2                   # how far inside the land's inner edge the track ends
RAIL = ('U4', 'RS1')         # the amplifier and shunt of the 5 V rail


def main(path, sch_json):
    b = pcbnew.LoadBoard(path)
    mm = pcbnew.ToMM
    couples = [RAIL]
    for sh in json.load(open(sch_json))['sheets']:
        names = sh.get('names') or []
        if names and names[-1].startswith('port'):
            refs = [y['ref'] for y in sh['symbols'] if not y.get('power') and not y['ref'].startswith('#')]
            couples.append((refs[6], refs[5]))

    def pad(ref, number):
        p = b.FindFootprintByReference(ref).FindPadByNumber(str(number))
        box = p.GetBoundingBox()
        return (mm(p.GetPosition().x), mm(p.GetPosition().y), mm(box.GetWidth()), mm(box.GetHeight()), p.GetNetname())

    plan = []
    for amp, shunt in couples:
        lands = [pad(shunt, 1), pad(shunt, 2)]
        along_y = abs(lands[0][1] - lands[1][1]) > abs(lands[0][0] - lands[1][0])
        for pin in (4, 5):
            px, py, _, _, net = pad(amp, pin)
            land = [l for l in lands if l[4] == net]
            assert len(land) == 1, (amp, pin, net)
            lx, ly, lw, lh, _ = land[0]
            other = [l for l in lands if l[4] != net][0]
            if along_y:                                   # lands above and below: in along x, then up or down
                s = 1 if other[1] > ly else -1
                edge = ly + s * lh / 2
                assert min(ly, other[1]) < py < max(ly, other[1]), (amp, pin)
                pts = [(px, py), (lx, py), (lx, edge - s * INTO)]
            else:                                         # lands left and right: in along y, then sideways
                s = 1 if other[0] > lx else -1
                edge = lx + s * lw / 2
                assert min(lx, other[0]) < px < max(lx, other[0]), (amp, pin)
                pts = [(px, py), (px, ly), (edge - s * INTO, ly)]
            plan.append((net, pts, amp, pin, shunt))

    nets = {p[0] for p in plan}
    old = [t for t in b.GetTracks() if t.GetNetname() in nets and t.IsLocked()]
    if old:                                               # taken up in a run of its own: see place_anchors.py
        for t in old: b.Remove(t)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv)

    for net, pts, amp, pin, shunt in plan:
        code = b.FindNet(net)
        for a, c in zip(pts, pts[1:]):
            if abs(a[0] - c[0]) + abs(a[1] - c[1]) < 1e-4: continue
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]), pcbnew.FromMM(a[1])))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]), pcbnew.FromMM(c[1])))
            t.SetWidth(pcbnew.FromMM(WIDTH)); t.SetLayer(pcbnew.F_Cu); t.SetNet(code); t.SetLocked(True)
            b.Add(t)
        print(f'{amp}.{pin} -> {shunt}  {net}')
    pcbnew.SaveBoard(path, b)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
