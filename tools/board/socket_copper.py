#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lay the copper at the nine upright USB sockets that is not left to the router.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/socket_copper.py BOARD.kicad_pcb

USB-C (J1, J2: G-Switch GT-USB-7051A) has its contacts in two rows, A and B, 0.52 mm between them at 0.79 mm pitch, a
shell leg at each corner and a peg hole at each end. What follows:

- A tab in the middle of each long side of the shell lies on the board: no copper on the front under it (the keep-out in
  KiCad's footprint). What leaves the rows goes between a tab and a leg, 1.05 mm.
- The supply contacts of the rows stand opposite each other: a 0.3 mm track joins them. They leave in 0.4 to 0.5 mm; at
  the upstream socket the right pair does so to the rear and by the back.
- D+ and D- stand crosswise in the two rows: D+ is joined between the rows, and A7 of the upstream socket goes to D-
  over 4.5 mm of the back. It is the only piece of a USB data line off the front;
  the signal goes that way with the plug one way up.
- The 15 V line and the converter's 5 V pass the upstream socket on the inner layers, round its peg holes and between
  its legs, at 0.9 to 1.0 mm.
- The CC lines of the upstream socket are the router's.

USB-A (J5 to J17: Molex 105057-0001) has a shell leg between the contacts and the protection array: D+ and D- go round
it, one on each side, and meet again at the contacts.

All of it is locked. Run it once, on a board without copper at the sockets, before the router; the sockets have to
stand where place_anchors.py puts them. Coordinates are millimetres from the board's rear left corner.
"""
import sys

import pcbnew

X0, Y0 = 70.0, 60.0
PD, UP = '/supply/VBUS_PD', '/VBUS_UP'
DP, DM = 'Net-(J2-D+-PadA6)', 'Net-(J2-D--PadA7)'
F, B, IN3 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In3_Cu
RAW, G = '/supply/5V_RAW', 'GND'
IN2 = pcbnew.In2_Cu
TRACKS = [
    # the 15 V and the 5 V past J2
    (PD, IN3, 1.2, [(95.0, 1.59), (96.2, 1.59)]),
    (PD, IN3, 1.0, [(96.2, 1.59), (96.79, 1.0), (102.71, 1.0), (106.21, 4.5)]),     # past the mounting hole H14
    (PD, IN3, 1.0, [(106.21, 4.5), (106.56, 4.85), (108.5, 4.85), (109.9, 4.4), (114.7, 4.4), (116.1, 4.85), (118.35, 4.85), (118.7, 4.5)]),
    (PD, IN3, 1.2, [(118.7, 4.5), (120.4, 6.2)]),
    (RAW, IN2, 0.9, [(106.2, 4.74), (106.4, 4.85), (108.5, 4.85), (109.9, 4.4), (114.7, 4.4), (116.1, 4.85), (118.9, 4.85), (119.14, 4.74)]),
    # J1, power
    (PD, B, 1.2, [(38.88, 8.2), (45.2, 8.2), (46.0, 9.0)]),
    (PD, B, 1.2, [(45.2, 8.2), (48.0, 8.2), (48.8, 9.0)]),
    (PD, F, 0.3, [(40.01, 2.89), (40.01, 4.75)]),
    (PD, F, 0.5, [(40.01, 4.75), (40.5, 5.4), (40.55, 5.6), (40.55, 6.25), (40.0, 6.9)]),
    (PD, F, 0.75, [(40.0, 6.95), (39.6, 7.0), (39.08, 7.6), (39.08, 8.2)]),
    (PD, F, 1.2, [(39.08, 8.2), (37.2, 8.2)]),
    (PD, F, 0.3, [(43.96, 2.89), (43.96, 4.75)]),
    (PD, F, 0.45, [(43.96, 4.75), (43.475, 5.4), (43.475, 6.25), (44.0, 6.8)]),
    (PD, F, 0.75, [(44.0, 6.85), (45.0, 8.28)]),
    (PD, F, 1.2, [(45.0, 8.28), (45.28, 8.28), (46.0, 9.0)]),
    # J2, upstream
    (UP, F, 0.3, [(110.31, 2.89), (110.31, 4.75)]),
    (UP, F, 0.4, [(110.31, 4.75), (110.83, 5.4), (110.83, 6.2), (110.1, 6.93)]),
    (UP, F, 0.6, [(110.1, 6.95), (109.6, 7.3), (109.6, 10.6), (110.6, 11.6), (111.7, 11.6), (112.0, 11.9)]),
    (UP, F, 0.6, [(109.6, 7.9), (106.5, 7.9), (105.0, 6.4)]),
    (UP, F, 0.3, [(114.26, 4.41), (114.26, 2.55)]),
    (UP, F, 0.4, [(114.26, 2.55), (113.72, 1.9), (113.72, 1.73)]),
    (UP, B, 0.5, [(113.72, 1.73), (113.72, 6.27), (114.4, 6.95)]),
    (UP, F, 0.6, [(114.4, 6.95), (114.4, 8.1), (115.5, 9.2)]),
    (UP, F, 0.6, [(114.4, 7.9), (117.9, 7.9), (119.5, 6.3), (119.5, 5.8)]),
    (DP, F, 0.18, [(111.89, 2.89), (111.89, 3.4), (111.495, 3.8), (111.495, 5.05), (111.35, 5.2)]),
    (DP, F, 0.18, [(111.89, 3.24), (112.68, 4.06), (112.68, 4.41)]),
    (DP, F, 0.2, [(111.35, 5.2), (111.35, 6.4), (111.3, 6.6), (111.3, 9.2)]),
    (DP, F, 0.268, [(111.3, 9.2), (111.05, 9.45), (111.05, 10.46)]),
    (DM, F, 0.2, [(111.89, 4.41), (111.89, 5.0), (112.07, 5.18), (113.0, 5.18), (113.25, 5.43), (113.25, 6.4), (112.95, 6.7), (112.95, 8.05)]),
    (DM, F, 0.268, [(112.95, 8.05), (112.95, 10.46)]),
    (DM, F, 0.2, [(112.68, 2.89), (112.68, 2.14)]),
    (DM, B, 0.268, [(112.68, 2.14), (112.95, 6.7)]),
]
VIAS = [(DM, 112.68, 2.14, 0.5, 0.3), (DM, 112.95, 6.7, 0.5, 0.3), (G, 112.1, 6.7, 0.5, 0.3), (UP, 113.72, 1.73, 0.6, 0.3), (UP, 114.4, 6.95, 0.6, 0.3),
        (PD, 95.0, 1.59, 0.8, 0.4), (PD, 96.2, 1.59, 0.8, 0.4), (PD, 37.2, 8.2, 0.8, 0.4)]
for c in (42.0, 112.3):             # the ground contacts of both USB-C sockets to each other and to the shell's legs
    for s in (-1, 1):
        x = c + (-2.7 if s < 0 else 2.6)
        TRACKS.append((G, F, 0.3, [(c + s * 2.4, 1.5), (x, 2.5), (x, 4.8), (c + s * 2.4, 5.8)]))
for i in range(7):                  # the ports: round the shell's rear leg
    x, n = 14.5 + 20 * i, f'/port{i + 1}/'
    TRACKS += [(n + 'VBUS_OUT', F, 0.6, [(x, 78.4), (x, 85.01)]),
               (n + 'CONN_DM', F, 0.268, [(x + 2.5, 77.1), (x + 2.5, 77.6), (x + 1.7, 78.4), (x + 1.7, 81.4), (x + 2.5, 82.2), (x + 2.5, 85.01)]),
               (n + 'CONN_DP', F, 0.268, [(x + 4.4, 77.6), (x + 4.4, 78.3), (x + 5.3, 79.2), (x + 5.3, 81.4), (x + 4.5, 82.2), (x + 4.5, 85.01)])]


def main(path):
    b = pcbnew.LoadBoard(path)
    at = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
    for ref, x in (('J1', 42.0), ('J2', 112.3)):
        assert b.FindFootprintByReference(ref).GetPosition() == at(x, 3.65), ref + ' does not stand where this copper is for'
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
    print(n, 'pieces of copper at the sockets')


if __name__ == '__main__':
    main(sys.argv[1])
