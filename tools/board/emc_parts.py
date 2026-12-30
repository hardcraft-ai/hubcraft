#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Place the parts that came after the EMC review, and lay the copper that is theirs alone.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/emc_parts.py BOARD.kicad_pcb

- The input filter: a ferrite bead between the power socket and the 5 V converter, and an electrolytic capacitor at the
  converter whose own resistance damps the bead with the ceramic capacitors.
- The upstream USB pair from its protection array to the hub chip, over two 0 ohm links that a common-mode choke can take
  the place of: the pair opens from 0.42 to 0.8 mm for the length of the choke.
- Protection diodes: at the power socket's CC and data contacts, straight behind the contact rows; at the debug
  connector, whose two lines step round the diode's ground pad; at the console and the seven port headers.
- The bootstrap resistor between the converter and its bootstrap capacitor, and the places of a snubber.
- Capacitors at the three reset pins, and from 5 V to ground beside the three large chips.

Locked, but for what the router is to finish. Run it with KiCad's Python after socket_copper.py; a run of its own takes up
what an earlier run laid. Coordinates are millimetres from the board's rear left corner, as in place_anchors.py.
"""
import os
import sys

import pcbnew

X0, Y0 = 70.0, 60.0
F, B = 'F.Cu', 'B.Cu'
PLACE = {   # part: x, y, turn
    'FB3': (34.0, 8.55, 180), 'C201': (37.1, 22.5, 90),
    'R201': (31.0, 25.4, 0), 'C5': (32.75, 26.175, 270), 'R202': (26.1, 29.2, 90), 'C202': (24.6, 27.6, 90),
    'D201': (40.5, 8.2, 270), 'D202': (42.0, 8.2, 270), 'D206': (43.2, 8.2, 270), 'R5': (40.5, 10.0, 270), 'R6': (42.5, 10.0, 270),
    'FL1': (112.25, 15.2, 270), 'R203': (112.65, 15.2, 270), 'R204': (111.85, 15.2, 270), 'D203': (107.0, 9.6, 180),
    'D204': (74.6, 6.05, 270), 'D205': (17.6, 12.1, 0),
    'C203': (114.0, 33.0, 90), 'C204': (136.0, 32.0, 0), 'C208': (64.5, 16.25, 0),
    'C205': (119.3, 22.5, 90), 'C206': (143.0, 23.75, 90), 'C207': (67.65, 20.0, 90),
}
PLACE.update({f'D{211 + i}': (26.7 + 20 * i, 51.5, 90) for i in range(7)})
VIN, VBUS = '/supply/VIN', '/supply/VBUS_PD'
UP = '/hub/UP_ESD_', '/hub/USB_UP_'
COPPER = [  # net, layer, width, corners
    (VBUS, F, 1.2, [(39.08, 8.2), (37.2, 8.2), (36.85, 8.55), (35.4, 8.55)]),
    (VBUS, B, 1.2, [(37.2, 8.2), (38.88, 8.2)]),
    (VIN, F, 1.2, [(32.6, 8.55), (31.0, 8.55)]), (VIN, F, 1.0, [(31.0, 8.1), (31.0, 9.0)]),
    (VIN, B, 1.2, [(31.0, 8.1), (31.0, 9.0), (29.8, 10.2), (29.8, 22.6), (31.1, 22.6)]),
    (VIN, B, 1.2, [(29.8, 15.6), (28.2, 14.0)]), (VIN, B, 1.2, [(29.8, 20.7), (22.6, 20.7)]),
    (VIN, F, 1.2, [(22.6, 20.7), (22.29, 21.01)]), (VIN, F, 0.54, [(22.29, 21.01), (22.29, 21.6)]),
    (VIN, F, 1.2, [(29.8, 22.6), (29.8, 23.8), (29.93, 23.93), (38.95, 23.93), (40.14, 25.12)]),
    (VIN, F, 1.2, [(31.1, 22.6), (31.1, 23.93)]), (VIN, F, 1.2, [(29.8, 23.3), (29.2, 23.3)]), (VIN, F, 0.4, [(29.2, 23.3), (28.94, 23.35)]),
    (VIN, F, 0.99, [(40.14, 25.12), (40.73, 25.71)]), (VIN, F, 0.89, [(40.73, 25.71), (41.32, 26.3)]), (VIN, F, 0.99, [(41.32, 26.3), (42.51, 27.49)]), (VIN, F, 0.54, [(42.51, 27.49), (42.51, 28.01)]),
    (VIN, F, 1.2, [(37.1, 23.93), (37.1, 24.6)]),
    ('/supply/BOOT', F, 0.2, [(28.87, 25.4), (30.49, 25.4)]), ('Net-(C5-Pad1)', F, 0.2, [(31.51, 25.4), (32.75, 25.4)]),
    ('/supply/BUCK_SW', F, 0.9, [(30.9, 27.3), (32.4, 27.3), (32.75, 26.95)]),
    (UP[0] + 'DP', F, 0.268, [(111.05, 12.74), (111.05, 13.5), (111.85, 14.3), (111.85, 14.69)]),
    (UP[0] + 'DM', F, 0.268, [(112.95, 12.74), (112.95, 13.9), (112.65, 14.2), (112.65, 14.69)]),
    (UP[1] + 'DP', F, 0.268, [(111.85, 15.71), (111.85, 16.3), (111.75, 16.4), (111.75, 17.63)]),
    (UP[1] + 'DM', F, 0.268, [(112.65, 15.71), (112.65, 16.4), (112.25, 16.8), (112.25, 17.63)]),
    ('/supply/PD_DM', F, 0.2, [(41.59, 4.41), (41.59, 5.05), (41.05, 5.3), (41.05, 6.3), (41.59, 6.85), (41.59, 7.6), (41.775, 7.85)]),
    ('/supply/PD_DM', F, 0.2, [(42.38, 2.89), (42.38, 2.14)]),
    ('/supply/PD_DM', 'In3.Cu', 0.2, [(42.38, 2.14), (42.9, 2.66), (42.9, 6.3), (42.6, 6.6)]),
    ('/supply/PD_DP', F, 0.2, [(41.59, 2.89), (41.59, 3.24), (42.38, 4.06), (42.38, 5.15)]),
    ('/supply/PD_DP', B, 0.2, [(42.38, 5.15), (42.38, 7.02), (42.3, 7.1)]), ('/supply/PD_DP', F, 0.2, [(42.3, 7.1), (42.225, 7.85)]),
    ('/supply/PD_CC2', F, 0.2, [(43.17, 4.41), (43.17, 4.95), (42.95, 5.25), (42.95, 6.6), (43.2, 6.9), (43.2, 7.85)]),
    ('/supply/PD_CC1', F, 0.2, [(40.8, 2.89), (40.8, 1.4)]), ('/supply/PD_CC1', 'In2.Cu', 0.2, [(40.8, 1.4), (40.8, 7.0), (40.9, 7.1)]),
    ('/supply/PD_CC1', F, 0.2, [(40.9, 7.1), (40.7, 7.3), (40.5, 7.85)]),
    ('GND', F, 0.4, [(40.5, 8.55), (42.0, 8.55), (43.2, 8.55)]), ('GND', F, 0.4, [(41.5, 8.55), (41.5, 9.35)]),
    ('/mcu/SWDIO', F, 0.2, [(14.035, 11.46), (15.83, 11.46), (16.07, 11.7), (17.25, 11.7), (17.55, 11.4), (19.3, 11.4), (19.6, 11.7), (20.0, 11.7)]),
    ('/mcu/SWCLK', F, 0.2, [(14.035, 12.73), (15.83, 12.73), (16.06, 12.5), (17.25, 12.5), (17.55, 12.8), (19.3, 12.8), (19.6, 12.5), (20.0, 12.5)]),
    ('GND', F, 0.3, [(17.95, 12.1), (18.95, 12.1)]),
]
VIAS = [(VIN, 31.0, 8.1, 0.8, 0.4), (VIN, 31.0, 9.0, 0.8, 0.4), (VIN, 29.8, 22.6, 0.8, 0.4), (VIN, 31.1, 22.6, 0.8, 0.4),
        (VIN, 22.6, 20.7, 0.8, 0.4), (VBUS, 37.2, 8.2, 0.8, 0.4),
        ('/supply/PD_DM', 42.38, 2.14, 0.5, 0.3), ('/supply/PD_DP', 42.38, 5.15, 0.5, 0.3), ('/supply/PD_DP', 42.3, 7.1, 0.5, 0.3), ('/supply/PD_CC1', 40.8, 1.4, 0.5, 0.3), ('/supply/PD_CC1', 40.9, 7.1, 0.5, 0.3),
        ('GND', 41.5, 9.35, 0.6, 0.3), ('GND', 18.95, 12.1, 0.5, 0.3)]
WHOLE = {VIN, '/supply/BOOT', 'Net-(C5-Pad1)', '/hub/UP_ESD_DP', '/hub/UP_ESD_DM', '/hub/USB_UP_DP', '/hub/USB_UP_DM',
         '/supply/PD_CC1', '/supply/PD_CC2', '/supply/PD_DP', '/supply/PD_DM'}      # nothing older of these stays


def main(path):
    b = pcbnew.LoadBoard(path)
    MM, mm = pcbnew.FromMM, pcbnew.ToMM
    at = lambda x, y: pcbnew.VECTOR2I(MM(X0 + x), MM(Y0 + y))
    rel = lambda p: (mm(p.x) - X0, mm(p.y) - Y0)
    own = [t for g in b.Groups() if g.GetName() == 'emc parts' for t in g.GetItems()]
    ids = {t.m_Uuid.AsString() for t in own}

    def goes(t):
        n = t.GetNetname()
        if t.m_Uuid.AsString() in ids or n in WHOLE: return True
        ends = [rel(t.GetStart()), rel(t.GetEnd())]
        if n == VBUS: return min(e[0] for e in ends) < 37.3 or (min(e[0] for e in ends) < 43 and min(e[1] for e in ends) > 20)
        if n in ('/mcu/SWDIO', '/mcu/SWCLK'): return t.GetLayerName() == F and min(e[0] for e in ends) < 20 and max(e[0] for e in ends) > 14.1
        if n == '/supply/BUCK_SW': return abs(ends[0][0] - 30.85) < 0.02 and abs(ends[0][1] - 26.95) < 0.02
        return False
    old = [t for t in b.GetTracks() if goes(t)]
    if old and '--laid' not in sys.argv:
        keep = [(t.GetNetname(), mm(t.GetStart().x) - X0, mm(t.GetEnd().x) - X0, mm(t.GetStart().y) - Y0) for t in old
                if t.GetNetname().startswith('/mcu/SW') and t.m_Uuid.AsString() not in ids]
        for g in [g for g in b.Groups() if g.GetName() == 'emc parts']: b.Remove(g)
        for t in old: b.Remove(t)
        for n, xa, xb, y in keep:                     # the rest of a debug line beyond the diode
            far = max(xa, xb)
            if far > 20:
                t = pcbnew.PCB_TRACK(b); t.SetStart(at(20.0, y)); t.SetEnd(at(far, y)); t.SetWidth(MM(0.2)); t.SetLayer(pcbnew.F_Cu)
                t.SetNet(b.FindNet(n)); b.Add(t)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv + ['--laid'])
    for ref, (x, y, turn) in PLACE.items():
        f = b.FindFootprintByReference(ref)
        f.SetPosition(at(x, y)); f.SetOrientationDegrees(turn); f.SetLocked(True)
    laid = []
    for net, layer, width, pts in COPPER:
        assert b.FindNet(net), net
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(at(*a)); t.SetEnd(at(*c)); t.SetWidth(MM(width)); t.SetLayer(b.GetLayerID(layer)); t.SetNet(b.FindNet(net)); t.SetLocked(True)
            b.Add(t); laid.append(t)
    for net, x, y, dia, drill in VIAS:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(at(x, y)); v.SetWidth(pcbnew.F_Cu, MM(dia)); v.SetDrill(MM(drill)); v.SetNet(b.FindNet(net)); v.SetLocked(True)
        b.Add(v); laid.append(v)
    g = pcbnew.PCB_GROUP(b); g.SetName('emc parts'); b.Add(g)
    for t in laid: g.AddItem(t)
    pcbnew.SaveBoard(path, b)
    print(f'{len(PLACE)} parts placed, {len(laid)} tracks and vias laid')


if __name__ == '__main__':
    main(sys.argv[1])
