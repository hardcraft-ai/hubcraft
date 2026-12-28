#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lay the copper at the two upright USB-C sockets that is not left to the router.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/socket_copper.py BOARD.kicad_pcb

An upright USB-C socket has its contacts in two rows, A and B, with 1.14 mm between them and a shell leg at each
corner of the field. Two things follow:

- The supply contacts of the rows stand opposite each other: a straight 0.6 mm track joins them across the gap.
- D+ and D- stand crosswise in the two rows, so one of the four contacts cannot be reached on the front: B6 of
  the upstream socket goes to D+ over 1.5 mm of the back. It is the only piece of a USB data line off the front.

The 15 V line and the converter's 5 V pass the upstream socket between its legs, on the inner layers; at the power
socket the 15 V runs along the back below the socket. The 15 V goes to the inner layer left of the mounting hole H14,
so that no track lies under its screw head. All of it is locked. Run it once, on a board without copper
at the sockets, before the router; J1 and J2 have to stand where place_anchors.py puts them.
Coordinates are millimetres from the board's rear left corner.
"""
import sys

import pcbnew

X0, Y0 = 70.0, 60.0
PD, UP = '/supply/VBUS_PD', '/VBUS_UP'
DP, DM = 'Net-(J2-D+-PadA6)', 'Net-(J2-D--PadA7)'
F, B, IN3 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In3_Cu
TRACKS = [
    (PD, IN3, 1.2, [(95.0, 1.59), (96.2, 1.59)]),
    (PD, IN3, 1.1, [(96.2, 1.59), (96.74, 1.05), (102.76, 1.05), (106.21, 4.5)]),     # past the mounting hole H14
    (PD, IN3, 1.2, [(106.21, 4.5), (118.7, 4.5), (120.4, 6.2)]),
    (PD, B, 1.2, [(38.88, 8.2), (45.2, 8.2), (46.0, 9.0)]),
    (PD, B, 1.2, [(45.2, 8.2), (48.0, 8.2), (48.8, 9.0)]),
    (PD, F, 0.6, [(39.5, 3.185), (39.5, 5.915), (39.5, 7.68)]),
    (PD, F, 0.75, [(39.5, 7.68), (39.08, 8.2)]),
    (PD, F, 1.2, [(39.08, 8.2), (37.2, 8.2)]),
    (PD, F, 0.6, [(44.5, 3.185), (44.5, 5.915), (44.5, 7.68)]),
    (PD, F, 0.75, [(44.5, 7.68), (45.0, 8.28)]),
    (PD, F, 1.2, [(45.0, 8.28), (45.28, 8.28), (46.0, 9.0)]),
    (UP, F, 0.6, [(109.8, 3.185), (109.8, 5.915), (109.8, 6.9), (109.6, 7.1), (109.6, 10.6), (110.6, 11.6), (111.7, 11.6),
                  (112.0, 11.9)]),
    (UP, F, 0.6, [(109.6, 7.9), (106.5, 7.9), (105.0, 6.4)]),
    (UP, F, 0.6, [(114.8, 3.185), (114.8, 5.915), (114.8, 6.7), (114.4, 7.1), (114.4, 8.1), (115.5, 9.2)]),
    (UP, F, 0.6, [(114.4, 7.9), (117.9, 7.9), (119.5, 6.3), (119.5, 5.8)]),
    (DP, F, 0.2, [(111.8, 3.185), (111.8, 4.1), (111.3, 4.6), (111.3, 9.2)]),
    (DP, F, 0.268, [(111.3, 9.2), (111.05, 9.45), (111.05, 10.46)]),
    (DP, F, 0.2, [(112.8, 5.915), (112.8, 7.065)]),
    (DP, B, 0.268, [(112.8, 7.065), (111.3, 7.0)]),
    (DM, F, 0.2, [(112.8, 3.185), (112.8, 4.2), (111.8, 5.0), (111.8, 5.915), (111.8, 6.9), (112.15, 7.25)]),
    (DM, F, 0.268, [(112.15, 7.25), (112.95, 8.05), (112.95, 10.46)]),
]
VIAS = [(DP, 112.8, 7.065, 0.5, 0.3), (DP, 111.3, 7.0, 0.5, 0.3), (PD, 95.0, 1.59, 0.8, 0.4), (PD, 96.2, 1.59, 0.8, 0.4), (PD, 37.2, 8.2, 0.8, 0.4)]


def main(path):
    b = pcbnew.LoadBoard(path)
    at = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
    for ref, x in (('J1', 42.0), ('J2', 112.3)):
        assert b.FindFootprintByReference(ref).GetPosition() == at(x, 4.55), ref + ' does not stand where this copper is for'
    there = {(t.GetNetname(), t.GetPosition().x, t.GetPosition().y) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T}
    n = 0
    for net, layer, width, pts in TRACKS:
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(at(*a)); t.SetEnd(at(*c)); t.SetWidth(pcbnew.FromMM(width)); t.SetLayer(layer)
            t.SetNet(b.FindNet(net)); t.SetLocked(True); b.Add(t); n += 1
    for net, x, y, dia, drill in VIAS:
        if (net, at(x, y).x, at(x, y).y) in there: continue
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(at(x, y)); v.SetWidth(F, pcbnew.FromMM(dia)); v.SetDrill(pcbnew.FromMM(drill))
        v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v); n += 1
    pcbnew.SaveBoard(path, b)
    print(n, 'pieces of copper at the two USB-C sockets')


if __name__ == '__main__':
    main(sys.argv[1])
