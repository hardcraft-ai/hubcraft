#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lay the copper of the 5 V converter's output that carries the full current.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/supply_copper.py BOARD.kicad_pcb

Run it after sense_lines.py (which takes up every locked track of the two nets of the rail shunt).

- One track 2.5 mm wide on the front, from the coil's output land straight over the 5 V lands of the three
  output capacitors into the rail shunt's land. The rest of that net (the feedback divider, the switch that
  feeds the rail from the upstream cable) carries little and is routed at its class's width.
- Four vias from the shunt's other land to the 5 V plane, each on a short track of its own out of the land.
- Two more vias to the ground plane below the ground land of each output capacitor.
- The three small nets at the converter chip whose pins are too fine for the router's grid: the bootstrap
  capacitor, and the enable and feedback dividers, each straight from its pin to its parts.
- The converter's input: one track 1.2 mm wide down the input lands of its three input capacitors onto the
  chip's input pads, and the ground back from the chip's ground strip up their ground lands. The loop that
  carries the switching current so closes on the front, over the ground plane, with no via in it.
- The controller's pin 13 (3.3 V, between the reference pin and a ground pin, with no way out between their
  tracks) joined to pin 11 by a loop under the chip.
- The ground pads at the two ends of each USB-C socket joined to the shield leg beside them, which goes
  through the board to the ground plane: a via of their own there would stand too near the leg's slot.

All of it is locked, so that routing the rest leaves it.
"""
import os
import sys

import pcbnew

COIL, CAPS, SHUNT = 'L1', ('C6', 'C7', 'C8'), 'RS1'
BUS = 2.5                    # mm, for 5 A on outer copper of 1 oz
VIA, DRILL = 0.8, 0.4
GVIA, GDRILL = 0.6, 0.3
CHIP = 'U2'
SMALL = {'boot': (7, [('C5', 1)]), 'enable': (1, [('R11', 1), ('R10', 2)]), 'feedback': (2, [('R8', 1), ('R7', 2), ('R9', 2)])}
THIN = 0.2
INPUT = ('C4', 'C3', 'C2')   # the input capacitors, the farthest from the chip first
MCU, LOOP = 'U9', (13, 11)
SOCKETS = ('J1', 'J2')


def main(path):
    b = pcbnew.LoadBoard(path)
    mm, MM = pcbnew.ToMM, pcbnew.FromMM

    def pad(ref, number):
        p = b.FindFootprintByReference(ref).FindPadByNumber(str(number))
        box = p.GetBoundingBox()
        return mm(p.GetPosition().x), mm(p.GetPosition().y), mm(box.GetWidth()), mm(box.GetHeight()), p.GetNetname()

    def track(net, a, c, width):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(MM(c[0]), MM(c[1])))
        t.SetWidth(MM(width)); t.SetLayer(pcbnew.F_Cu); t.SetNet(b.FindNet(net)); t.SetLocked(True)
        b.Add(t)

    def via(net, at, dia, drill):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(MM(at[0]), MM(at[1])))
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        try: v.SetWidth(pcbnew.F_Cu, MM(dia))
        except TypeError: v.SetWidth(MM(dia))
        v.SetDrill(MM(drill)); v.SetNet(b.FindNet(net)); v.SetLocked(True)
        b.Add(v)

    cx, cy, _, _, raw = pad(COIL, 2)
    mine = {raw, pad(SHUNT, 2)[4], pad(CAPS[0], 2)[4]}
    small = {pad(CHIP, pin)[4] for pin, _ in SMALL.values()} | {pad(INPUT[0], 1)[4], pad(MCU, LOOP[0])[4]}
    old = [t for t in b.GetTracks() if t.IsLocked() and (t.GetNetname() in small or t.GetNetname() in mine and
           (t.Type() == pcbnew.PCB_VIA_T or mm(t.GetWidth()) > 0.3))]
    if old:                                           # an earlier run's copper, taken up in a run of its own
        for t in old: b.Remove(t)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    sx, sy, sw, sh, net = pad(SHUNT, 1)
    assert net == raw, (net, raw)
    assert abs(cy - sy) < sh / 2 - BUS / 2 + 1.0, 'the coil and the shunt are not in line'
    for c in CAPS:
        x, y, _, h, n = pad(c, 1)
        assert n == raw and abs(y - cy) < 0.01, (c, n, y, cy)
    end = sx + sw / 2 - BUS / 2 - 0.1                 # the round end stays on the land
    track(raw, (cx, cy), (end, cy), BUS)
    print(f'{raw}: {BUS} mm from {COIL}.2 to {SHUNT}.1, {end - cx:.1f} mm')

    ox, oy, ow, oh, rail = pad(SHUNT, 2)
    out = 1 if ox > sx else -1
    n = 4
    for i in range(n):
        y = oy + (i - (n - 1) / 2) * (oh - VIA) / (n - 1)      # spread over the land's height
        at = (ox + out * (ow / 2 + 0.25 + VIA / 2 + 0.35), y)
        track(rail, (ox, y), at, VIA); via(rail, at, VIA, DRILL)
    print(f'{rail}: {n} vias beside {SHUNT}.2')

    for c in CAPS:
        x, y, w, h, n = pad(c, 2)
        _, y1, _, _, _ = pad(c, 1)
        down = 1 if y > y1 else -1
        for dx in (-0.5, 0.5):
            at = (x + dx, y + down * (h / 2 + 0.2 + GVIA / 2 + 0.3))
            track(n, (x + dx, y), at, GVIA); via(n, at, GVIA, GDRILL)
    print(f'GND: {2 * len(CAPS)} vias below the output capacitors')

    for what, (pin, parts) in SMALL.items():
        px, py, _, _, n = pad(CHIP, pin)
        pts = [(px, py)]
        for ref, number in parts:
            x, y, _, _, m = pad(ref, number)
            assert m == n, (what, ref, m, n)
            lx, ly = pts[-1]
            if abs(x - lx) > 0.01 and abs(y - ly) > 0.01:      # a step aside: out of the pin 1 mm, then at 45 degrees
                d = abs(y - ly); side = 1 if x > lx else -1
                pts += [(lx + side * 1.0, ly), (lx + side * (1.0 + d), y)]
            pts.append((x, y))
        for a, c in zip(pts, pts[1:]): track(n, a, c, THIN)
        print(f'{n}: {what}, {len(pts) - 1} piece(s)')

    def strip(ref, net):                              # the long pad of that net: the chip's input or ground strip
        fp = b.FindFootprintByReference(ref)
        best = max((q for q in fp.Pads() if q.GetNetname() == net and q.GetBoundingBox().GetWidth() < MM(0.5)),
                   key=lambda q: q.GetBoundingBox().GetHeight())
        box = best.GetBoundingBox()
        return mm(best.GetPosition().x), mm(best.GetPosition().y), mm(box.GetWidth()), mm(box.GetHeight())

    x0, y0, _, _, vin = pad(INPUT[0], 1)
    x1, y1, _, _, _ = pad(INPUT[1], 1)
    assert abs(x0 - x1) < 0.01, 'the input capacitors are not in line'
    vx, vy, vw, vh = strip(CHIP, vin)
    track(vin, (x0, y0), (x0, vy + 0.4), 1.2)         # past the last capacitor, onto the chip's input fingers
    assert vx < x0 < vx + 1.2 and abs(pad(INPUT[2], 1)[0] - x0) < 0.9, 'the input track misses the chip or the small capacitor'
    gx, gy, _, _, gnd = pad(INPUT[0], 2)
    cx2, cy2, _, _, _ = pad(INPUT[2], 2)
    sx_, sy_, sw_, sh_ = strip(CHIP, gnd)
    top = sy_ - sh_ / 2
    y3 = pad(INPUT[1], 2)[1]
    d = abs(cx2 - gx)
    wide = [(gx, gy), (gx, y3), (gx, cy2 - 0.5 - d), (cx2, cy2 - 0.5), (cx2, cy2)]
    for a, c in zip(wide, wide[1:]): track(gnd, a, c, 0.8)
    d = abs(sx_ - cx2)
    thin = [(cx2, cy2), (cx2, top - 0.2 - d), (sx_, top - 0.2), (sx_, top + 0.3)]
    for a, c in zip(thin, thin[1:]): track(gnd, a, c, sw_)
    n = 0
    for ref, steps in ((INPUT[0], (0.5,)), (INPUT[1], (-0.5, 0.5))):       # three vias to the ground plane beside
        x, y, w, _, _ = pad(ref, 2)                                         # the two large capacitors' ground lands
        out = -1 if x < x0 else 1
        for dy in steps:
            at = (x + out * (w / 2 + 0.42 + GVIA / 2), y + dy)
            track(gnd, (x, y + dy), at, GVIA); via(gnd, at, GVIA, GDRILL); n += 1
    print(f'{vin} and {gnd}: the input loop over {", ".join(INPUT)}, {n} vias to the ground plane')

    ax, ay, aw, _, n3 = pad(MCU, LOOP[0])
    bx, by, _, _, m3 = pad(MCU, LOOP[1])
    assert n3 == m3 and abs(ax - bx) < 0.01, (n3, m3)
    mid = mm(b.FindFootprintByReference(MCU).GetPosition().x)
    inx = ax + (1 if mid > ax else -1) * (aw / 2 + 0.575)
    for a, c in zip([(ax, ay), (inx, ay), (inx, by)], [(inx, ay), (inx, by), (bx, by)]): track(n3, a, c, 0.25)
    print(f'{n3}: {MCU} pin {LOOP[0]} to pin {LOOP[1]} under the chip')

    for ref in SOCKETS:
        fp = b.FindFootprintByReference(ref)
        legs = [q for q in fp.Pads() if q.GetNumber() == 'SH']
        done = set()
        for q in fp.Pads():
            if q.GetNumber() == 'SH' or q.GetNetname() != gnd: continue
            x, y = mm(q.GetPosition().x), mm(q.GetPosition().y)
            if (x, y) in done: continue
            leg = min(legs, key=lambda l: abs(mm(l.GetPosition().x) - x) + abs(mm(l.GetPosition().y) - y))
            lx, ly, lh = mm(leg.GetPosition().x), mm(leg.GetPosition().y), mm(leg.GetBoundingBox().GetHeight())
            if abs(lx - x) > 2.0 or abs(ly - y) > lh / 2 - 0.25: continue      # only the pads right beside a leg
            track(gnd, (x, y), (lx, y), 0.5); done.add((x, y))
        print(f'{gnd}: {len(done)} end pad(s) of {ref} to its shield legs')
    pcbnew.SaveBoard(path, b)


if __name__ == '__main__':
    main(sys.argv[1])
