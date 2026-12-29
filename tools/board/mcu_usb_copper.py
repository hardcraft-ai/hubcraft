#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lay the controller's own USB lines (full speed, 12 Mbit/s) as a pair from the four-port hub to the controller.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/mcu_usb_copper.py BOARD.kicad_pcb

D+ and D- leave the two chips in opposite order, and the hub's port swap cannot turn them, as the controller's ROM
bootloader has to work with no firmware. The two vias at the hub therefore stand one behind the other in the pair's
heading, and D+ passes D-'s via to its own. The pair runs on the front from the controller, then on the back below the
seven-port hub's crystal and the pairs. Locked. Run it before the router. Millimetres from the board's rear left corner.
"""
import os
import sys

import pcbnew

X0, Y0 = 70.0, 60.0
WIDTH, HALF = 0.268, 0.212
DP, DM = '/MCU_USB_DP', '/MCU_USB_DM'
Y, XV = 14.05, 100.2                  # the pair's height across the board; where it goes to the back
KP, KM = 110.75, 110.15               # x - y of the two 45 degree lines down to the hub
VP, VM = (131.58, 21.62), (131.02, 21.06)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
TRACKS = [
    (DP, F, [(84.68, 14.0), (85.7, 14.0), (85.86, Y - HALF), (XV - 0.2, Y - HALF), (XV, Y - 0.4)]),
    (DM, F, [(84.68, 14.5), (85.95, 14.5), (86.19, Y + HALF), (XV - 0.2, Y + HALF), (XV, Y + 0.4)]),
    (DP, B, [(XV, Y - 0.4), (XV + 0.2, Y - HALF), (KP + Y - HALF, Y - HALF), (KP + 21.1, 21.1), VP]),
    (DM, B, [(XV, Y + 0.4), (XV + 0.2, Y + HALF), (KM + Y + HALF, Y + HALF), (KM + 20.8, 20.8), VM]),
    (DP, F, [VP, (131.65, 21.5), (133.22, 21.5)]),
    (DM, F, [VM, (133.22, 21.0)]),
]
VIAS = [(DP, XV, Y - 0.4), (DM, XV, Y + 0.4), (DP, *VP), (DM, *VM)]


def main(path):
    b = pcbnew.LoadBoard(path)
    MM = pcbnew.FromMM
    at = lambda x, y: pcbnew.VECTOR2I(MM(X0 + x), MM(Y0 + y))
    old = [t for t in b.GetTracks() if t.GetNetname() in (DP, DM)]
    if old:                                           # taken up in a run of its own: see place_anchors.py
        for t in old: b.Remove(t)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    for net, layer, pts in TRACKS:
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(at(*a)); t.SetEnd(at(*c)); t.SetWidth(MM(WIDTH)); t.SetLayer(layer)
            t.SetNet(b.FindNet(net)); t.SetLocked(True); b.Add(t)
    for net, x, y in VIAS:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(at(x, y)); v.SetWidth(F, MM(0.5)); v.SetDrill(MM(0.3)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
    pcbnew.SaveBoard(path, b)
    print('controller USB laid as a pair')


if __name__ == '__main__':
    main(sys.argv[1])
