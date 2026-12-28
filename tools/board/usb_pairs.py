#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lay the USB pairs of the board along centre lines given here, as two tracks side by side.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/usb_pairs.py BOARD.kicad_pcb

Each pair is a centre line: from the middle of its two pins at the hub chip, round a few corners, to the
protection array of its socket (or to the other hub chip). The two tracks run 0.212 mm either side of it
(0.268 mm wide, 0.15 mm apart: 90 ohm on the front over the ground plane of the 1.6 mm six-layer build-up).
Corners of 90 degrees are cut by two of 45.

Pair to pair there are at least five track widths of free board, 1.34 mm: the "5W rule" of TI's layout guides for
high-speed interfaces (SPRAAR7, SLLA414). Centre line to centre line that is 2.05 mm. Only at the hub chips, whose
pins are 0.5 mm apart, do the pairs start closer; there each one turns away at 45 degrees as soon as the next has. The tracks are locked, so that routing the rest leaves them.

The script works out which net runs on which side from where the pins stand, and stops if a pair would have
to cross to reach its pins at the far end. Run it again after moving anything it starts or ends at: it takes
its own tracks up first.

Coordinates are millimetres from the board's rear left corner, as in place_anchors.py.
"""
import math
import os
import sys

import pcbnew

X0, Y0 = 70.0, 60.0
WIDTH, GAP = 0.268, 0.156            # 0.15 asked: a hair more, so that rounding never reads as a clearance fault
HALF = (WIDTH + GAP) / 2
CUT = 0.5                    # how far before a right-angle corner its cut begins
PITCH = 20.0
CX = [18.0 + PITCH * i for i in range(7)]
YA = 72.4                    # the height at which a pair runs in over its protection array
LANE = 5.3                   # a pair runs down its port's column this far right of the socket's middle

# Ports 1 to 5: the column each takes down from the hub chip's left side, and its height along the bus. FAN is the 45
# degree line x + y = FAN on which a pair goes from its pins over to its column: 2.9 mm apart, so 2.05 mm across.
APART = 2.05                 # centre line to centre line
COL = [107.0 - APART * i for i in (4, 3, 2, 1, 0)]
BUS = [42.0 + APART * i for i in range(5)]
PIN_Y = [18.5, 19.5, 21.0, 22.0, 23.5]
FAN = [117.6, 123.2, 126.1, 129.0, None]        # port 1 keeps left of C32; port 5 is beside its column already


def fan(i):
    if FAN[i] is None: return [(COL[i], None)]
    return [(FAN[i] - PIN_Y[i], None), (COL[i], FAN[i] - COL[i])]


def pairs(esd):
    """(name, net of D+, net of D-, part at the start, corners of the centre line, part at the end, kind of end)."""
    out = []
    for n in range(1, 6):
        lane = CX[n - 1] + LANE
        out.append((f'P{n}', f'/P{n}_DP', f'/P{n}_DM', 'U7',
                    fan(n - 1) + [(COL[n - 1], BUS[n - 1]), (lane, BUS[n - 1]), (lane, YA), (CX[n - 1], YA)],
                    esd[n - 1], 'array'))
    out.append(('P6', '/P6_DP', '/P6_DM', 'U7',
                [(None, 16.2), (CX[5] + LANE, 16.2), (CX[5] + LANE, YA), (CX[5], YA)], esd[5], 'array'))
    out.append(('P7', '/P7_DP', '/P7_DM', 'U8',
                [(130.2, None), (130.2, 45.9), (CX[6] + LANE, 45.9), (CX[6] + LANE, YA), (CX[6], YA)], esd[6], 'array'))
    out.append(('HUB4', '/hub/HUB4_DP', '/hub/HUB4_DM', 'U7',
                [(None, 14.15), (130.85, 14.15), (132.2, 12.8), (136.75, 12.8), (136.75, None)], 'U8', 'chip'))
    return out


def unit(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    n = math.hypot(*d)
    return (d[0] / n, d[1] / n)


def right(d):
    """The right-hand side of a heading, y growing downwards."""
    return (-d[1], d[0])


def cut_corners(pts):
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        d1, d2 = unit(pts[i - 1], pts[i]), unit(pts[i], pts[i + 1])
        if abs(d1[0] * d2[0] + d1[1] * d2[1]) < 1e-6:                 # a right angle
            out.append((pts[i][0] - CUT * d1[0], pts[i][1] - CUT * d1[1]))
            out.append((pts[i][0] + CUT * d2[0], pts[i][1] + CUT * d2[1]))
        else:
            out.append(pts[i])
    out.append(pts[-1])
    return out


def offset(pts, s):
    """The line HALF to the right (s = 1) or left (s = -1) of a centre line."""
    lines = []
    for a, b in zip(pts, pts[1:]):
        d = unit(a, b)
        n = right(d)
        lines.append(((a[0] + s * HALF * n[0], a[1] + s * HALF * n[1]), d))
    out = [lines[0][0]]
    for (p, d), (q, e) in zip(lines, lines[1:]):
        den = d[0] * e[1] - d[1] * e[0]
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        out.append((p[0] + t * d[0], p[1] + t * d[1]))
    last, d = pts[-1], lines[-1][1]
    n = right(d)
    out.append((last[0] + s * HALF * n[0], last[1] + s * HALF * n[1]))
    return out


def main(path):
    b = pcbnew.LoadBoard(path)
    mm = pcbnew.ToMM

    def pads_of(ref, net):
        fp = b.FindFootprintByReference(ref)
        return [(mm(p.GetPosition().x) - X0, mm(p.GetPosition().y) - Y0) for p in fp.Pads() if p.GetNetname() == net]

    arrays = []
    for n in range(1, 8):                                            # the part of each port that the hub's pair ends at
        refs = {p.GetParentFootprint().GetReference() for p in b.GetPads()
                if p.GetNetname() == f'/P{n}_DP' and p.GetParentFootprint().GetReference() not in ('U7', 'U8')}
        assert len(refs) == 1, refs
        arrays.append(refs.pop())
    plan = pairs(arrays)
    nets = {x for p in plan for x in p[1:3]}
    old = [t for t in b.GetTracks() if t.GetNetname() in nets]
    if old:                                                          # taken up in a run of its own: see place_anchors.py
        for t in old: b.Remove(t)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv)

    laid = []
    for name, dp, dm, ref0, corners, ref1, kind in plan:
        start = {dp: pads_of(ref0, dp)[0], dm: pads_of(ref0, dm)[0]}
        end = {dp: pads_of(ref1, dp)[0], dm: pads_of(ref1, dm)[0]}
        mid = ((start[dp][0] + start[dm][0]) / 2, (start[dp][1] + start[dm][1]) / 2)
        first = (corners[0][0] if corners[0][0] is not None else mid[0], corners[0][1] if corners[0][1] is not None else mid[1])
        d0 = unit(mid, first)
        pts = [(mid[0] + 0.75 * d0[0], mid[1] + 0.75 * d0[1]), first] + list(corners[1:])
        if kind == 'chip':
            emid = ((end[dp][0] + end[dm][0]) / 2, (end[dp][1] + end[dm][1]) / 2)
            prev = pts[-2]
            d1 = unit(prev, (emid[0], emid[1]))
            pts[-1] = (emid[0] - 0.75 * d1[0], emid[1] - 0.75 * d1[1])
        pts = cut_corners(pts)
        r0 = right(d0)
        for net in (dp, dm):
            s = 1 if (start[net][0] - mid[0]) * r0[0] + (start[net][1] - mid[1]) * r0[1] > 0 else -1
            line = offset(pts, s)
            p0 = start[net]
            track = [p0, (p0[0] + 0.55 * d0[0], p0[1] + 0.55 * d0[1])] + line
            d1 = unit(pts[-2], pts[-1])
            p1 = end[net]
            if kind == 'chip':
                r1 = right(d1)
                side = (p1[0] - emid[0]) * r1[0] + (p1[1] - emid[1]) * r1[1]
                if side * s <= 0: raise SystemExit(f'{name}: {net} would have to cross to reach {ref1}')
                track += [(p1[0] - 0.55 * d1[0], p1[1] - 0.55 * d1[1]), p1]
            else:                                                    # run on to above the pad, then down into it
                a = track[-2]
                t = (p1[0] - a[0]) * d1[0] + (p1[1] - a[1]) * d1[1]
                q = (a[0] + t * d1[0], a[1] + t * d1[1])
                u = unit(q, p1)
                track[-1:] = [(q[0] - 0.3 * d1[0], q[1] - 0.3 * d1[1]), (q[0] + 0.3 * u[0], q[1] + 0.3 * u[1]), p1]
                laid.append((name, net, t, math.hypot(p1[0] - q[0], p1[1] - q[1])))
            code = b.FindNet(net)
            length = 0.0
            for a, c in zip(track, track[1:]):
                if math.hypot(c[0] - a[0], c[1] - a[1]) < 1e-4: continue
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(X0 + a[0]), pcbnew.FromMM(Y0 + a[1])))
                t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(X0 + c[0]), pcbnew.FromMM(Y0 + c[1])))
                t.SetWidth(pcbnew.FromMM(WIDTH)); t.SetLayer(pcbnew.F_Cu); t.SetNet(code); t.SetLocked(True)
                b.Add(t)
                length += math.hypot(c[0] - a[0], c[1] - a[1])
            print(f'{name:5} {net:14} {length:7.2f} mm')
    # at a protection array the track that runs further must be the one further from the pads: else the two cross
    for i in range(0, len(laid), 2):
        (name, n1, t1, h1), (_, n2, t2, h2) = laid[i], laid[i + 1]
        if (t1 - t2) * (h1 - h2) <= 0: raise SystemExit(f'{name}: the pair would have to cross at its protection array')
    pcbnew.SaveBoard(path, b)


if __name__ == '__main__':
    main(sys.argv[1])
