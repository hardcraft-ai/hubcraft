#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Pour ground on the two outer layers and join it to the ground plane round the board's edge.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/board/ground_pour.py BOARD.kicad_pcb

Run it last, on the routed board, and fill the zones after it.

- Ground on the front and the back. The front pour keeps 0.6 mm from other copper, which is more than twice the USB
  pairs' width and nearly three times their height over the plane, so that it does not change their impedance.
- The pours do not join the pads: each keeps its own track and via to the plane. A piece of pour that only a pad
  would hold, with no via to the plane, is an antenna, and is so left out by the filler.
- No pour within 3.2 mm of a mounting hole's middle: no copper lies under a screw head.
- A ground via every 2.5 mm along the edge, 1 mm in from it or a little more, and one in every 7.5 mm square of the
  board that has room for it. A place where the via would stand too near other copper on any layer is left out.

A run of its own takes up what an earlier run laid (its vias are in the group 'ground stitching').
"""
import math
import os
import sys

import pcbnew

X0, Y0, W, H = 70.0, 60.0, 158.0, 92.0
FRONT, BACK = 0.6, 0.3                   # how far the pours keep from other copper
HEAD = 3.2                               # radius kept free round a mounting hole
VIA, DRILL, NEAR = 0.6, 0.3, 0.2
EDGE, GRID = 2.5, 7.5
PAIRS = 0.8                              # a via keeps this far from the USB pairs
NAME = 'ground stitching'


def main(path):
    b = pcbnew.LoadBoard(path)
    MM = pcbnew.FromMM
    at = lambda x, y: pcbnew.VECTOR2I(MM(X0 + x), MM(Y0 + y))
    gnd = b.FindNet('GND')
    old = [z for z in b.Zones() if z.GetZoneName().startswith(('pour ', 'head '))]
    groups = [g for g in b.Groups() if g.GetName() == NAME]
    if old or groups:                                 # taken up in a run of its own: see place_anchors.py
        for g in groups:
            for v in list(g.GetItems()): b.Remove(v)
            b.Remove(g)
        for z in old: b.Remove(z)
        pcbnew.SaveBoard(path, b)
        os.execv(sys.executable, [sys.executable] + sys.argv)

    holes = [f.GetPosition() for f in b.GetFootprints() if f.GetReference()[0] == 'H' and f.GetReference()[1:].isdigit()]
    layers = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu]
    other = []                                        # (layers' shapes, gap) of what a via must keep from
    for t in b.GetTracks():
        n = t.GetNetname()
        gap = PAIRS if n.endswith(('_DP', '_DM')) or 'J2-D' in n else NEAR
        via = t.Type() == pcbnew.PCB_VIA_T
        if n != 'GND': other.append((t.GetEffectiveShape(t.GetLayer() if not via else pcbnew.F_Cu), gap))
        elif via: other.append((t.GetEffectiveShape(pcbnew.F_Cu), 0.4))
    for p in b.GetPads():
        for l in (pcbnew.F_Cu, pcbnew.B_Cu):
            if p.IsOnLayer(l): other.append((p.GetEffectiveShape(l), NEAR))
        if p.GetDrillSize().x: other.append((p.GetEffectiveHoleShape(), 0.4))

    def free(x, y):
        if any(math.hypot(h.x - at(x, y).x, h.y - at(x, y).y) < MM(HEAD + VIA / 2) for h in holes): return False
        c = pcbnew.SHAPE_CIRCLE(at(x, y), MM(VIA / 2))
        return not any(s.Collide(c, MM(g)) for s, g in other)

    laid = []

    def via(x, y):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(at(x, y)); v.SetWidth(pcbnew.F_Cu, MM(VIA)); v.SetDrill(MM(DRILL)); v.SetNet(gnd); v.SetLocked(True)
        b.Add(v); laid.append((v, x, y))
        other.append((v.GetEffectiveShape(pcbnew.F_Cu), 0.4))

    want = 0
    nx, ny = round((W - 2) / EDGE), round((H - 2) / EDGE)
    ring = [(1 + (W - 2) * i / nx, 0, 0, 1) for i in range(nx + 1)] + [(1 + (W - 2) * i / nx, H, 0, -1) for i in range(nx + 1)] + \
           [(0, 1 + (H - 2) * i / ny, 1, 0) for i in range(1, ny)] + [(W, 1 + (H - 2) * i / ny, -1, 0) for i in range(1, ny)]
    for x, y, dx, dy in ring:
        want += 1
        for d in (1.0, 1.4, 1.8, 2.2, 2.6):
            for s in (0, 0.5, -0.5, 1.0, -1.0):
                p = (x + d * dx + s * abs(dy), y + d * dy + s * abs(dx))
                if 1 <= p[0] <= W - 1 and 1 <= p[1] <= H - 1 and free(*p): break
            else: continue
            via(*p); break
    edge = len(laid)
    for i in range(int(W / GRID)):
        for j in range(int(H / GRID)):
            cx, cy = (i + 0.5) * W / int(W / GRID), (j + 0.5) * H / int(H / GRID)
            spots = sorted(((u * 0.75, w * 0.75) for u in range(-4, 5) for w in range(-4, 5)), key=lambda s: math.hypot(*s))
            for u, w in spots:
                if free(cx + u, cy + w): via(cx + u, cy + w); break
    group = pcbnew.PCB_GROUP(b)
    group.SetName(NAME)
    b.Add(group)
    for v, _, _ in laid: group.AddItem(v)

    for layer, gap, name in ((pcbnew.F_Cu, FRONT, 'pour front'), (pcbnew.B_Cu, BACK, 'pour back')):
        z = pcbnew.ZONE(b)
        z.SetLayer(layer); z.SetNet(gnd); z.SetZoneName(name); z.SetLocalClearance(MM(gap)); z.SetMinThickness(MM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_NONE);
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)): z.AppendCorner(at(x, y), -1)
        b.Add(z)
        for i, h in enumerate(holes):
            k = pcbnew.ZONE(b)
            k.SetIsRuleArea(True); k.SetLayer(layer); k.SetZoneName(f'head {i + 1} {"front" if layer == pcbnew.F_Cu else "back"}')
            k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False)
            k.SetDoNotAllowFootprints(False)
            r = MM(HEAD) / math.cos(math.pi / 16)
            for s in range(16):
                a = math.pi * (s + 0.5) / 8
                k.AppendCorner(pcbnew.VECTOR2I(round(h.x + r * math.cos(a)), round(h.y + r * math.sin(a))), -1)
            b.Add(k)
    # a piece of pour held only by a pad's track gets a via of its own where there is room for one
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    down = [t.GetPosition() for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == 'GND']
    down += [p.GetPosition() for p in b.GetPads() if p.GetNetname() == 'GND' and p.GetDrillSize().x]
    before, left = len(laid), []
    for z in b.Zones():
        if not z.GetZoneName().startswith('pour '): continue
        poly = z.GetFilledPolysList(z.GetFirstLayer())
        for i in range(poly.OutlineCount()):
            o = poly.Outline(i)
            if any(o.Collide(q, MM(0.2)) for q in down): continue
            box = o.BBox()
            x0, y0 = pcbnew.ToMM(box.GetLeft()) - X0, pcbnew.ToMM(box.GetTop()) - Y0
            w, h = pcbnew.ToMM(box.GetWidth()), pcbnew.ToMM(box.GetHeight())
            for k in range(int(w / 0.25 + 1) * int(h / 0.25 + 1)):
                x, y = x0 + 0.25 * (k % int(w / 0.25 + 1)), y0 + 0.25 * (k // int(w / 0.25 + 1))
                if o.PointInside(at(x, y)) and free(x, y):
                    via(x, y); group.AddItem(laid[-1][0]); down.append(at(x, y)); break
            else: left.append((round(max(w, h), 1), round(x0 + w / 2, 1), round(y0 + h / 2, 1)))
    pcbnew.SaveBoard(path, b)
    print(len(laid) - before, 'more in pieces that had none; pieces left without (longest side, x, y):', sorted(left, reverse=True)[:12], len(left))
    print(f'ground poured on the front and the back; {edge} of {want} vias along the edge, {before - edge} over the board')


if __name__ == '__main__':
    main(sys.argv[1])
