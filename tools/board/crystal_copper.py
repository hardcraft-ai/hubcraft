#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Place the seven-port hub's crystal with its parts, and lay its two nets on the front without a via.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/crystal_copper.py BOARD.kicad_pcb

The chip's pins stand in the order PLL supply, crystal in, crystal out, upstream pair. The PLL supply's capacitor C39
stands right at its pin; the crystal's input goes round it to the near pad of the crystal, the output goes round
the input to the far pad, and the 1 megohm resistor R32 stands between the two where they run beside each other.
The two analog supply capacitors C34 and C35 stand in the strip between the pair to the four-port hub and port 6.
The tracks are locked. Coordinates are millimetres from the board's rear left corner.
"""
import os
import sys

import pcbnew

X0, Y0 = 70.0, 60.0
IN, OUT, PLL = '/hub/X7_IN', '/hub/X7_OUT', '/hub/VDD18PLL_7'
# part: where its middle (between its pads) goes, and where pad 1 stands from there
PARTS = {'Y1': ((107.15, 14.43), None), 'C27': ((107.05, 17.05), (1, 0)), 'C28': ((106.2, 11.25), (0, 1)), 'C39': ((109.78, 15.6), (0, 1)),
         'R32': ((109.5, 13.4), (0, 1)), 'C34': ((116.2, 15.17), (-1, 0)), 'C35': ((118.5, 15.17), (1, 0))}
TRACKS = [
    (IN, [(110.75, 17.63), (110.75, 16.9), (110.65, 16.8), (110.65, 14.6), (110.35, 14.3), (109.5, 14.3), (108.9, 14.3), (108.4, 14.8), (108.0, 15.2)]),
    (IN, [(109.5, 14.3), (109.5, 13.91)]),
    (IN, [(108.0, 15.53), (107.53, 16.0), (107.53, 17.05)]),
    (OUT, [(111.25, 17.63), (111.25, 14.6), (110.4, 13.75), (110.4, 13.2), (110.1, 12.9), (109.5, 12.89), (108.96, 12.35), (106.9, 12.35), (106.3, 12.95), (106.3, 13.33)]),
    (OUT, [(106.2, 11.73), (106.2, 13.0)]),
    (PLL, [(110.25, 17.63), (110.25, 16.72), (109.9, 16.37), (109.78, 16.08)]),
    ('GND', [(116.68, 15.17), (118.02, 15.17)]),
    ('GND', [(102.9, 15.5), (102.9, 15.0), (103.08, 14.82), (103.25, 14.82)]),           # C36's way to the plane, clear of the controller's pair
    ('GND', [(130.0, 18.5), (129.3, 18.5), (128.5, 19.3)]),           # and C24's
]
VIAS = [('GND', 117.35, 15.17), ('GND', 103.25, 14.82), ('GND', 128.5, 19.3)]


def main(path):
    b = pcbnew.LoadBoard(path)
    mm, MM = pcbnew.ToMM, pcbnew.FromMM
    at = lambda x, y: pcbnew.VECTOR2I(MM(X0 + x), MM(Y0 + y))
    old = [t for t in b.GetTracks() if t.GetNetname() in (IN, OUT) or (t.GetNetname() == PLL and t.IsLocked())]
    if old:                                           # taken up in a run of its own: see place_anchors.py
        for t in old: b.Remove(t)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    for ref, ((x, y), side) in PARTS.items():
        fp = b.FindFootprintByReference(ref)
        fp.SetLocked(False)
        if side is not None:
            for turn in (0, 90, 180, 270):
                fp.SetOrientationDegrees(turn)
                one, two = (fp.FindPadByNumber(n).GetPosition() for n in '12')
                d = (one.x - two.x, one.y - two.y)
                if d[0] * side[0] + d[1] * side[1] > 0.9 * max(abs(d[0]), abs(d[1])): break
            else: raise SystemExit(ref + ': no turn fits')
            mid = pcbnew.VECTOR2I((one.x + two.x) // 2, (one.y + two.y) // 2)
        else:
            mid = fp.GetPosition()
        fp.Move(at(x, y) - mid)
        fp.SetLocked(True)
    for net, pts in TRACKS:
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(at(*a)); t.SetEnd(at(*c)); t.SetWidth(MM(0.3 if net == 'GND' else 0.2)); t.SetLayer(pcbnew.F_Cu)
            t.SetNet(b.FindNet(net)); t.SetLocked(True); b.Add(t)
    for net, x, y in VIAS:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(at(x, y)); v.SetWidth(pcbnew.F_Cu, MM(0.5)); v.SetDrill(MM(0.3)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
    pcbnew.SaveBoard(path, b)
    print(len(PARTS), 'parts placed, the crystal of the seven-port hub on the front')


if __name__ == '__main__':
    main(sys.argv[1])
