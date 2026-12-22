#!/usr/bin/env python3
"""Checks that every current shunt is joined the four-wire way. Run with KiCad's own Python:

    KICAD_PYTHON tools/board/check_kelvin.py hw/hubcraft.kicad_pcb

A shunt measures right only if the load current enters and leaves through its lands and the amplifier's two
sense lines carry none of it. A router sees a sense line as more copper of the net and may end a supply track
on it, or on the amplifier's input pad: the current then runs through a piece of the sense line, and that piece
of copper is measured with the shunt. This looks for exactly that:

- every shunt land has a track of at least --wide mm (default 0.6) ending in it;
- on the amplifier's two input pads, and anywhere along a sense line outside the shunt's lands, nothing ends
  but the sense line itself (tracks of --sense mm, default 0.2), and no via stands there.

Exit code 1 if anything is found.
"""
import sys
import pcbnew

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = dict(a[2:].split('=') for a in sys.argv[1:] if a.startswith('--') and '=' in a)
WIDE, SENSE = float(opt.get('wide', 0.6)), float(opt.get('sense', 0.2))
board = pcbnew.LoadBoard(args[0])
mm = pcbnew.ToMM
EPS = 0.02


def rect(pad):
    b = pad.GetBoundingBox()
    return mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())


def inside(r, p, tol=0.0):
    return r[0] - tol <= p[0] <= r[2] + tol and r[1] - tol <= p[1] <= r[3] + tol


def on_segment(p, a, b, tol):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5 <= tol


tracks, vias = {}, {}
for t in board.GetTracks():
    net = t.GetNetname()
    if t.Type() == pcbnew.PCB_VIA_T:
        vias.setdefault(net, []).append((mm(t.GetPosition().x), mm(t.GetPosition().y)))
    elif t.GetLayer() == pcbnew.F_Cu:
        tracks.setdefault(net, []).append(((mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth())))

# a shunt: a two-pad part whose reference begins RS; its amplifier: the part with a pad on each of its two nets
faults, shunts = [], 0
parts = list(board.GetFootprints())
for rs in sorted((f for f in parts if f.GetReference().startswith('RS')), key=lambda f: int(f.GetReference()[2:])):
    lands = {p.GetNetname(): rect(p) for p in rs.Pads()}
    if len(lands) != 2:
        continue
    amp = next((f for f in parts if f is not rs and len(f.Pads()) <= 8 and f.GetReference().startswith('U')
                and set(lands) <= {p.GetNetname() for p in f.Pads()}), None)
    if amp is None:
        faults.append(f'{rs.GetReference()}: no amplifier found on its two nets'); continue
    shunts += 1
    for net, land in lands.items():
        pad = next(p for p in amp.Pads() if p.GetNetname() == net)
        pr = rect(pad)
        name = f'{rs.GetReference()}.{[p.GetNumber() for p in rs.Pads() if p.GetNetname() == net][0]} ({net})'
        segs = tracks.get(net, [])
        if not any(w >= WIDE - EPS and (inside(land, a) or inside(land, b)) for a, b, w in segs):
            faults.append(f'{name}: no track of {WIDE} mm or more ends in the land')
        # the sense line: the thin tracks that lead from the amplifier's pad to the land
        sense, grew = [s for s in segs if s[2] <= SENSE + EPS and (inside(pr, s[0]) or inside(pr, s[1]))], True
        while grew:
            grew = False
            for s in segs:
                if s[2] <= SENSE + EPS and s not in sense and any(on_segment(e, q[0], q[1], EPS) for q in sense for e in s[:2]):
                    sense.append(s); grew = True
        if not sense:
            faults.append(f'{name}: no sense line of {SENSE} mm from {amp.GetReference()}.{pad.GetNumber()}'); continue
        for a, b, w in segs:
            if (a, b, w) in sense:
                continue
            for e in (a, b):
                if inside(land, e):
                    continue
                if inside(pr, e, EPS) or any(on_segment(e, q[0], q[1], q[2] / 2 + EPS) for q in sense):
                    faults.append(f'{name}: a {w:g} mm track ends on the sense line at ({e[0]:.2f}, {e[1]:.2f}), not in the land')
        for v in vias.get(net, []):
            if not inside(land, v) and (inside(pr, v, 0.3) or any(on_segment(v, q[0], q[1], q[2] / 2 + 0.3) for q in sense)):
                faults.append(f'{name}: a via stands on the sense line at ({v[0]:.2f}, {v[1]:.2f}), not in the land')

for f in faults:
    print(f)
print(f'{shunts} shunts, {len(faults)} fault(s)')
sys.exit(1 if faults else 0)
